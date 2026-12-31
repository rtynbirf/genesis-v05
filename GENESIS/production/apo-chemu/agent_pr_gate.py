#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Политика работы агентов над воротами G0–G7 «А ПОЧЕМУ?».

Проверяет PR от имени ветки:
  agent/<роль>/<изделие>/<ворота>   — исполнитель сдаёт работу по воротам;
  review/<роль>/<изделие>/<ворота>  — независимый ревьюер выносит вердикт.
Правила (роли, ревьюеры, области изменений) читаются из AGENT_WORK_RULES.json
БАЗОВОЙ ветки: агент не может изменить их в собственном PR.

Ничего не меняет в реестре, не ставит PASS и не создаёт sign-off.
stdlib-only; Python 3.12+.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

APO = "GENESIS/production/apo-chemu"
PIPE = f"{APO}/PRODUCTION_PIPELINE.json"
RULES = f"{APO}/AGENT_WORK_RULES.json"
REVIEWS = f"{APO}/reviews"
GATES = [f"G{i}" for i in range(8)]
WORK_BRANCH = re.compile(r"^agent/([a-z][a-z_]+)/([a-z0-9][a-z0-9-]*)/(G[0-7])$")
REVIEW_BRANCH = re.compile(r"^review/([a-z][a-z_]+)/([a-z0-9][a-z0-9-]*)/(G[0-7])$")
REVIEW_FILE = re.compile(r"^([a-z0-9][a-z0-9-]*)__(G[0-7])\.r(\d+)\.json$")
TRAILER = re.compile(r"^Agent-Role:\s*([a-z_]+)\s*$", re.M)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ---------- чистые функции (покрыты тестами) ----------

def glob_match(pattern: str, path: str) -> bool:
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"; i += 3
        elif pattern.startswith("**", i):
            out += ".*"; i += 2
        elif pattern[i] == "*":
            out += "[^/]*"; i += 1
        elif pattern[i] == "?":
            out += "[^/]"; i += 1
        else:
            out += re.escape(pattern[i]); i += 1
    return re.fullmatch(out, path) is not None


def expand(patterns: list[str], product: str) -> list[str]:
    n = re.search(r"(\d{3})$", product)
    if not n:
        return []
    k = n.group(1)
    names = {"ep": f"ep{k}", "pilot": f"PILOT_{k}", "episode": f"EPISODE_{k}", "episode_short": f"EP{k}"}
    return [p.format(**names) for p in patterns]


def gate_state(rules: dict, pipeline: dict, reviews: dict, product: str, gate: str) -> str:
    """open | in_review | changes_requested | accepted."""
    status = pipeline["products"][product]["gates"][gate].get("status")
    key = f"{product}:{gate}"
    revs = reviews.get(key, [])
    if revs:
        verdict = revs[-1][1].get("verdict")
        if verdict in ("accepted", "changes_requested"):
            return verdict
    if key in rules.get("legacy_exempt", []):
        return "accepted" if status == "PASS" else "open"  # legacy: закрыто до введения системы
    return "in_review" if status == "PASS" else "open"  # default-deny: ревью обязательно


def pipeline_changes(base: dict, head: dict) -> set[tuple]:
    ch: set[tuple] = set()
    for k in set(base) | set(head):
        if k != "products" and base.get(k) != head.get(k):
            ch.add(("top", k))
    bp, hp = base.get("products", {}), head.get("products", {})
    for prod in set(bp) | set(hp):
        b, h = bp.get(prod), hp.get(prod)
        if b is None or h is None:
            ch.add(("product", prod)); continue
        for k in set(b) | set(h):
            if k != "gates" and b.get(k) != h.get(k):
                ch.add(("productkey", prod, k))
        bg, hg = b.get("gates", {}), h.get("gates", {})
        for g in set(bg) | set(hg):
            if bg.get(g) != hg.get(g):
                ch.add(("gate", prod, g))
    return ch


def check_trailers(messages: list[str], role: str) -> list[str]:
    errs = []
    if not messages:
        errs.append("в PR нет коммитов для проверки trailer Agent-Role")
    for i, msg in enumerate(messages, 1):
        found = TRAILER.findall(msg)
        if not found:
            errs.append(f"коммит #{i}: нет trailer «Agent-Role: {role}»")
        elif set(found) != {role}:
            errs.append(f"коммит #{i}: Agent-Role={sorted(set(found))}, ожидалась {role}")
    return errs


def check_work(rules: dict, base_pipe: dict, head_pipe: dict | None, reviews: dict,
               role: str, product: str, gate: str, changed: list[str]) -> list[str]:
    errs: list[str] = []
    if role != rules["roles"].get(gate):
        errs.append(f"роль {role} не владеет {gate} (владелец: {rules['roles'].get(gate)})")
    gates = base_pipe.get("products", {}).get(product, {}).get("gates", {})
    if gate not in gates:
        return errs + [f"ворота {product}:{gate} отсутствуют в реестре"]
    state = gate_state(rules, base_pipe, reviews, product, gate)
    if state not in ("open", "changes_requested"):
        errs.append(f"{product}:{gate} в состоянии «{state}» — новая работа не принимается")
    for earlier in GATES[:GATES.index(gate)]:
        es = gate_state(rules, base_pipe, reviews, product, earlier)
        if es != "accepted":
            errs.append(f"предыдущие ворота {earlier} не приняты (состояние «{es}») — следующий этап закрыт")
    forbidden = rules["global_forbidden"]
    allowed = expand(rules["scopes"].get(gate, []) + rules.get("common_scope", []), product)
    for f in changed:
        if any(glob_match(x, f) for x in forbidden):
            errs.append(f"запрещённый путь: {f}")
        elif f == PIPE:
            continue
        elif not any(glob_match(x, f) for x in allowed):
            errs.append(f"вне области ворот {gate}/{product}: {f}")
    if PIPE in changed:
        if head_pipe is None:
            errs.append("реестр изменён, но не читается как JSON")
        else:
            for c in sorted(pipeline_changes(base_pipe, head_pipe), key=str):
                if c[0] == "top" and c[1] in rules["pipeline_top_free"]:
                    continue
                if c[0] == "gate" and c[1] == product and c[2] == gate:
                    b = base_pipe["products"][product]["gates"][gate].get("signoff")
                    h = head_pipe["products"][product]["gates"][gate].get("signoff")
                    if b != h:
                        errs.append("исполнитель не может менять signoff (человеческая приёмка)")
                    continue
                errs.append(f"реестр: изменено вне своих ворот: {c}")
    return errs


def validate_review(doc: Any, role: str, product: str, gate: str, gate_status: str) -> list[str]:
    if not isinstance(doc, dict):
        return ["файл ревью — не JSON-объект"]
    errs = []
    for k, t in (("product", str), ("gate", str), ("reviewer_role", str), ("verdict", str),
                 ("date", str), ("checklist", list), ("findings", list)):
        if not isinstance(doc.get(k), t):
            errs.append(f"ревью: поле {k} отсутствует или неверного типа")
    if errs:
        return errs
    if (doc["product"], doc["gate"], doc["reviewer_role"]) != (product, gate, role):
        errs.append("ревью: product/gate/reviewer_role не совпадают с веткой")
    if doc["verdict"] not in ("accepted", "changes_requested"):
        errs.append("ревью: verdict должен быть accepted или changes_requested")
    if not DATE.match(doc["date"]):
        errs.append("ревью: date должна быть YYYY-MM-DD")
    cl = doc["checklist"]
    if not cl or not all(isinstance(x, dict) and isinstance(x.get("item"), str) and x["item"].strip()
                         and x.get("result") in ("pass", "fail") for x in cl):
        errs.append("ревью: checklist — непустой список {item, result: pass|fail}")
    if doc["verdict"] == "accepted":
        if any(isinstance(x, dict) and x.get("result") != "pass" for x in cl):
            errs.append("ревью: accepted невозможен при пунктах fail")
        if gate_status != "PASS":
            errs.append(f"ревью: accepted невозможен, пока {product}:{gate} в реестре {gate_status}, а не PASS")
    elif doc["verdict"] == "changes_requested":
        fs = doc["findings"]
        if not fs or not all(isinstance(x, dict) and str(x.get("problem", "")).strip()
                             and str(x.get("required", "")).strip() for x in fs):
            errs.append("ревью: changes_requested требует findings с непустыми problem и required")
    return errs


def check_review(rules: dict, base_pipe: dict, reviews: dict, role: str, product: str, gate: str,
                 changed: list[str], read_head) -> list[str]:
    errs: list[str] = []
    key = f"{product}:{gate}"
    gates = base_pipe.get("products", {}).get(product, {}).get("gates", {})
    if gate not in gates:
        return [f"ворота {key} отсутствуют в реестре"]
    if role == rules["roles"].get(gate):
        errs.append("ревьюер не может совпадать с исполнителем ворот")
    if role not in rules["reviewers"].get(gate, []):
        errs.append(f"роль {role} не вправе ревьюить {gate} (допустимы: {rules['reviewers'].get(gate)})")
    if key in rules.get("legacy_exempt", []):
        errs.append(f"{key} в legacy_exempt — вердикт не нужен")
    state = gate_state(rules, base_pipe, reviews, product, gate)
    if state not in ("in_review", "changes_requested"):
        errs.append(f"{key} в состоянии «{state}» — ревью сейчас не принимается")
    n = len(reviews.get(key, [])) + 1
    expect = f"{REVIEWS}/{product}__{gate}.r{n}.json"
    if sorted(changed) != [expect]:
        return errs + [f"PR ревьюера меняет ровно один файл {expect}; изменено: {sorted(changed)}"]
    text = read_head(expect)
    try:
        doc = json.loads(text) if text is not None else None
    except ValueError:
        doc = None
    return errs + validate_review(doc, role, product, gate, gates[gate].get("status", ""))


# ---------- слой git ----------

def _git(root: Path, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


def _show(root: Path, ref: str, rel: str) -> str | None:
    rc, out = _git(root, "show", f"{ref}:{rel}")
    return out if rc == 0 else None


def _reviews_at(root: Path, ref: str) -> dict[str, list]:
    rc, out = _git(root, "ls-tree", "--name-only", ref, f"{REVIEWS}/")
    res: dict[str, list] = {}
    for line in out.splitlines() if rc == 0 else []:
        m = REVIEW_FILE.match(line.rsplit("/", 1)[-1])
        if not m:
            continue
        try:
            doc = json.loads(_show(root, ref, line) or "")
        except ValueError:
            doc = {}
        res.setdefault(f"{m.group(1)}:{m.group(2)}", []).append((int(m.group(3)), doc))
    for v in res.values():
        v.sort(key=lambda x: x[0])
    return res


def _reviews_tree(root: Path) -> dict[str, list]:
    res: dict[str, list] = {}
    d = root / REVIEWS
    for p in sorted(d.iterdir()) if d.is_dir() else []:
        m = REVIEW_FILE.match(p.name)
        if m:
            try:
                doc = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                doc = {}
            res.setdefault(f"{m.group(1)}:{m.group(2)}", []).append((int(m.group(3)), doc))
    for v in res.values():
        v.sort(key=lambda x: x[0])
    return res


def cmd_check_pr(a: argparse.Namespace) -> int:
    root = Path(a.root).resolve()
    m, kind = WORK_BRANCH.match(a.branch), "work"
    if not m:
        m, kind = REVIEW_BRANCH.match(a.branch), "review"
    if not m:
        # Fail-closed (Refs #57): ветка объявляет agent/review-работу префиксом,
        # но не соответствует канону agent/<роль>/<изделие>/<G0-7> (или review/...).
        # Политика не может проверить роль/область/signoff/PAUSE для такой ветки,
        # поэтому молчаливый пропуск (return 0) — это обход гейта. BLOCKED.
        if a.branch.startswith(("agent/", "review/")):
            print(f"[agent-pr-gate] ветка «{a.branch}» объявляет agent/review-работу, но не соответствует "
                  "канону agent/<роль>/<изделие>/<G0-7> или review/<роль>/<изделие>/<G0-7>.")
            print("ИТОГ: BLOCKED — fail-closed: роль/область/signoff/PAUSE непроверяемы (Refs #57).")
            return 1
        print(f"[agent-pr-gate] ветка «{a.branch}» не agent/* и не review/* — политикой не управляется.")
        return 0
    role, product, gate = m.groups()
    rules_text = _show(root, a.base, RULES)
    if rules_text is None:
        print("[agent-pr-gate] ВНИМАНИЕ: в базовой ветке нет AGENT_WORK_RULES.json — беру из PR (режим ввода в эксплуатацию).")
        rules_text = (root / RULES).read_text(encoding="utf-8")
    rules = json.loads(rules_text)
    base_text = _show(root, a.base, PIPE)
    if base_text is None:
        print("FATAL: в базовой ветке нет PRODUCTION_PIPELINE.json", file=sys.stderr)
        return 2
    base_pipe = json.loads(base_text)
    if base_pipe.get("project_status") == "PAUSED":
        print("[agent-pr-gate] GLOBAL FREEZE ACTIVE: проект «А ПОЧЕМУ?» приостановлен; agent/review PR запрещён.")
        print("ИТОГ: BLOCKED — требуется явное снятие общей приостановки.")
        return 1
    reviews = _reviews_at(root, a.base)
    rc, out = _git(root, "diff", "--name-only", f"{a.base}...{a.head}")
    if rc != 0:
        print("FATAL: не удалось получить список изменённых файлов", file=sys.stderr)
        return 2
    changed = [x for x in out.splitlines() if x]
    rc, revs = _git(root, "rev-list", "--no-merges", f"{a.base}..{a.head}")
    messages = [_git(root, "show", "-s", "--format=%B", h)[1] for h in revs.split()] if rc == 0 else []
    errs = check_trailers(messages, role)
    if kind == "work":
        try:
            head_pipe = json.loads(_show(root, a.head, PIPE) or "")
        except ValueError:
            head_pipe = None
        errs += check_work(rules, base_pipe, head_pipe, reviews, role, product, gate, changed)
    else:
        errs += check_review(rules, base_pipe, reviews, role, product, gate, changed,
                             lambda rel: _show(root, a.head, rel))
    print(f"[agent-pr-gate] {kind}: роль={role} изделие={product} ворота={gate} файлов={len(changed)}")
    for e in errs:
        print(f"  ✗ {e}")
    if errs:
        print(f"ИТОГ: НАРУШЕНИЙ {len(errs)}")
        return 1
    print("ИТОГ: нарушений нет")
    return 0


def cmd_status(a: argparse.Namespace) -> int:
    root = Path(a.root).resolve()
    rules = json.loads((root / RULES).read_text(encoding="utf-8"))
    pipe = json.loads((root / PIPE).read_text(encoding="utf-8"))
    reviews = _reviews_tree(root)
    if pipe.get("project_status") == "PAUSED":
        out = {product: {g: "PAUSED" for g in GATES if g in p["gates"]}
               for product, p in sorted(pipe["products"].items())}
        print(json.dumps({"project_status": "PAUSED", "episodes": out}, ensure_ascii=False, indent=2))
        return 0
    out = {}
    for product, p in sorted(pipe["products"].items()):
        out[product] = {g: gate_state(rules, pipe, reviews, product, g) for g in GATES if g in p["gates"]}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check-pr", help="проверить PR по имени ветки")
    c.add_argument("--root", default=".")
    c.add_argument("--base", default="origin/main")
    c.add_argument("--head", default="HEAD")
    c.add_argument("--branch", required=True)
    c.set_defaults(fn=cmd_check_pr)
    s = sub.add_parser("status", help="состояние ворот: open|in_review|changes_requested|accepted")
    s.add_argument("--root", default=".")
    s.set_defaults(fn=cmd_status)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
