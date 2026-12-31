#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты Ed25519-контура signed-evidence/1 — независимость свидетеля.

Критерий (polimat-hub #118, вердикт FAIL 2026-12-30 → закрытие): при
HMAC верификатор держит тот же симметричный секрет, что и свидетель,
— независимость не доказана. Ed25519-контур: у верификатора только
публичный ключ.

- Ed25519 подпись доверенного свидетеля → VERIFIED, transitional=False
- реестр верификатора НЕ содержит приватного материала (структурно)
- подмена payload / чужой ключ / метка продюсера / нет полномочия → REJECTED
- alg-путаница (ключ зарегистрирован под другим алгоритмом) → REJECTED
- HMAC-путь сохранён и честно помечен transitional=True
- registry_independence: смешанный реестр → независимость не полная

Запуск: python3 -m unittest discover -s GENESIS/evidence -p 'test_signed_evidence_ed25519.py' -v
"""
from __future__ import annotations

import base64
import copy
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ed25519_pure as ed  # noqa: E402
import signed_evidence_v01 as se  # noqa: E402

ALPHA_SEED = b"a" * 32     # свидетель alpha (уполномочен)
BETA_SEED = b"b" * 32      # свидетель beta (уполномочен)
GAMMA_SEED = b"c" * 32     # свидетель gamma (БЕЗ полномочия not_executed)
HMAC_SECRET = b"h" * 32    # переходный HMAC-ключ свидетеля delta


def make_registry() -> dict:
    return {
        "schema": se.KEY_REGISTRY_SCHEMA,
        "keys": {
            "alpha-ed": {
                "witness_id": "witness-alpha",
                "alg": se.ALG_ED25519,
                "public_key_b64": base64.b64encode(ed.public_key(ALPHA_SEED)).decode(),
                "grants": [se.REDISPATCH_KIND],
            },
            "beta-ed": {
                "witness_id": "witness-beta",
                "alg": se.ALG_ED25519,
                "public_key_b64": base64.b64encode(ed.public_key(BETA_SEED)).decode(),
                "grants": [se.REDISPATCH_KIND],
            },
            "gamma-ed": {
                "witness_id": "witness-gamma",
                "alg": se.ALG_ED25519,
                "public_key_b64": base64.b64encode(ed.public_key(GAMMA_SEED)).decode(),
                "grants": ["observe_only"],
            },
            "delta-hmac": {
                "witness_id": "witness-delta",
                "alg": se.ALG_HMAC,
                "key_b64": base64.b64encode(HMAC_SECRET).decode(),
                "grants": [se.REDISPATCH_KIND],
            },
        },
    }


def make_evidence(producer: str = "witness-alpha") -> dict:
    return {
        "evidence_id": "ev-0001",
        "kind": "not_executed",
        "target_idempotency_key": "op-42",
        "sha256": se.probe_digest({
            "checked_at_utc": "2026-12-31T00:00:00Z",
            "method": "direct state probe",
            "observed": "operation not found in journal",
        }),
        "probe": {
            "checked_at_utc": "2026-12-31T00:00:00Z",
            "method": "direct state probe",
            "observed": "operation not found in journal",
        },
        "producer": producer,
    }


class RegistryIndependence(unittest.TestCase):
    def test_pure_ed25519_registry_is_independent(self):
        reg = make_registry()
        del reg["keys"]["delta-hmac"]
        ind = se.registry_independence(reg)
        self.assertTrue(ind["independent"])
        self.assertEqual(ind["transitional_keys"], [])
        self.assertIn("alpha-ed", ind["independent_keys"])

    def test_mixed_registry_is_not_independent(self):
        ind = se.registry_independence(make_registry())
        self.assertFalse(ind["independent"])
        self.assertEqual(ind["transitional_keys"], ["delta-hmac"])

    def test_registry_has_no_private_material_for_ed25519(self):
        """Верификатор структурно не получает приватный материал."""
        for entry in make_registry()["keys"].values():
            if entry["alg"] == se.ALG_ED25519:
                self.assertNotIn("key_b64", entry)          # нет симметричного
                self.assertNotIn("seed", entry)             # нет приватного
                public = base64.b64decode(entry["public_key_b64"])
                self.assertEqual(len(public), 32)
                self.assertNotEqual(public, ALPHA_SEED)      # это не сид

    def test_registry_rejects_alg_confusion_fields(self):
        reg = make_registry()
        # Ed25519-запись с симметричным полем вместо публичного ключа
        reg["keys"]["alpha-ed"] = {**reg["keys"]["alpha-ed"]}
        del reg["keys"]["alpha-ed"]["public_key_b64"]
        reg["keys"]["alpha-ed"]["key_b64"] = base64.b64encode(ALPHA_SEED).decode()
        with self.assertRaises(se.KeyRegistryError):
            se.validate_key_registry(reg)


class Ed25519VerifyPath(unittest.TestCase):
    def test_valid_ed25519_verifies_and_is_not_transitional(self):
        doc = se.sign_evidence_ed25519(make_evidence(), "alpha-ed", ALPHA_SEED)
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_VERIFIED)
        self.assertTrue(res["authorizes_redispatch"])
        self.assertEqual(res["alg"], se.ALG_ED25519)
        self.assertFalse(res["transitional"])
        self.assertEqual(res["witness_id"], "witness-alpha")

    def test_second_witness_key_also_verifies(self):
        doc = se.sign_evidence_ed25519(
            make_evidence(producer="witness-beta"), "beta-ed", BETA_SEED)
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_VERIFIED)
        self.assertEqual(res["witness_id"], "witness-beta")

    def test_tampered_payload_rejected(self):
        doc = se.sign_evidence_ed25519(make_evidence(), "alpha-ed", ALPHA_SEED)
        doc["evidence"]["probe"]["observed"] = "подменено после подписи"
        # sha256 ядра больше не сходится с пробой — структурный reject
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)
        self.assertFalse(res["authorizes_redispatch"])

    def test_signature_over_other_body_rejected(self):
        """Подпись alpha над ДРУГИМ свидетельством не проходит как alpha."""
        doc = se.sign_evidence_ed25519(make_evidence(), "alpha-ed", ALPHA_SEED)
        other = se.sign_evidence_ed25519(
            make_evidence(producer="witness-beta"), "beta-ed", BETA_SEED)
        # подставляем чужую подпись к телу alpha
        doc["signature"] = other["signature"]
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)

    def test_unknown_key_rejected(self):
        doc = se.sign_evidence_ed25519(make_evidence(), "stranger-ed", ALPHA_SEED)
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)
        self.assertIn("чужой ключ", res["reason"])

    def test_producer_label_mismatch_rejected(self):
        # подписано ключом alpha, но метка продюсера выдаёт за beta
        doc = se.sign_evidence_ed25519(
            make_evidence(producer="witness-beta"), "alpha-ed", ALPHA_SEED)
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)
        self.assertIn("не совпадает", res["reason"])

    def test_key_without_grant_rejected(self):
        doc = se.sign_evidence_ed25519(
            make_evidence(producer="witness-gamma"), "gamma-ed", GAMMA_SEED)
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)
        self.assertIn("полномочия", res["reason"])

    def test_alg_confusion_between_registry_and_document(self):
        # свидетельство подписано HMAC-ключом delta, key_id указан на Ed25519-ключ
        doc = se.sign_evidence(
            make_evidence(producer="witness-delta"), "delta-hmac", HMAC_SECRET)
        doc["signature"]["key_id"] = "alpha-ed"
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)
        self.assertIn("зарегистрирован под alg", res["reason"])

    def test_ed25519_signature_with_hmac_length_rejected(self):
        doc = se.sign_evidence_ed25519(make_evidence(), "alpha-ed", ALPHA_SEED)
        doc["signature"]["value"] = base64.b64encode(b"x" * 32).decode()
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)
        self.assertIn("не 64 байта", res["reason"])

    def test_authorize_redispatch_states(self):
        doc = se.sign_evidence_ed25519(make_evidence(), "alpha-ed", ALPHA_SEED)
        decision = se.authorize_redispatch(doc, make_registry(),
                                            target_key="op-42")
        self.assertEqual(decision["operation_state"], "REDISPATCH_AUTHORIZED")
        # несвязанное с операцией свидетельство не авторизует её
        decision2 = se.authorize_redispatch(doc, make_registry(),
                                            target_key="op-OTHER")
        self.assertEqual(decision2["verdict"], se.VERDICT_REJECTED)
        self.assertEqual(decision2["operation_state"], "UNKNOWN")

    def test_registry_absent_is_unknown_fail_closed(self):
        doc = se.sign_evidence_ed25519(make_evidence(), "alpha-ed", ALPHA_SEED)
        res = se.verify_evidence(doc, None)
        self.assertEqual(res["verdict"], se.VERDICT_UNKNOWN)
        self.assertFalse(res["authorizes_redispatch"])


class HmacTransitionalCompat(unittest.TestCase):
    def test_hmac_path_still_verifies_but_transitional(self):
        doc = se.sign_evidence(
            make_evidence(producer="witness-delta"), "delta-hmac", HMAC_SECRET)
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_VERIFIED)
        self.assertEqual(res["alg"], se.ALG_HMAC)
        self.assertTrue(res["transitional"])

    def test_hmac_tamper_rejected(self):
        doc = se.sign_evidence(
            make_evidence(producer="witness-delta"), "delta-hmac", HMAC_SECRET)
        doc["evidence"]["probe"]["observed"] = "подменено"
        res = se.verify_evidence(doc, make_registry())
        self.assertEqual(res["verdict"], se.VERDICT_REJECTED)


if __name__ == "__main__":
    unittest.main()
