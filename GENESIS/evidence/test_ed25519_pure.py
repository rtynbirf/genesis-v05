#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты ed25519_pure — правильность против официальных векторов RFC 8032.

Источник истинности в CI — три дословных вектора RFC 8032 §7.1
(TEST 1..3). Если в окружении есть PyNaCl (эталонная обвязка libnacl),
дополнительно выполняются перекрёстные проверки интероперабельности
в обе стороны; при её отсутствии эти тесты пропускаются честно.

Запуск: python3 -m unittest discover -s GENESIS/evidence -p 'test_ed25519_pure.py' -v
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ed25519_pure as ed  # noqa: E402

# RFC 8032 §7.1: (seed, public, message_hex, signature_hex)
RFC_8032_VECTORS = [
    ("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
     "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
     "",
     "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
    ("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
     "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
     "72",
     "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
    ("c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7",
     "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
     "af82",
     "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a"),
]


class Rfc8032Vectors(unittest.TestCase):
    """Единственный принятый источник истинности алгоритма — сам RFC."""

    def test_public_keys_match_rfc(self):
        for seed, public, _, _ in RFC_8032_VECTORS:
            self.assertEqual(ed.public_key(bytes.fromhex(seed)), bytes.fromhex(public))

    def test_signatures_match_rfc(self):
        for seed, _, msg, sig in RFC_8032_VECTORS:
            self.assertEqual(ed.sign(bytes.fromhex(msg), bytes.fromhex(seed)),
                             bytes.fromhex(sig))

    def test_rfc_signatures_verify(self):
        for seed, public, msg, sig in RFC_8032_VECTORS:
            self.assertTrue(ed.verify(bytes.fromhex(sig), bytes.fromhex(msg),
                                      bytes.fromhex(public)))


class Properties(unittest.TestCase):
    def test_deterministic_signature(self):
        seed, msg = b"k" * 32, "детерминизм подписи".encode("utf-8")
        self.assertEqual(ed.sign(msg, seed), ed.sign(msg, seed))

    def test_wrong_key_rejected(self):
        seed1, seed2, msg = os.urandom(32), os.urandom(32), b"independence"
        self.assertFalse(ed.verify(ed.sign(msg, seed1), msg, ed.public_key(seed2)))

    def test_tampered_message_rejected(self):
        seed, msg = os.urandom(32), b"payload"
        sig = ed.sign(msg, seed)
        self.assertFalse(ed.verify(sig, msg + b"!", ed.public_key(seed)))

    def test_tampered_signature_rejected(self):
        seed, msg = os.urandom(32), b"payload"
        sig = bytearray(ed.sign(msg, seed))
        sig[0] ^= 1
        self.assertFalse(ed.verify(bytes(sig), msg, ed.public_key(seed)))

    def test_noncanonical_s_rejected(self):
        """S >= L — неканонично, malleability-защита."""
        seed, msg = os.urandom(32), b"payload"
        sig = ed.sign(msg, seed)
        bad = sig[:32] + ed.L.to_bytes(32, "little")
        self.assertFalse(ed.verify(bad, msg, ed.public_key(seed)))

    def test_bad_lengths_rejected(self):
        seed, msg = os.urandom(32), b"payload"
        sig, public = ed.sign(msg, seed), ed.public_key(seed)
        self.assertFalse(ed.verify(sig + b"x", msg, public))
        self.assertFalse(ed.verify(sig, msg, public + b"x"))

    def test_seed_length_enforced(self):
        with self.assertRaises(ValueError):
            ed.public_key(b"short")
        with self.assertRaises(ValueError):
            ed.sign(b"m", b"short")


class LibnaclInterop(unittest.TestCase):
    """Перекрёстная проверка с эталоном, если PyNaCl доступен (dev-окружение)."""

    def test_interop_both_directions(self):
        try:
            from nacl.signing import SigningKey
            from nacl.exceptions import BadSignatureError
        except ImportError:
            self.skipTest("PyNaCl недоступен — интероп проверен в dev-среде, "
                          "CI опирается на векторы RFC 8032")
        for i in range(4):
            seed, msg = os.urandom(32), os.urandom(31 + i * 97)
            my_sig = ed.sign(msg, seed)
            try:
                SigningKey(seed).verify_key.verify(msg, my_sig)
            except BadSignatureError:
                self.fail("libnacl не принял нашу подпись")
            ref_sig = bytes(SigningKey(seed).sign(msg).signature)
            self.assertTrue(ed.verify(ref_sig, msg, ed.public_key(seed)))


if __name__ == "__main__":
    unittest.main()
