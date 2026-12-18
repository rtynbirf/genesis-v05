import json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def test_engine_contract_passes():
    result=subprocess.run([sys.executable,str(ROOT/"validate_studio_animation_engine.py")],capture_output=True,text=True)
    assert result.returncode==0, result.stdout+result.stderr
    assert "9 phases" in result.stdout
def test_contract_has_no_fake_auto_approval():
    data=json.loads((ROOT/"STUDIO_ANIMATION_ENGINE.json").read_text(encoding="utf-8"))
    assert data["evidence_policy"]["agent_claim_is_not_evidence"] is True
    assert "human_final_signoff" in data["evidence_policy"]["human_signoff_required_for"]
    assert data["runtime_policy"]["never_infer_from_script_or_cue_sheet"] is True
