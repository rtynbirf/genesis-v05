# -*- coding: utf-8 -*-
"""GENESIS ENGINE v3 — реестр артефактов (Artifact Registry, ТЗ §4.7) + reuse.

Механизм из ТЗ GENESIS_ENGINE_ARCHITECTURE_TARGET_v1.md §4.7:

  Store immutable artifact versions with artifact_id, type, content hash, URI,
  producer task and process version, source inputs and parent artifacts,
  timestamps, verification status and evidence links.
  Never overwrite accepted artifacts without a new version and provenance chain.

И DoD §7 п.3: «It reuses compatible accepted artifacts» — планировщик
переиспользует принятый артефакт, когда совпадают тип и сигнатура входов
(содержательный хэш), вместо повторного производства.

Практика мира: Dagster asset-centric (артефакт первоклассен, материализация
по факту), OpenLineage (входы/производители/потребители), build-system
content-addressable reuse (по хэшу входов, не по именам).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field

VERIFICATION_SATISFYING = {"PASS", "APPROVED", "LOCKED"}


def content_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inputs_signature(input_hashes: dict) -> str:
    """Сигнатура входов: отсортированный словарь {input_id: content_hash} → sha256.

    Переиспользование честно: совпала СИГНАТУРА ВХОДОВ (содержание), а не имя.
    """
    payload = json.dumps(input_hashes, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


@dataclass
class Artifact:
    artifact_id: str
    type: str
    version: int
    content_hash: str
    uri: str
    producer_task: str                    # OPS-id операции-производителя
    process_version: str                  # версия движка/процесса
    source_inputs: list = field(default_factory=list)   # artifact_id родителей
    seq: int = -1                         # логические часы журнала при регистрации
    verification_status: str = "NOT_RUN"  # NOT_RUN | PASS | APPROVED | LOCKED | FAIL
    evidence_links: list = field(default_factory=list)

    @property
    def accepted(self) -> bool:
        return self.verification_status in VERIFICATION_SATISFYING

    @property
    def versioned_id(self) -> str:
        return f"{self.artifact_id}@v{self.version}"

    def to_dict(self) -> dict:
        return {
            "artifact_id": self.artifact_id, "version": self.version,
            "versioned_id": self.versioned_id, "type": self.type,
            "content_hash": self.content_hash, "uri": self.uri,
            "producer_task": self.producer_task,
            "process_version": self.process_version,
            "source_inputs": self.source_inputs, "seq": self.seq,
            "verification_status": self.verification_status,
            "evidence_links": self.evidence_links,
            "accepted": self.accepted,
        }


class ArtifactRegistry:
    """Неизменяемые версии артефактов + переиспользование по совместимости."""

    def __init__(self, process_version: str = "3.0.0"):
        self.process_version = process_version
        self._versions: dict[str, list[Artifact]] = {}   # artifact_id → версии (append-only)

    # ------------------------------------------------------------ регистрация
    def register(self, artifact_id: str, type_: str, content: bytes, uri: str,
                 producer_task: str, source_inputs: list | None = None,
                 seq: int = -1, verification_status: str = "NOT_RUN",
                 evidence_links: list | None = None) -> tuple[Artifact, bool]:
        """Регистрирует версию артефакта.

        Возвращает (артефакт, created_new).
        Идемпотентно: тот же artifact_id + тот же content_hash → существующая
        версия (новой записи нет). Другой хэш → НОВАЯ версия v(n+1) — принятые
        артефакты не перезаписываются никогда (ТЗ §4.7).
        """
        chash = content_hash(content)
        versions = self._versions.setdefault(artifact_id, [])
        for v in versions:
            if v.content_hash == chash:
                return v, False
        art = Artifact(
            artifact_id=artifact_id, type=type_, version=len(versions) + 1,
            content_hash=chash, uri=uri, producer_task=producer_task,
            process_version=self.process_version,
            source_inputs=list(source_inputs or []), seq=seq,
            verification_status=verification_status,
            evidence_links=list(evidence_links or []),
        )
        versions.append(art)
        return art, True

    # ------------------------------------------------------------ чтение
    def latest(self, artifact_id: str) -> Artifact | None:
        versions = self._versions.get(artifact_id)
        return versions[-1] if versions else None

    def get(self, versioned_id: str) -> Artifact | None:
        aid, _, ver = versioned_id.partition("@v")
        for v in self._versions.get(aid, []):
            if str(v.version) == ver:
                return v
        return None

    def all(self) -> list[Artifact]:
        return [v for versions in self._versions.values() for v in versions]

    def history(self, artifact_id: str) -> list[Artifact]:
        """Полная провенанс-цепочка версий (историю не стираем, ТЗ §8)."""
        return list(self._versions.get(artifact_id, []))

    # ------------------------------------------------------------ reuse
    def find_reusable(self, artifact_id: str, input_sig: str,
                      type_: str | None = None) -> Artifact | None:
        """Совместимый принятый артефакт: тот же artifact_id, та же сигнатура
        входов, статус принят. Если content-hash текущего материала совпадает —
        переиспользуем вместо производства.

        Сигнатура входов хранится на producer-артефакте в evidence_links как
        marker 'inputs:<sig>'; сверяем её — так reuse опирается на содержание,
        а не на имена (Dagster-практика).
        """
        for v in self._versions.get(artifact_id, []):
            if not v.accepted:
                continue
            if type_ is not None and v.type != type_:
                continue
            if f"inputs:{input_sig}" in v.evidence_links:
                return v
        return None

    def lineage_of(self, artifact_id: str) -> dict:
        """Происхождение: цепочка версий + родители (OpenLineage-стиль)."""
        versions = self.history(artifact_id)
        if not versions:
            return {"artifact_id": artifact_id, "versions": 0}
        parents: dict[str, dict] = {}
        for v in versions:
            for pid in v.source_inputs:
                p = self.latest(pid) or self.get(pid)
                parents[pid] = {
                    "producer_task": p.producer_task if p else None,
                    "content_hash": p.content_hash[:16] if p else None,
                }
        return {
            "artifact_id": artifact_id, "versions": len(versions),
            "latest": versions[-1].to_dict(),
            "parents": parents,
        }
