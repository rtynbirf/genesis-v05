#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Work-package claiming for the GENESIS capability registry.

Минимальный механизм захвата работы-пакетов: устраняет параллельное дублирование
(2026-12-28: baseline-tree verification написана дважды; адаптер v0.3.0 — дважды).

Правила:
  * claim живёт внутри work package: {"owner", "claimed_at", "lease_expires_at"};
  * активный lease (lease_expires_at > now) запрещает чужой захват;
  * истёкший lease считается свободным — упавший агент не блокирует пакет навсегда;
  * атомарность даёт сам PR-merge: два агента, захватившие один пакет, получат
    конфликт слияния в CAPABILITY_REGISTRY_v01.json — проигравший перезапускает
    claim, видит активный lease и отступает (compare-and-swap через git);
  * validate — fail-closed: любая структурная ошибка ломает гейт.

Ничего не делает сверх реестра: stdlib-only, без сети, без side effects.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REGISTRY_DEFAULT = "CAPABILITY_REGISTRY_v01.json"
CLAIM_KEYS = {"owner", "claimed_at", "lease_expires_at"}
ISO = "%Y-%m-%dT%H:%M:%SZ"


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _parse_iso(value: str) -> datetime:
    parsed = datetime.strptime(value, ISO).replace(tzinfo=timezone.utc)
    return parsed


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _save(path: Path, document: dict) -> None:
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _packages(document: dict) -> dict:
    packages = document.get("work_packages")
    if not isinstance(packages, list):
        raise ValueError("work_packages must be a non-empty array")
    return {item.get("id"): item for item in packages if isinstance(item, dict)}


def lease_active(claim: dict, now: datetime) -> bool:
    if not isinstance(claim, dict) or not all(k in claim for k in CLAIM_KEYS):
        return False
    try:
        return _parse_iso(claim["lease_expires_at"]) > now
    except (KeyError, ValueError):
        return False


def cmd_claim(args: argparse.Namespace) -> int:
    path = Path(args.registry)
    document = _load(path)
    packages = _packages(document)
    package = packages.get(args.package)
    if package is None:
        print(f"ERROR: unknown work package {args.package}", file=sys.stderr)
        return 2
    claim = package.get("claim")
    if claim is not None and not isinstance(claim, dict):
        print(f"ERROR: {args.package}.claim is malformed", file=sys.stderr)
        return 2
    now = _now()
    if claim and lease_active(claim, now):
        print(
            f"ERROR: {args.package} is claimed by {claim['owner']} "
            f"until {claim['lease_expires_at']}; stand down",
            file=sys.stderr,
        )
        return 1
    expires = now + timedelta(hours=args.ttl_hours)
    package["claim"] = {
        "owner": args.by,
        "claimed_at": now.strftime(ISO),
        "lease_expires_at": expires.strftime(ISO),
    }
    _save(path, document)
    print(f"CLAIMED {args.package} by {args.by} until {package['claim']['lease_expires_at']}")
    print("Open a PR with this registry change; the merge is the compare-and-swap.")
    return 0


def cmd_release(args: argparse.Namespace) -> int:
    path = Path(args.registry)
    document = _load(path)
    packages = _packages(document)
    package = packages.get(args.package)
    if package is None:
        print(f"ERROR: unknown work package {args.package}", file=sys.stderr)
        return 2
    claim = package.get("claim")
    if not isinstance(claim, dict):
        print(f"NOTE: {args.package} has no claim")
        package.pop("claim", None)
        _save(path, document)
        return 0
    if claim.get("owner") != args.by and not args.force:
        print(f"ERROR: {args.package} is claimed by {claim.get('owner')}; only the owner or --force releases it", file=sys.stderr)
        return 1
    package.pop("claim", None)
    _save(path, document)
    print(f"RELEASED {args.package}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    path = Path(args.registry)
    document = _load(path)
    now = _now()
    errors: list[str] = []
    for package_id, package in _packages(document).items():
        claim = package.get("claim")
        if claim is None:
            continue
        if not isinstance(claim, dict) or set(claim) != CLAIM_KEYS:
            errors.append(f"{package_id}.claim must have exactly {sorted(CLAIM_KEYS)}")
            continue
        if not all(isinstance(claim[k], str) and claim[k] for k in CLAIM_KEYS):
            errors.append(f"{package_id}.claim fields must be non-empty strings")
            continue
        try:
            claimed_at = _parse_iso(claim["claimed_at"])
            expires = _parse_iso(claim["lease_expires_at"])
        except ValueError as exc:
            errors.append(f"{package_id}.claim has invalid timestamps: {exc}")
            continue
        if expires <= claimed_at:
            errors.append(f"{package_id}.claim lease must expire after it was taken")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        return 1
    active = sum(1 for p in _packages(document).values() if lease_active(p.get("claim"), now))
    print(f"claims valid; active leases: {active}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("claim", help="take a lease on a work package")
    c.add_argument("--registry", default=REGISTRY_DEFAULT)
    c.add_argument("--package", required=True)
    c.add_argument("--by", required=True, help="agent identity")
    c.add_argument("--ttl-hours", type=int, default=24)
    c.set_defaults(func=cmd_claim)
    r = sub.add_parser("release", help="release a lease (owner or --force)")
    r.add_argument("--registry", default=REGISTRY_DEFAULT)
    r.add_argument("--package", required=True)
    r.add_argument("--by", required=True)
    r.add_argument("--force", action="store_true")
    r.set_defaults(func=cmd_release)
    v = sub.add_parser("validate", help="fail-closed validation of all claims")
    v.add_argument("--registry", default=REGISTRY_DEFAULT)
    v.set_defaults(func=cmd_validate)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
