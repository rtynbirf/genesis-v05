#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed production guard: единственный выключатель производства для всех запускающих скриптов.

Производство разрешено, только если одновременно:
  1. PRODUCTION_PIPELINE.json: project_status == "ACTIVE";
  2. если есть operational_freeze: его status == "LIFTED" и lift_decision — номер решения,
     который действительно записан в DECISIONS_LOG.md (снятие паузы не делается правкой одного поля).
Нет файла, битый JSON, неизвестный статус — запрет. Модуль ничего не меняет в пайплайне и творческих артефактах.
"""
from __future__ import annotations

import functools
import json
from pathlib import Path

APO = Path(__file__).resolve().parent.parent
DEFAULT_PIPELINE = APO / "PRODUCTION_PIPELINE.json"


def ensure_production_active(pipeline_path: str | Path = DEFAULT_PIPELINE,
                             decisions_path: str | Path | None = None) -> None:
    path = Path(pipeline_path)
    if not path.is_file():
        raise RuntimeError(f"production state file is missing: {path}")
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"production state cannot be verified: {exc}") from exc
    status = state.get("project_status") if isinstance(state, dict) else None
    if status != "ACTIVE":
        raise RuntimeError(f"project_status={status!r}; explicit ACTIVE status is required "
                           "before ART/MIX/ASSEMBLE/PACKAGE/VERIFY can run")
    freeze = state.get("operational_freeze")
    if freeze is None:
        return
    if not isinstance(freeze, dict) or freeze.get("status") != "LIFTED":
        raise RuntimeError("operational_freeze is not LIFTED; the freeze must be lifted explicitly")
    decision = freeze.get("lift_decision")
    log = Path(decisions_path) if decisions_path else path.with_name("DECISIONS_LOG.md")
    if not isinstance(decision, str) or not decision.strip():
        raise RuntimeError("operational_freeze.lift_decision is missing")
    try:
        logged = log.is_file() and decision in log.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise RuntimeError(f"decision log cannot be read: {exc}") from exc
    if not logged:
        raise RuntimeError(f"lift decision {decision!r} is not recorded in {log.name}")


def requires_active(func):
    """Декоратор: функция-стадия не выполнится при паузе, даже если её импортировали напрямую."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        ensure_production_active()
        return func(*args, **kwargs)
    return wrapper
