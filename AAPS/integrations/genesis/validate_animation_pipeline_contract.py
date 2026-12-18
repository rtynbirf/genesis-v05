#!/usr/bin/env python3
"""Fail-closed validation of AAPS's studio-grade animation pipeline contract."""
from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CONTRACT=ROOT/"AAPS/architecture/animation_production_pipeline_v1.0.json"
EXPECTED=31
def validate():
 errors=[]
 if not CONTRACT.is_file(): return ["pipeline contract missing"]
 d=json.loads(CONTRACT.read_text(encoding="utf-8"))
 if d.get("schema")!="aaps.animation-production-pipeline": errors.append("wrong schema")
 phases=d.get("phases",[])
 stages=[s for p in phases for s in p.get("stages",[])]
 ids=[s[0] for s in stages]
 if len(stages)!=EXPECTED or ids!=[f"{i:02d}" for i in range(1,EXPECTED+1)]:
  errors.append("stage sequence must be exactly 01..31")
 if [p.get("id") for p in phases]!=["PRE","PROD","POST"]: errors.append("phase order invalid")
 policy=d.get("policy",{})
 for key in ("editorial_animatic_is_intermediate","final_acceptance_requires_rendered_animated_shots","source_owner_verdicts_preserved","technical_pass_is_not_artistic_signoff"):
  if policy.get(key) is not True: errors.append(f"required policy missing: {key}")
 acc=d.get("episode_acceptance",{})
 if "animatic" not in acc.get("intermediate",[]): errors.append("animatic must remain intermediate")
 if "animated_shots" not in acc.get("final_required",[]): errors.append("animated shots must be final-required")
 definition=acc.get("animated_shot_definition","").lower()
 if not all(x in definition for x in ("static cards","model-sheet boards")): errors.append("animated-shot definition must exclude cards and model sheets")
 required=set(d.get("handoff_contract",{}).get("required_fields",[]))
 for key in ("shot_id","input_artifacts","output_artifacts","dependency_ids","acceptance_checks","evidence_refs","approval_artifact_sha256"):
  if key not in required: errors.append(f"handoff missing {key}")
 gates={x.get("id"):x for x in d.get("gates",[])}
 for gate in ("G_STORY","G_ASSET","G_SHOT","G_PICTURE","G_RELEASE"):
  if gate not in gates: errors.append(f"missing production gate {gate}")
 if not any("shot_review_approval" in x.get("requires",[]) for x in gates.values()): errors.append("shot review gate missing")
 return errors
if __name__=="__main__":
 e=validate()
 if e:
  print("\n".join("FAIL: "+x for x in e)); raise SystemExit(1)
 print("PASS: 31 stages, three phases, five approval gates, shot handoffs and honest final acceptance validated")
