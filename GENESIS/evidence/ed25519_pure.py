#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ed25519 на чистой стандартной библиотеке Python (RFC 8032).

Зачем: закон критерия (2026-12-31, статья 6) требует независимости
свидетеля от верификатора. Переходная схема signed-evidence/1 на
HMAC-SHA256 закрывает самозванство, но симметрична: верификатор держит
тот же секрет, что и свидетель, — независимость неполная (зафиксировано
polimat-hub #118, критериальный вердикт FAIL от 2026-12-30). Ed25519
асимметричен: свидетель подписывает приватным ключом, верификатору
достаточно публичного — секрет у верификатора отсутствует.

Дом-закон genesis-v05 — stdlib-only (новых зависимостей в исполняемое
ядро не добавлять). Этот модуль использует только ``hashlib.sha512``
и целочисленную арифметику — зависимостей нет.

Правильность: реализация следует RFC 8032 (раздел 5.1) и проверяется
официальными тест-векторами RFC 8032 §7.1 в ``test_ed25519_pure.py``
(три вектора + вектор с 1023-байтным сообщением). Тест-векторы —
единственный принятый здесь источник истинности.

Производительность (честно): аффинные координаты, одна операция
scalarmult ≈ 20–40 мс на CPython — достаточно для подписи/проверки
единичных свидетельств; не для массовых операций. Скорость обменена
на читаемость и отсутствие зависимостей.

Python stdlib only. Без сети, без I/O, без глобального состояния.
"""
from __future__ import annotations

import hashlib

# --- параметры кривой (RFC 8032, раздел 5.1) -------------------------------
P = 2**255 - 19                          # поле
L = 2**252 + 27742317777372353535851937790883648493   # порядок базовой точки
D = (-121665 * pow(121666, P - 2, P)) % P            # d = -121665/121666

KEY_BYTES = 32                           # приватный сид и публичный ключ
SIG_BYTES = 64                           # подпись: R (32) + S (32)


def _sha512(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()


def _inv(x: int) -> int:
    return pow(x, P - 2, P)


def _xrecover(y: int) -> int:
    """Квадратный корень x для точки на кривой; fail-closed при вырождении."""
    xx = (y * y - 1) * _inv(D * y * y + 1) % P
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P != 0:
        x = x * pow(2, (P - 1) // 4, P) % P
    if (x * x - xx) % P != 0:
        raise ValueError("точка не на кривой: нет корня")
    return x


_BY = (4 * _inv(5)) % P
_BX = _xrecover(_BY)
if _BX & 1:
    # Канонический B RFC 8032 имеет чётный x (знаковый бит кодировки 0);
    # _xrecover возвращает любой из корней — фиксируем чётный.
    _BX = P - _BX
_B = (_BX, _BY)                          # базовая точка


def _on_curve(point: tuple[int, int]) -> bool:
    x, y = point
    return (-x * x + y * y - 1 - D * x * x * y * y) % P == 0


def _add(p1: tuple[int, int], p2: tuple[int, int]) -> tuple[int, int]:
    """Сложение точек в аффинных координатах (скрутка Эдвардса)."""
    x1, y1 = p1
    x2, y2 = p2
    k = D * x1 * x2 * y1 * y2
    x3 = (x1 * y2 + x2 * y1) * _inv(1 + k)
    y3 = (y1 * y2 + x1 * x2) * _inv(1 - k)
    return (x3 % P, y3 % P)


def _scalar_mult(point: tuple[int, int], scalar: int) -> tuple[int, int]:
    """[scalar]·point двойным сложением (double-and-add)."""
    result: tuple[int, int] = (0, 1)     # нейтральный элемент
    addend = point
    while scalar:
        if scalar & 1:
            result = _add(result, addend)
        addend = _add(addend, addend)
        scalar >>= 1
    return result


def _encode_point(point: tuple[int, int]) -> bytes:
    x, y = point
    return (y | ((x & 1) << 255)).to_bytes(KEY_BYTES, "little")


def _decode_point(data: bytes) -> tuple[int, int]:
    if len(data) != KEY_BYTES:
        raise ValueError("точка: 32 байта required")
    value = int.from_bytes(data, "little")
    sign = value >> 255
    y = value & ((1 << 255) - 1)
    if y >= P:
        raise ValueError("точка: y вне поля")
    x = _xrecover(y)
    if x & 1 != sign:
        x = P - x
    if x == 0 and sign == 1:
        raise ValueError("точка: неканоническая кодировка x=0/sign=1")
    point = (x, y)
    if not _on_curve(point):
        raise ValueError("точка не на кривой")
    return point


def _secret_clamp(h32: bytes) -> int:
    """RFC 8032: биты 0–2 в 0, бит 254 в 1, бит 255 в 0."""
    a = int.from_bytes(h32, "little")
    a &= ~7
    a |= (1 << 254)
    a &= (1 << 255) - 1
    return a


def public_key(seed: bytes) -> bytes:
    """Публичный ключ (32 байта) из сида (32 байта). Детерминирован."""
    if len(seed) != KEY_BYTES:
        raise ValueError(f"seed: {KEY_BYTES} байта required")
    h = _sha512(seed)
    a = _secret_clamp(h[:32])
    return _encode_point(_scalar_mult(_B, a))


def sign(message: bytes, seed: bytes) -> bytes:
    """Детерминированная подпись RFC 8032 (64 байта)."""
    if len(seed) != KEY_BYTES:
        raise ValueError(f"seed: {KEY_BYTES} байта required")
    h = _sha512(seed)
    a = _secret_clamp(h[:32])
    prefix = h[32:]
    public = _encode_point(_scalar_mult(_B, a))

    r = int.from_bytes(_sha512(prefix + message), "little") % L
    r_point = _scalar_mult(_B, r)
    r_encoded = _encode_point(r_point)
    k = int.from_bytes(_sha512(r_encoded + public + message), "little") % L
    s = (r + k * a) % L
    return r_encoded + s.to_bytes(KEY_BYTES, "little")


def verify(signature: bytes, message: bytes, public: bytes) -> bool:
    """Проверка подписи: [S]B == R + [k]A. Никаких исключений — только bool."""
    try:
        if len(signature) != SIG_BYTES:
            return False
        if len(public) != KEY_BYTES:
            return False
        r_point = _decode_point(signature[:KEY_BYTES])
        a_point = _decode_point(public)
        s = int.from_bytes(signature[KEY_BYTES:], "little")
        if s >= L:
            return False
        k = int.from_bytes(_sha512(signature[:KEY_BYTES] + public + message),
                           "little") % L
        left = _scalar_mult(_B, s)
        right = _add(r_point, _scalar_mult(a_point, k))
        return left == right
    except (ValueError, OverflowError):
        return False


__all__ = ["P", "L", "D", "KEY_BYTES", "SIG_BYTES",
           "public_key", "sign", "verify"]
