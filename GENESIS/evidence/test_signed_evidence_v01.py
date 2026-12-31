#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты GENESIS Signed Evidence v1 — машина свидетельств с подписью.

Приёмка трека A (polimat-hub #118, секция C; дефект доверия 2026-12-28):

- валидная подпись доверенного свидетеля        → VERIFIED, redispatch авторизован
- чужой ключ (нет в реестре полномочий)          → REJECTED
- подмена payload при валидной подписи           → REJECTED
- отсутствие подписи (новый формат)              → UNSIGNED
- легаси-запись без подписи (intent_envelope)    → PARTIAL: читается, не авторизует
- реестр недоступен/битый при подписи            → UNKNOWN (fail-closed)
- самозванство продюсера (исходный дефект #118)  → никогда не VERIFIED

Запуск: python3 -m unittest discover -s GENESIS/evidence -p 'test_*.py' -v
"""
import base64
import copy
import hmac
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import signed_evidence_v01 as se  # noqa: E402


# ---------------------------------------------------------------------------
# Оснастка: ключи, реестр, свидетельства
# ---------------------------------------------------------------------------

ALPHA_SECRET = b"a" * 32   # ключ свидетеля alpha (уполномочен)
BETA_SECRET = b"b" * 32    # ключ свидетеля beta (уполномочен)
GAMMA_SECRET = b"c" * 32   # ключ свидетеля gamma (БЕЗ полномочия not_executed)


def b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")


def make_registry() -> dict:
    return {
        "schema": se.KEY_REGISTRY_SCHEMA,
        "keys": {
            "witness-alpha-1": {
                "witness_id": "witness-alpha",
                "alg": se.SIGNATURE_ALG,
                "key_b64": b64(ALPHA_SECRET),
                "grants": ["not_executed"],
            },
            "witness-beta-1": {
                "witness_id": "witness-beta",
                "alg": se.SIGNATURE_ALG,
                "key_b64": b64(BETA_SECRET),
                "grants": ["not_executed"],
            },
            "witness-gamma-1": {
                "witness_id": "witness-gamma",
                "alg": se.SIGNATURE_ALG,
                "key_b64": b64(GAMMA_SECRET),
                "grants": ["read_only"],
            },
        },
    }


def make_core_evidence(**overrides) -> dict:
    """Ядро свидетельства — форма intent_envelope_v01 (совместимость)."""
    probe = {
        "checked_at_utc": "2026-12-31T00:00:00Z",
        "method": "process-table-scan",
        "observed": "no executor process for idem-2026-0001",
    }
    item = {
        "evidence_id": "ev-0001",
        "kind": "not_executed",
        "target_idempotency_key": "idem-2026-0001",
        "sha256": se.probe_digest(probe),
        "probe": probe,
        "producer": "witness-alpha",
    }
    item.update(overrides)
    return item


def signed_doc(**overrides) -> dict:
    core = make_core_evidence()
    doc = se.sign_evidence(core, "witness-alpha-1", ALPHA_SECRET)
    for k, v in overrides.items():
        doc[k] = v
    return doc


class SignedEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.registry = make_registry()

    # -- 1. Позитив: валидная подпись → VERIFIED + авторизация redispatch --

    def test_valid_signature_verified_and_authorizes_redispatch(self):
        doc = signed_doc()
        decision = se.authorize_redispatch(
            doc, self.registry,
            target_key="idem-2026-0001", payload_producer="producer-x")
        self.assertEqual(decision["verdict"], se.VERDICT_VERIFIED)
        self.assertTrue(decision["authorizes_redispatch"])
        self.assertEqual(decision["operation_state"], "REDISPATCH_AUTHORIZED")
        self.assertEqual(decision["witness_id"], "witness-alpha")  # из реестра, не из метки
        self.assertEqual(decision["key_id"], "witness-alpha-1")
        # подпись покрывает канонический дайджест payload
        self.assertEqual(decision["digest"], se.evidence_digest(doc["evidence"]))

    def test_second_trusted_witness_also_verified(self):
        core = make_core_evidence(producer="witness-beta", evidence_id="ev-0002")
        doc = se.sign_evidence(core, "witness-beta-1", BETA_SECRET)
        decision = se.verify_evidence(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_VERIFIED)
        self.assertEqual(decision["witness_id"], "witness-beta")

    # -- 2. Негатив: чужой ключ → REJECTED --

    def test_unknown_key_id_rejected(self):
        core = make_core_evidence()
        doc = se.sign_evidence(core, "witness-alpha-1", ALPHA_SECRET)
        doc["signature"]["key_id"] = "witness-stranger-9"  # нет в реестре
        decision = se.authorize_redispatch(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)
        self.assertFalse(decision["authorizes_redispatch"])
        self.assertEqual(decision["operation_state"], "UNKNOWN")

    def test_wrong_secret_key_rejected(self):
        # подписано ключом, которого нет в реестре (украденная/чужая секунда)
        core = make_core_evidence()
        doc = se.sign_evidence(core, "witness-alpha-1", b"x" * 40)
        decision = se.verify_evidence(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)
        self.assertFalse(decision["authorizes_redispatch"])

    def test_key_without_grant_rejected(self):
        # gamma — доверенный свидетель, но без полномочия not_executed
        core = make_core_evidence(producer="witness-gamma")
        doc = se.sign_evidence(core, "witness-gamma-1", GAMMA_SECRET)
        decision = se.verify_evidence(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)
        self.assertFalse(decision["authorizes_redispatch"])

    # -- 3. Негатив: подмена payload при валидной подписи → REJECTED --

    def test_tampered_probe_observed_rejected(self):
        doc = signed_doc()
        doc["evidence"]["probe"]["observed"] = "executor never ran (ПОДМЕНА)"
        decision = se.authorize_redispatch(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)
        self.assertFalse(decision["authorizes_redispatch"])

    def test_tampered_target_key_rejected(self):
        doc = signed_doc()
        doc["evidence"]["target_idempotency_key"] = "idem-2026-9999"
        decision = se.verify_evidence(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)

    def test_tampered_producer_label_rejected(self):
        # ключ alpha, но метка выдаёт себя за beta — срыв самозванства
        doc = signed_doc()
        doc["evidence"]["producer"] = "witness-beta"
        decision = se.verify_evidence(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)

    def test_signature_binds_schema(self):
        # подмена схемы вне подписи → MAC не сходится
        doc = signed_doc()
        doc["schema"] = "signed-evidence/2"
        decision = se.verify_evidence(doc, self.registry)
        # чужая схема вообще не проходит проверку формата
        self.assertIn(decision["verdict"], {se.VERDICT_REJECTED, se.VERDICT_UNKNOWN})
        self.assertFalse(decision["authorizes_redispatch"])

    def test_bad_signature_value_rejected(self):
        doc = signed_doc()
        doc["signature"]["value"] = "!!!not-base64!!!"
        self.assertEqual(se.verify_evidence(doc, self.registry)["verdict"],
                         se.VERDICT_REJECTED)
        doc["signature"]["value"] = b64(b"short")
        self.assertEqual(se.verify_evidence(doc, self.registry)["verdict"],
                         se.VERDICT_REJECTED)

    def test_bad_signature_alg_rejected(self):
        doc = signed_doc()
        doc["signature"]["alg"] = "md5"
        self.assertEqual(se.verify_evidence(doc, self.registry)["verdict"],
                         se.VERDICT_REJECTED)

    # -- 4. Отсутствие подписи → UNSIGNED --

    def test_missing_signature_field_unsigned(self):
        doc = signed_doc()
        del doc["signature"]
        decision = se.authorize_redispatch(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_UNSIGNED)
        self.assertFalse(decision["authorizes_redispatch"])
        self.assertEqual(decision["operation_state"], "UNKNOWN")

    def test_null_signature_unsigned(self):
        doc = signed_doc(signature=None)
        decision = se.verify_evidence(doc, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_UNSIGNED)
        self.assertFalse(decision["authorizes_redispatch"])

    # -- 5. Легаси: старые неподписанные записи → PARTIAL (читаются) --

    def test_legacy_unsigned_record_partial_but_readable(self):
        legacy = make_core_evidence()  # формат intent_envelope_v01: без схемы/подписи
        decision = se.verify_evidence(legacy, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_PARTIAL)
        self.assertFalse(decision["authorizes_redispatch"])
        # запись читается: дайджест считается от реального payload
        self.assertEqual(decision["digest"], se.evidence_digest(legacy))

    def test_legacy_tampered_record_rejected(self):
        legacy = make_core_evidence()
        legacy["probe"]["observed"] = "подменено задним числом"
        decision = se.verify_evidence(legacy, self.registry)
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)
        self.assertFalse(decision["authorizes_redispatch"])

    def test_legacy_producer_not_independent_rejected(self):
        legacy = make_core_evidence(producer="producer-x")
        decision = se.verify_evidence(
            legacy, self.registry, payload_producer="producer-x")
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)

    # -- 6. Реестр недоступен → UNKNOWN (fail-closed, никогда VALID) --

    def test_registry_missing_unknown(self):
        doc = signed_doc()
        decision = se.authorize_redispatch(doc, None)
        self.assertEqual(decision["verdict"], se.VERDICT_UNKNOWN)
        self.assertFalse(decision["authorizes_redispatch"])
        self.assertEqual(decision["operation_state"], "UNKNOWN")

    def test_registry_invalid_unknown(self):
        doc = signed_doc()
        for broken in ({}, {"schema": "wrong", "keys": {}},
                       {"schema": se.KEY_REGISTRY_SCHEMA, "keys": {}}):
            decision = se.verify_evidence(doc, broken)
            self.assertEqual(decision["verdict"], se.VERDICT_UNKNOWN)

    def test_unrecognized_document_unknown(self):
        for garbage in (None, 42, "строка", {"foo": "bar"}, []):
            decision = se.verify_evidence(garbage, self.registry)
            self.assertEqual(decision["verdict"], se.VERDICT_UNKNOWN)
            self.assertFalse(decision["authorizes_redispatch"])

    # -- 7. Исходный дефект #118: самозванство продюсера закрыто --

    def test_producer_cannot_impersonate_witness(self):
        """Продюсер payload пишет NOT_EXECUTED от имени другого «свидетеля».

        Раньше: метка продюсера + пересчитанный дайджест проходили проверку
        независимости. Теперь: без ключа свидетеля из реестра такое
        свидетельство не VERIFIED никогда — ни PARTIAL, ни UNSIGNED не
        авторизуют redispatch.
        """
        fake = make_core_evidence(producer="witness-alpha")  # выдаёт себя за alpha
        # самозванец не владеет ключом alpha: подписать не может
        self.assertNotEqual(
            hmac.new(b"impostor-key" + b"0" * 20,
                     se.canonical_json({"schema": se.SIGNED_EVIDENCE_SCHEMA,
                                        "evidence": fake}),
                     hashlib.sha256).digest(),
            hmac.new(ALPHA_SECRET,
                     se.canonical_json({"schema": se.SIGNED_EVIDENCE_SCHEMA,
                                        "evidence": fake}),
                     hashlib.sha256).digest())
        # неподписанная подделка нового формата — UNSIGNED, легаси — PARTIAL:
        for fake_doc in (dict(schema=se.SIGNED_EVIDENCE_SCHEMA, evidence=fake),
                         fake):
            decision = se.authorize_redispatch(
                fake_doc, self.registry, payload_producer="producer-x")
            self.assertNotEqual(decision["verdict"], se.VERDICT_VERIFIED)
            self.assertFalse(decision["authorizes_redispatch"])
            self.assertEqual(decision["operation_state"], "UNKNOWN")

    def test_no_valid_verdict_exists(self):
        """Статуса VALID не существует вовсе — контракт #118."""
        self.assertNotIn("VALID", se.VERDICTS)
        self.assertEqual(
            se.VERDICTS,
            {"VERIFIED", "REJECTED", "UNSIGNED", "PARTIAL", "UNKNOWN"})

    def test_every_non_verified_verdict_denies_redispatch(self):
        """Инвариант fail-closed по всем путям отказов."""
        cases = [
            ({}, se.VERDICT_UNKNOWN),                                    # пустой/нераспознанный формат
            (make_core_evidence(), se.VERDICT_PARTIAL),                  # легаси
            (dict(schema=se.SIGNED_EVIDENCE_SCHEMA,
                  evidence=make_core_evidence()), se.VERDICT_UNSIGNED),  # без подписи
            (signed_doc(), se.VERDICT_UNKNOWN),                          # валидная подпись, но реестра нет
        ]
        for doc, expected in cases:
            decision = se.authorize_redispatch(doc, None)
            self.assertEqual(decision["verdict"], expected)
            self.assertFalse(decision["authorizes_redispatch"])
            self.assertEqual(decision["operation_state"], "UNKNOWN")

    # -- 8. Реестр: загрузка из файла и валидация --

    def test_registry_roundtrip_via_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "witness_keys.json"
            path.write_text(json.dumps(make_registry()), encoding="utf-8")
            loaded = se.load_key_registry(path)
            self.assertEqual(loaded["keys"]["witness-alpha-1"]["witness_id"],
                             "witness-alpha")
            doc = signed_doc()
            self.assertEqual(
                se.verify_evidence(doc, loaded)["verdict"], se.VERDICT_VERIFIED)

    def test_registry_short_key_rejected(self):
        bad = make_registry()
        bad["keys"]["witness-alpha-1"]["key_b64"] = b64(b"too-short")
        with self.assertRaises(se.KeyRegistryError):
            se.validate_key_registry(bad)

    def test_registry_missing_file_raises(self):
        with self.assertRaises(se.KeyRegistryError):
            se.load_key_registry("/nonexistent/witness_keys.json")

    def test_registry_bad_json_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.json"
            path.write_text("{not json", encoding="utf-8")
            with self.assertRaises(se.KeyRegistryError):
                se.load_key_registry(path)

    # -- 9. Канонизация и подпись: детерминизм и семантика --

    def test_canonical_json_deterministic(self):
        a = {"b": 1, "a": {"d": 2, "c": [3, 4]}}
        b = {"a": {"c": [3, 4], "d": 2}, "b": 1}
        self.assertEqual(se.canonical_json(a), se.canonical_json(b))
        self.assertEqual(se.canonical_json(a), b'{"a":{"c":[3,4],"d":2},"b":1}')

    def test_signature_covers_schema_and_payload(self):
        core = make_core_evidence()
        doc = se.sign_evidence(core, "witness-alpha-1", ALPHA_SECRET)
        body = {"schema": se.SIGNED_EVIDENCE_SCHEMA, "evidence": core}
        expected = hmac.new(ALPHA_SECRET, se.canonical_json(body),
                            hashlib.sha256).digest()
        self.assertEqual(doc["signature"]["value"], b64(expected))
        self.assertEqual(doc["signature"]["alg"], se.SIGNATURE_ALG)

    def test_sign_evidence_validates_core(self):
        broken = make_core_evidence()
        broken["sha256"] = "0" * 64  # дайджест не сходится с пробой
        with self.assertRaises(ValueError):
            se.sign_evidence(broken, "witness-alpha-1", ALPHA_SECRET)

    def test_sign_evidence_rejects_short_secret(self):
        with self.assertRaises(ValueError):
            se.sign_evidence(make_core_evidence(), "witness-alpha-1", b"short")

    def test_target_key_binding_enforced(self):
        doc = signed_doc()
        decision = se.verify_evidence(doc, self.registry,
                                      target_key="idem-OTHER-op")
        self.assertEqual(decision["verdict"], se.VERDICT_REJECTED)

    def test_probe_digest_matches_intent_envelope_semantics(self):
        # compute_digest(probe) в intent_envelope = sha256(canonical json probe)
        probe = {"checked_at_utc": "2026-12-31T00:00:00Z",
                 "method": "m", "observed": "o"}
        self.assertEqual(se.probe_digest(probe), se.evidence_digest(probe))
        self.assertRegex(se.probe_digest(probe), r"^[0-9a-f]{64}$")

    def test_deep_copy_signature_still_verified(self):
        doc = signed_doc()
        clone = copy.deepcopy(doc)
        self.assertEqual(
            se.verify_evidence(clone, self.registry)["verdict"],
            se.VERDICT_VERIFIED)


if __name__ == "__main__":
    unittest.main()
