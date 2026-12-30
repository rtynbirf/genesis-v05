#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS Signed Evidence v1 — подпись свидетеля над каноническим дайджестом.

Закрывает дефект доверия, зафиксированный самоаудитом организма 2026-12-28
(polimat-hub #118, секция C): intent_envelope_v01 принимает NOT_EXECUTED
свидетельства на основе метки продюсера, которую тот сам указал, и
неподписанного дайджеста. Отсутствие подписи и доверенной идентичности
позволяет продюсеру выдать себя за другого свидетеля. Такое свидетельство
не является независимым и не должно авторизовать повторную диспетчеризацию.

Контракт модуля (fail-closed):

1. Свидетельство evidence несёт подпись (MAC) над каноническим дайджестом
   payload. Канонизация — та же, что в asset_contract_v1 и witness-protocol:
   UTF-8 JSON, ключи отсортированы, разделители ``","`` и ``":"`` без
   пробелов, ``ensure_ascii=False``.
2. Верификация идёт против реестра ключей полномочий (trust roots), который
   поставляется оператором и НИКОГДА не берётся из самого свидетельства.
3. Вердикты: ``VERIFIED`` / ``REJECTED`` / ``UNSIGNED`` / ``PARTIAL`` /
   ``UNKNOWN``. Авторизовать повторную диспетчеризацию может ТОЛЬКО
   ``VERIFIED``. Статуса ``VALID`` не существует вовсе.
4. Неподписанное свидетельство нового формата — ``UNSIGNED``. Старая
   неподписанная запись (формат intent_envelope_v01, без схемы и подписи)
   читается, но помечается ``PARTIAL`` — как честная неподписанная история
   в witness-protocol.
5. Подмена payload, чужой ключ, битая структура, отсутствие полномочия у
   ключа — ``REJECTED``. Недоступный реестр или нераспознанный формат —
   ``UNKNOWN`` (проверить нельзя, доверять нельзя).

ПЕРЕХОДНЫЙ МЕХАНИЗМ ДО Ed25519. Идеальный алгоритм — Ed25519 (как в
witness-protocol/authority_crypto.py), но он требует зависимость
``cryptography``, а дом-закон genesis-v05 — stdlib-only. Чистая stdlib-
реализация Ed25519 запрещена объёмом. Поэтому подпись здесь — HMAC-SHA256
(stdlib ``hmac`` + ``hashlib``) с ключом свидетеля из реестра полномочий.
Это закрывает дыру самозванства (подделать подпись без ключа нельзя),
но симметричный ключ означает, что верификатор держит тот же секрет,
что и свидетель: реестр должен жить в доверенном окружении оператора.
При появлении Ed25519 в допустимых зависимостях — заменить алгоритм,
сохранив канонизацию и вердикты.

Модуль standalone: не импортирует production-код и не меняет его —
drop-in для будущей интеграции с intent_envelope (PR #291), чей
recovery-путь должен заменить проверку «независимости по метке» на
``authorize_redispatch`` из этого модуля.

Python stdlib only. Без I/O в верификации (реестр передаётся данными);
``load_key_registry`` — единственная точка чтения файла.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
from pathlib import Path
from typing import Any, Mapping, Optional

# ---------------------------------------------------------------------------
# Константы контракта
# ---------------------------------------------------------------------------

SIGNED_EVIDENCE_SCHEMA = "signed-evidence/1"
KEY_REGISTRY_SCHEMA = "genesis-witness-keys/1"

#: Единственный (переходный) алгоритм подписи. Честная пометка — до Ed25519.
SIGNATURE_ALG = "HMAC-SHA256"
TRANSITIONAL_NOTE = "переходный механизм до Ed25519 (stdlib-only дом-закон)"

#: Минимальная длина ключа свидетеля (байты, до base64) — 256 бит.
MIN_KEY_BYTES = 32

#: Вердикты верификации. VALID в этом словаре нет и быть не может.
VERDICT_VERIFIED = "VERIFIED"
VERDICT_REJECTED = "REJECTED"
VERDICT_UNSIGNED = "UNSIGNED"
VERDICT_PARTIAL = "PARTIAL"
VERDICT_UNKNOWN = "UNKNOWN"
VERDICTS = frozenset({
    VERDICT_VERIFIED, VERDICT_REJECTED, VERDICT_UNSIGNED,
    VERDICT_PARTIAL, VERDICT_UNKNOWN,
})

#: Обязательные поля ядра свидетельства (совместимо с intent_envelope_v01).
EVIDENCE_CORE_FIELDS = frozenset({
    "evidence_id", "kind", "target_idempotency_key", "sha256", "probe",
    "producer",
})
PROBE_FIELDS = frozenset({"checked_at_utc", "method", "observed"})

#: Единственный вид свидетельства, который авторизует повторную диспетчеризацию.
REDISPATCH_KIND = "not_executed"

_SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")
_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class KeyRegistryError(ValueError):
    """Реестр ключей полномочий отсутствует, нечитаем или неканоничен."""


# ---------------------------------------------------------------------------
# Канонизация и дайджесты (семантика asset_contract_v1 / witness-protocol)
# ---------------------------------------------------------------------------

def canonical_json(value: Any) -> bytes:
    """Детерминированные байты для хеширования/подписи."""
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def evidence_digest(evidence: Mapping[str, Any]) -> str:
    """SHA-256 канонического JSON ядра свидетельства — то, что подписывается."""
    return hashlib.sha256(canonical_json(evidence)).hexdigest()


def probe_digest(probe: Mapping[str, Any]) -> str:
    """SHA-256 канонического JSON пробы — внутреннее tamper-evident связывание.

    Совместимо по семантике с compute_digest(probe) из intent_envelope_v01.
    """
    return hashlib.sha256(canonical_json(probe)).hexdigest()


# ---------------------------------------------------------------------------
# Реестр ключей полномочий (trust roots; поставляет оператор, не свидетельство)
# ---------------------------------------------------------------------------

def validate_key_registry(registry: Any) -> dict:
    """Строгая проверка структуры реестра. Возвращает нормализованную копию.

    Реестр: {"schema": "genesis-witness-keys/1", "keys": {key_id: {
        "witness_id": str, "alg": "HMAC-SHA256", "key_b64": str,
        "grants": [str, ...]}}}. Любое отклонение — KeyRegistryError.
    """
    if not isinstance(registry, Mapping):
        raise KeyRegistryError("реестр ключей: объект JSON required")
    if set(registry) != {"schema", "keys"}:
        raise KeyRegistryError("реестр ключей: неизвестная структура")
    if registry["schema"] != KEY_REGISTRY_SCHEMA:
        raise KeyRegistryError("реестр ключей: неподдерживаемая схема")
    keys = registry["keys"]
    if not isinstance(keys, Mapping) or not keys:
        raise KeyRegistryError("реестр ключей: пустой или не объект keys")
    normalized: dict[str, dict[str, Any]] = {}
    for key_id, entry in keys.items():
        if not isinstance(key_id, str) or not key_id:
            raise KeyRegistryError("реестр ключей: ключ id должен быть строкой")
        if not isinstance(entry, Mapping):
            raise KeyRegistryError(f"реестр ключей: {key_id} — объект required")
        if set(entry) != {"witness_id", "alg", "key_b64", "grants"}:
            raise KeyRegistryError(f"реестр ключей: {key_id} — неизвестные поля")
        witness_id = entry["witness_id"]
        if not isinstance(witness_id, str) or not witness_id:
            raise KeyRegistryError(f"реестр ключей: {key_id}.witness_id required")
        if entry["alg"] != SIGNATURE_ALG:
            raise KeyRegistryError(
                f"реестр ключей: {key_id}.alg — только {SIGNATURE_ALG} "
                f"({TRANSITIONAL_NOTE})"
            )
        raw = _decode_b64(entry["key_b64"], f"реестр ключей: {key_id}.key_b64")
        if len(raw) < MIN_KEY_BYTES:
            raise KeyRegistryError(
                f"реестр ключей: {key_id}.key_b64 — минимум {MIN_KEY_BYTES} байт"
            )
        grants = entry["grants"]
        if (not isinstance(grants, list) or not grants
                or any(not isinstance(g, str) or not g for g in grants)):
            raise KeyRegistryError(f"реестр ключей: {key_id}.grants — список видов")
        normalized[key_id] = {
            "witness_id": witness_id,
            "alg": entry["alg"],
            "key_b64": entry["key_b64"],
            "grants": sorted(grants),
        }
    return {"schema": KEY_REGISTRY_SCHEMA, "keys": normalized}


def load_key_registry(path: str | Path) -> dict:
    """Загрузить и провалидировать реестр ключей из файла оператора."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise KeyRegistryError(f"реестр ключей недоступен: {exc}") from exc
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise KeyRegistryError(f"реестр ключей: битый JSON — {exc}") from exc
    return validate_key_registry(data)


def _decode_b64(value: Any, label: str) -> bytes:
    if not isinstance(value, str):
        raise KeyRegistryError(f"{label}: base64-строка required")
    try:
        return base64.b64decode(value, validate=True)
    except Exception as exc:  # binascii.Error и прочие — единый fail-closed
        raise KeyRegistryError(f"{label}: не base64") from exc


# ---------------------------------------------------------------------------
# Подпись свидетеля (сторона продуцента свидетельства; для инструментария)
# ---------------------------------------------------------------------------

def sign_evidence(evidence: Mapping[str, Any], key_id: str, secret_key: bytes) -> dict:
    """Подписать ядро свидетельства ключом свидетеля из реестра полномочий.

    Подпись (HMAC-SHA256) покрывает канонический JSON тела
    {"schema": ..., "evidence": {...}} — то есть и схему, и весь payload.
    Возвращает полный документ signed-evidence/1.
    """
    if not isinstance(key_id, str) or not key_id:
        raise ValueError("key_id: непустая строка required")
    if not isinstance(secret_key, (bytes, bytearray)) or len(secret_key) < MIN_KEY_BYTES:
        raise ValueError(f"secret_key: минимум {MIN_KEY_BYTES} байт")
    if not isinstance(evidence, Mapping):
        raise ValueError("evidence: объект required")
    # Подписывающая сторона не выпускает структурно битых свидетельств.
    _validate_core_evidence(evidence)
    body = {"schema": SIGNED_EVIDENCE_SCHEMA, "evidence": dict(evidence)}
    mac = hmac.new(bytes(secret_key), canonical_json(body), hashlib.sha256).digest()
    return {
        "schema": SIGNED_EVIDENCE_SCHEMA,
        "evidence": dict(evidence),
        "signature": {
            "alg": SIGNATURE_ALG,
            "key_id": key_id,
            "value": base64.b64encode(mac).decode("ascii"),
        },
    }


# ---------------------------------------------------------------------------
# Структурная проверка ядра свидетельства (семантика intent_envelope_v01)
# ---------------------------------------------------------------------------

def _validate_core_evidence(
    item: Any,
    target_key: Optional[str] = None,
    payload_producer: Optional[str] = None,
) -> None:
    """Строгая структура ядра. Нарушение — ValueError (маппится в REJECTED).

    target_key: если передан — свидетельство обязано бинджиться к операции.
    payload_producer: если передан — метка продюсера свидетельства обязана
    отличаться от продюсера payload (слабая проверка из v1, сохранена для
    совместимости; настоящая независимость теперь — доверенный ключ).
    """
    if not isinstance(item, Mapping) or set(item) != EVIDENCE_CORE_FIELDS:
        raise ValueError("evidence: недопустимая структура ядра")
    if not isinstance(item["evidence_id"], str) or not item["evidence_id"]:
        raise ValueError("evidence.evidence_id: непустая строка required")
    if item["kind"] != REDISPATCH_KIND:
        raise ValueError(f"evidence.kind: принимается только '{REDISPATCH_KIND}'")
    if not isinstance(item["target_idempotency_key"], str) or not item["target_idempotency_key"]:
        raise ValueError("evidence.target_idempotency_key: непустая строка required")
    if target_key is not None and item["target_idempotency_key"] != target_key:
        raise ValueError("evidence.target_idempotency_key: не привязано к операции")
    if not isinstance(item["producer"], str) or not item["producer"]:
        raise ValueError("evidence.producer: непустая строка required")
    if payload_producer is not None and item["producer"] == payload_producer:
        raise ValueError("evidence.producer: продюсер свидетельства не независим")
    probe = item["probe"]
    if not isinstance(probe, Mapping) or set(probe) != PROBE_FIELDS:
        raise ValueError("evidence.probe: недопустимая структура")
    if not isinstance(probe["checked_at_utc"], str) or not _UTC_RE.match(probe["checked_at_utc"]):
        raise ValueError("evidence.probe.checked_at_utc: UTC ISO-8601 (…Z) required")
    if not isinstance(probe["method"], str) or not probe["method"]:
        raise ValueError("evidence.probe.method: непустая строка required")
    if not isinstance(probe["observed"], str):
        raise ValueError("evidence.probe.observed: строка required")
    sha = item["sha256"]
    if not isinstance(sha, str) or not _SHA256_HEX_RE.fullmatch(sha):
        raise ValueError("evidence.sha256: hex-дайджест sha256 (64 символа) required")
    if sha != probe_digest(probe):
        raise ValueError("evidence.sha256: не сходится с пробой (tamper-evident)")


# ---------------------------------------------------------------------------
# Верификация (сторона recovery-пути) — единая точка решения
# ---------------------------------------------------------------------------

def _result(verdict: str, reason: str, **extra: Any) -> dict:
    res = {
        "verdict": verdict,
        "authorizes_redispatch": verdict == VERDICT_VERIFIED,
        "reason": reason,
        "alg": SIGNATURE_ALG,
        "transitional": True,  # HMAC-SHA256 — переходный механизм до Ed25519
        "witness_id": None,
        "key_id": None,
        "digest": None,
    }
    res.update(extra)
    return res


def verify_evidence(
    document: Any,
    key_registry: Optional[Mapping[str, Any]],
    *,
    target_key: Optional[str] = None,
    payload_producer: Optional[str] = None,
) -> dict:
    """Верифицировать свидетельство против реестра ключей полномочий.

    Возвращает словарь решения: verdict, authorizes_redispatch, reason,
    witness_id (из реестра, не из метки), key_id, digest, alg, transitional.
    Fail-closed: anything but VERIFIED — authorizes_redispatch=False.
    """
    if not isinstance(document, Mapping):
        return _result(VERDICT_UNKNOWN, "свидетельство: не объект JSON")

    schema = document.get("schema")

    if schema == SIGNED_EVIDENCE_SCHEMA:
        return _verify_signed(document, key_registry,
                              target_key=target_key, payload_producer=payload_producer)

    if schema is not None:
        # Чужая/будущая схема: верификатор не умеет её проверять — честный
        # UNKNOWN, никогда не VALID.
        return _result(VERDICT_UNKNOWN, f"схема не поддерживается: {schema!r}")

    if "kind" in document or "evidence_id" in document:
        # Легаси-запись intent_envelope_v01: ядровая структура без подписи.
        return _verify_legacy(document, target_key=target_key,
                              payload_producer=payload_producer)

    return _result(VERDICT_UNKNOWN, "формат свидетельства не распознан")


def _verify_signed(
    document: Mapping[str, Any],
    key_registry: Optional[Mapping[str, Any]],
    *,
    target_key: Optional[str],
    payload_producer: Optional[str],
) -> dict:
    fields = set(document)
    if not {"schema", "evidence"} <= fields <= {"schema", "evidence", "signature"}:
        return _result(VERDICT_REJECTED, "signed-evidence/1: недопустимая структура")

    evidence = document["evidence"]
    if not isinstance(evidence, Mapping):
        return _result(VERDICT_REJECTED, "signed-evidence/1: evidence — объект required")

    signature = document.get("signature")
    if signature is None:
        # Новый формат БЕЗ подписи (поле отсутствует или null): не легаси,
        # а дефект нового конвейера — тот самый дефект доверия из #118.
        try:
            digest = evidence_digest(evidence)
        except TypeError:
            digest = None
        return _result(VERDICT_UNSIGNED, "свидетельство нового формата без подписи",
                       digest=digest)
    if not isinstance(signature, Mapping) or set(signature) != {"alg", "key_id", "value"}:
        return _result(VERDICT_REJECTED, "signature: недопустимая структура")

    if signature["alg"] != SIGNATURE_ALG:
        return _result(VERDICT_REJECTED, f"signature.alg: только {SIGNATURE_ALG}")

    key_id = signature["key_id"]
    if not isinstance(key_id, str) or not key_id:
        return _result(VERDICT_REJECTED, "signature.key_id: непустая строка required")

    try:
        mac = _decode_b64(signature["value"], "signature.value")
    except KeyRegistryError as exc:
        return _result(VERDICT_REJECTED, str(exc))
    if len(mac) != 32:  # HMAC-SHA256 — ровно 32 байта
        return _result(VERDICT_REJECTED, "signature.value: не 32 байта HMAC-SHA256")

    # Реестр нужен только для проверки подписи; его отсутствие — честный
    # UNKNOWN (fail-closed), но структурные reject-ы выше уже отработали.
    if key_registry is None:
        return _result(VERDICT_UNKNOWN,
                       "реестр ключей полномочий не передан — проверить подпись нельзя",
                       key_id=key_id)
    try:
        registry = validate_key_registry(key_registry)
    except KeyRegistryError as exc:
        return _result(VERDICT_UNKNOWN, str(exc), key_id=key_id)

    entry = registry["keys"].get(key_id)
    if entry is None:
        return _result(VERDICT_REJECTED, f"чужой ключ: {key_id} отсутствует в реестре",
                       key_id=key_id)

    # Структурная проверка ядра ДО сравнения MAC — битый payload не авторизуем.
    try:
        _validate_core_evidence(evidence, target_key, payload_producer)
    except ValueError as exc:
        try:
            digest = evidence_digest(evidence)
        except TypeError:
            digest = None
        return _result(VERDICT_REJECTED, str(exc), key_id=key_id, digest=digest)

    try:
        digest = evidence_digest(evidence)
        body = {"schema": SIGNED_EVIDENCE_SCHEMA, "evidence": dict(evidence)}
        expected = hmac.new(_decode_b64(entry["key_b64"], "реестр ключей"),
                            canonical_json(body), hashlib.sha256).digest()
    except TypeError:
        # Неканонизируемый payload проверить нельзя — честный UNKNOWN.
        return _result(VERDICT_UNKNOWN, "payload не канонизируется",
                       key_id=key_id)
    if not hmac.compare_digest(expected, mac):
        return _result(VERDICT_REJECTED,
                       "подпись не сходится: payload подменён или ключ не тот",
                       key_id=key_id, digest=digest)

    # Доверенная идентичность — из реестра; метка продюсера обязана совпадать
    # с ней, иначе свидетель подписан ключом A от имени свидетеля B.
    if evidence["producer"] != entry["witness_id"]:
        return _result(
            VERDICT_REJECTED,
            f"метка продюсера {evidence['producer']!r} не совпадает "
            f"с доверенной идентичностью ключа {entry['witness_id']!r}",
            key_id=key_id, digest=digest)

    if REDISPATCH_KIND not in entry["grants"]:
        return _result(VERDICT_REJECTED,
                       f"ключ {key_id} не имеет полномочия '{REDISPATCH_KIND}'",
                       key_id=key_id, witness_id=entry["witness_id"],
                       digest=digest)

    return _result(
        VERDICT_VERIFIED,
        f"подпись {SIGNATURE_ALG} валидна; свидетель {entry['witness_id']} "
        f"независим и уполномочен ({TRANSITIONAL_NOTE})",
        key_id=key_id, witness_id=entry["witness_id"],
        digest=digest,
    )


def _verify_legacy(
    item: Mapping[str, Any],
    *,
    target_key: Optional[str],
    payload_producer: Optional[str],
) -> dict:
    """Старая неподписанная запись: читается, но помечается PARTIAL.

    Как UNSIGNED_HISTORY в witness-protocol: история честная, но доверять
    подписанной приёмке её нельзя — redispatch она не авторизует.
    """
    try:
        _validate_core_evidence(item, target_key, payload_producer)
    except ValueError as exc:
        try:
            digest = evidence_digest(item)
        except TypeError:
            digest = None
        return _result(VERDICT_REJECTED, f"легаси-запись битая: {exc}",
                       digest=digest)
    return _result(VERDICT_PARTIAL,
                   "легаси-запись без подписи: читается, независимость не "
                   "доказана, redispatch не авторизует",
                   digest=evidence_digest(item))


def authorize_redispatch(
    document: Any,
    key_registry: Optional[Mapping[str, Any]],
    *,
    target_key: Optional[str] = None,
    payload_producer: Optional[str] = None,
) -> dict:
    """Решение recovery-пута intent_envelope: можно ли повторно диспатчить.

    Единственное основание — VERIFIED not_executed свидетельство от
    уполномоченного свидетеля. Во всех остальных случаях операция остаётся
    в безопасном состоянии UNKNOWN (operation_state), авторизации нет.
    """
    decision = verify_evidence(document, key_registry, target_key=target_key,
                               payload_producer=payload_producer)
    decision["operation_state"] = (
        "REDISPATCH_AUTHORIZED" if decision["authorizes_redispatch"] else "UNKNOWN"
    )
    # Инвариант fail-closed — на случай будущих правок вердиктов.
    assert decision["verdict"] != "VALID", "VALID запрещён контрактом #118"
    if decision["verdict"] != VERDICT_VERIFIED:
        assert decision["authorizes_redispatch"] is False
    return decision


__all__ = [
    "SIGNED_EVIDENCE_SCHEMA", "KEY_REGISTRY_SCHEMA", "SIGNATURE_ALG",
    "TRANSITIONAL_NOTE", "MIN_KEY_BYTES", "VERDICTS",
    "VERDICT_VERIFIED", "VERDICT_REJECTED", "VERDICT_UNSIGNED",
    "VERDICT_PARTIAL", "VERDICT_UNKNOWN", "REDISPATCH_KIND",
    "KeyRegistryError",
    "canonical_json", "evidence_digest", "probe_digest",
    "validate_key_registry", "load_key_registry", "sign_evidence",
    "verify_evidence", "authorize_redispatch",
]
