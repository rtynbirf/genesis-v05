# Engine integration provenance

The engine package is integrated from the existing WP02 engine implementation without editing the WP02-owned branch.

Source branch: `agent/wp02-full-production`
Source integration point: GENESIS ENGINE v2.0.0 work recorded in issue #178 (2026-12-20).
Target branch: `agent/int-full-production`
Engine-generated runtime state is intentionally excluded: `GENESIS/engine/out/**`. The account-wide `dm/ledger.jsonl` and `dm/state.json` are maintained by the existing Pentad push workflow; its append-only observation was automatically recorded during this branch's pushes and is preserved as account provenance, not authored by the GENESIS engine.

| Path | Source blob SHA-1 |
|---|---|
| GENESIS/engine/README.md | 64998b0a260a691c6ebb7b4dbfdd716c83bdde82 |
| GENESIS/engine/genesis_engine/__init__.py | d214354c5ba453b781eba1b70aa8a0aa2eafb123 |
| GENESIS/engine/genesis_engine/core.py | 28e7dd3c80b0e20c538192eb9441dd246d190276 |
| GENESIS/engine/genesis_engine/gates.py | d8289d53ce584c1577b3bd86db3874627d9da7e6 |
| GENESIS/engine/genesis_engine/events.py | 973b9e5ab560cd33012d6c966ae23eceece5b17d |
| GENESIS/engine/genesis_engine/orchestrator.py | c1b1001b9ce983c5b4449ba75b03cf229d421a43 |
| GENESIS/engine/genesis_engine/planner.py | 63c240e40c3be9ec477007819a1121ebb6afb5e7 |
| GENESIS/engine/genesis_engine/cli.py | fbc3656e71aafd5215441f55cad63b0d61f745c4 |
| GENESIS/engine/genesis_engine/andon.py | 19161f83e55abd0d7fc491e85b8b1a2e4b0a302c |
| GENESIS/engine/genesis_engine/kaizen.py | 24dbd3d4426ef589613ea57143b12d9645279ed7 |
| GENESIS/engine/genesis_engine/metrics.py | e173c0d31c65ee38b45f958339e2ed7b85591a3f |
| GENESIS/engine/genesis_engine/pokayoke.py | 21c9e9f92f23dedcbf12b735e62dd90b810dd066 |
| GENESIS/engine/tests/test_engine.py | b55e841358a5cab6b0b6ea50e5bc551ac286671f |
| GENESIS/engine/tests/test_engine_v2.py | 6a59c145ec2ef56cb09c68295aee5557bfd98260 |
| GENESIS/engine/data/algorithms_1585.json | e00b10d94700fe1f7dcd18e23d37b30b8bc4ae9f |

This manifest records source blob identities, not independent correctness or test acceptance.