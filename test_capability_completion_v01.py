from __future__ import annotations

import copy
import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path

from capability_completion_v01 import git_blob_sha, validate_registry


class CapabilityCompletionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        for folder in ("src","tests","integration","artifacts"):
            (self.root/folder).mkdir()
        (self.root/"src"/"module.py").write_text("VALUE = 1\n",encoding="utf-8")
        (self.root/"tests"/"test_module.py").write_text("assert True\n",encoding="utf-8")
        (self.root/"integration"/"bridge.py").write_text("from src import module\n",encoding="utf-8")
        (self.root/"artifacts"/"master.bin").write_bytes(b"GENESIS-ARTIFACT\x00")
        self.commit="a"*40
        self.document=self.valid_document()

    def tearDown(self):
        self.temp.cleanup()

    def ref(self,path):
        return {"path":path,"git_blob_sha":git_blob_sha((self.root/path).read_bytes())}

    def live_run(self,repository,run_id):
        workflow="ci" if run_id==123 else "witness"
        return {
            "id":run_id,"path":f".github/workflows/{workflow}.yml",
            "repository":{"full_name":repository},"head_sha":self.commit,
            "head_branch":"main","status":"completed","conclusion":"success","event":"push",
        }

    def valid_document(self):
        artifact_sha=hashlib.sha256((self.root/"artifacts"/"master.bin").read_bytes()).hexdigest()
        roles=[{"id":role,"responsibility":role.lower()} for role in (
            "ARCHITECT","ENGINEER","INTEGRATOR","TESTER","RESEARCHER","EVOLUTION",
            "INDEPENDENT_WITNESS","AAPS_ORCHESTRATOR"
        )]
        return {
            "schema":"genesis.capability-registry","version":"0.2.0",
            "program":{
                "id":"GENESIS-PRODUCT-COMPLETION","name":"GENESIS Product Completion Program",
                "status":"ACTIVE","unit":"capability","objective":"complete capabilities",
                "next_step":"execute WP-001","authority":"read_only_inventory_and_work_package_selection",
                "execution_authorized":False,"production_mutation_authorized":False,
                "human_signoff_inferred":False,"production_pause":{"status":"ACTIVE"},
            },
            "baseline":{
                "repository":"rtynbirf/genesis-v05","ref":"main","commit":self.commit,
                "tree_sha":"b"*40,"workflow":"ci","workflow_run_id":123,"workflow_conclusion":"success",
            },
            "roles":roles,
            "semantics":{"dimensions":["implementation","integration","reliability","security","observability","acceptance"]},
            "inventory_scope":{"not_exhaustive":True,"coverage":"fixture"},
            "capabilities":[{
                "id":"sample","name":"Sample capability","depends_on":[],
                "owner":"ENGINEER","independent_verifier":"TESTER","priority":1,
                "blocker":"none","next_step":"maintain and extend",
                "implementation":{"status":"PRESENT","evidence":[self.ref("src/module.py")]},
                "tests":{"status":"PRESENT","evidence":[self.ref("tests/test_module.py")]},
                "integration":{"status":"INTEGRATED","evidence":[self.ref("integration/bridge.py")]},
                "reliability":{"status":"PASS","evidence":[self.ref("tests/test_module.py")]},
                "security":{"status":"PASS","evidence":[self.ref("src/module.py")]},
                "observability":{"status":"PASS","evidence":[self.ref("integration/bridge.py")]},
                "acceptance":{
                    "status":"PASS","evidence":[self.ref("artifacts/master.bin")],
                    "witness":{
                        "producer_id":"worker-1","verifier_id":"witness-1","independent":True,
                        "workflow":"witness","run_id":124,"run_head_sha":self.commit,
                        "run_ref":"https://ci.example.invalid/runs/124",
                        "artifact_path":"artifacts/master.bin","artifact_sha256":artifact_sha,
                    },
                },
                "verification":{"status":"PASS","workflow":"ci","run_id":123,"run_head_sha":self.commit,"conclusion":"success"},
                "note":"fixture",
            }],
            "work_packages":[{
                "id":"WP-001","title":"Sample package","capability_ids":["sample"],"depends_on":[],
                "owner":"ENGINEER","independent_verifier":"TESTER","priority":1,"status":"READY",
                "parallel_group":"P0","blocker":"none","next_step":"execute",
                "allowed_paths":["src/**","tests/**"],
                "acceptance":{"required_evidence":["exact-head CI"],"human_gate":False,"production_side_effects":False},
                "rollback":"revert the bounded change","candidate":None,
            }],
        }

    def validate(self,document=None,lookup=True,require_live=True):
        return validate_registry(
            self.document if document is None else document,self.root,
            workflow_run_lookup=self.live_run if lookup else None,require_live_run=require_live,
        )

    def make_git_baseline(self):
        """Materialize the fixture as a real Git repo and pin it as the baseline."""
        def git(*args):
            subprocess.run(["git",*args],cwd=self.root,check=True,capture_output=True)
        git("init","-q")
        git("add","-A")
        git("-c","user.name=genesis","-c","user.email=genesis@example.invalid",
            "commit","-q","-m","baseline")
        self.commit=subprocess.run(
            ["git","rev-parse","HEAD"],cwd=self.root,check=True,
            capture_output=True,text=True).stdout.strip()
        tree=subprocess.run(
            ["git","rev-parse","HEAD^{tree}"],cwd=self.root,check=True,
            capture_output=True,text=True).stdout.strip()
        self.document=self.valid_document()
        self.document["baseline"]["commit"]=self.commit
        self.document["baseline"]["tree_sha"]=tree

    def test_baseline_evidence_survives_pr_worktree_edits(self):
        self.make_git_baseline()
        (self.root/"src"/"module.py").write_text("VALUE = 2\n",encoding="utf-8")
        errors,report=self.validate()
        self.assertEqual(errors,[])
        self.assertEqual(report["baseline_commit"],self.commit)

    def test_baseline_evidence_rejects_mismatched_blob(self):
        self.make_git_baseline()
        self.document["capabilities"][0]["implementation"]["evidence"][0]["git_blob_sha"]="0"*40
        errors,_=self.validate()
        self.assertTrue(any(
            "stale evidence / baseline evidence mismatch for src/module.py" in e
            for e in errors))

    def test_baseline_evidence_rejects_missing_baseline_path(self):
        self.make_git_baseline()
        (self.root/"src"/"later.py").write_text("VALUE = 3\n",encoding="utf-8")
        self.document["capabilities"][0]["implementation"]["evidence"].append(
            {"path":"src/later.py",
             "git_blob_sha":git_blob_sha((self.root/"src"/"later.py").read_bytes())})
        errors,_=self.validate()
        self.assertTrue(any("cannot resolve evidence at baseline" in e for e in errors))

    def test_baseline_commit_tree_binding_is_enforced(self):
        self.make_git_baseline()
        self.document["baseline"]["tree_sha"]="c"*40
        errors,_=self.validate()
        self.assertTrue(any("baseline.tree_sha mismatch" in e for e in errors))

    def test_valid_capability_is_complete_and_package_is_selected(self):
        errors,report=self.validate()
        self.assertEqual(errors,[])
        self.assertEqual(report["complete_count"],1)
        self.assertTrue(report["capabilities"][0]["complete"])
        self.assertEqual([x["id"] for x in report["next_work_packages"]],["WP-001"])
        self.assertFalse(report["execution_authorized"])

    def test_changed_source_is_rejected_as_stale_evidence(self):
        (self.root/"src"/"module.py").write_text("VALUE = 2\n",encoding="utf-8")
        errors,_=self.validate()
        self.assertTrue(any("stale evidence" in error for error in errors))

    def test_unknown_capability_dependency_is_rejected(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["depends_on"]=["missing"]
        errors,_=self.validate(doc)
        self.assertTrue(any("unknown dependency" in error for error in errors))

    def test_capability_dependency_cycle_is_rejected(self):
        doc=copy.deepcopy(self.document); second=copy.deepcopy(doc["capabilities"][0])
        second["id"]="second"; second["depends_on"]=["sample"]
        doc["capabilities"][0]["depends_on"]=["second"]; doc["capabilities"].append(second)
        errors,_=self.validate(doc)
        self.assertTrue(any("capability: dependency cycle" in error for error in errors))

    def test_pass_requires_exact_baseline_sha(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["verification"]["run_head_sha"]="c"*40
        errors,_=self.validate(doc)
        self.assertTrue(any("bound to baseline.commit" in error for error in errors))

    def test_partial_dimension_is_not_complete(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["security"]["status"]="PARTIAL"
        errors,report=self.validate(doc)
        self.assertEqual(errors,[]); self.assertEqual(report["complete_count"],0)
        self.assertIn("security:PARTIAL",report["capabilities"][0]["blockers"])

    def test_absent_implementation_cannot_claim_source_files(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["implementation"]["status"]="ABSENT"
        errors,_=self.validate(doc)
        self.assertTrue(any("ABSENT implementation cannot carry evidence" in error for error in errors))

    def test_parent_traversal_is_rejected(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["implementation"]["evidence"][0]["path"]="../outside.py"
        errors,_=self.validate(doc)
        self.assertTrue(any("unsafe or invalid repository path" in error for error in errors))

    def test_windows_path_traversal_is_rejected(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["implementation"]["evidence"][0]["path"]=r"..\outside.py"
        errors,_=self.validate(doc)
        self.assertTrue(any("unsafe or invalid repository path" in error for error in errors))

    def test_owner_blocker_and_next_step_are_required(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["owner"]=""
        errors,_=self.validate(doc)
        self.assertTrue(any("owner must name a declared role" in error for error in errors))

    def test_owner_and_verifier_must_be_distinct(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["independent_verifier"]="ENGINEER"
        errors,_=self.validate(doc)
        self.assertTrue(any("different roles" in error for error in errors))

    def test_acceptance_requires_distinct_producer_and_verifier(self):
        doc=copy.deepcopy(self.document)
        witness=doc["capabilities"][0]["acceptance"]["witness"]; witness["verifier_id"]=witness["producer_id"]
        errors,_=self.validate(doc)
        self.assertTrue(any("distinct producer_id and verifier_id" in error for error in errors))

    def test_acceptance_requires_exact_artifact_sha(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["acceptance"]["witness"]["artifact_sha256"]="0"*64
        errors,_=self.validate(doc)
        self.assertTrue(any("artifact SHA-256 mismatch" in error for error in errors))

    def test_acceptance_requires_separate_live_witness_run(self):
        doc=copy.deepcopy(self.document); doc["capabilities"][0]["acceptance"]["witness"]["run_id"]=123
        errors,_=self.validate(doc)
        self.assertTrue(any("separate positive run_id" in error for error in errors))

    def test_live_run_wrong_repository_is_rejected(self):
        def wrong_repo(repository,run_id):
            run=self.live_run(repository,run_id); run["repository"]["full_name"]="someone/else"; return run
        errors,_=validate_registry(self.document,self.root,workflow_run_lookup=wrong_repo,require_live_run=True)
        self.assertTrue(any("repository" in error for error in errors))

    def test_live_run_failure_is_rejected(self):
        def failed_run(repository,run_id):
            run=self.live_run(repository,run_id); run["conclusion"]="failure"; return run
        errors,_=validate_registry(self.document,self.root,workflow_run_lookup=failed_run,require_live_run=True)
        self.assertTrue(any("conclusion" in error for error in errors))

    def test_live_run_unavailable_fails_closed_when_required(self):
        errors,report=self.validate(lookup=False,require_live=True)
        self.assertTrue(any("required but unavailable" in error for error in errors))
        self.assertEqual(report["complete_count"],0)

    def test_offline_validation_never_claims_complete(self):
        errors,report=self.validate(lookup=False,require_live=False)
        self.assertEqual(errors,[]); self.assertEqual(report["complete_count"],0)
        self.assertFalse(report["baseline_run_observed"])

    def test_work_package_dependency_cycle_is_rejected(self):
        doc=copy.deepcopy(self.document); second=copy.deepcopy(doc["work_packages"][0])
        second["id"]="WP-002"; second["depends_on"]=["WP-001"]
        doc["work_packages"][0]["depends_on"]=["WP-002"]; doc["work_packages"].append(second)
        errors,_=self.validate(doc)
        self.assertTrue(any("work package: dependency cycle" in error for error in errors))

    def test_ready_work_package_cannot_have_unaccepted_dependencies(self):
        doc=copy.deepcopy(self.document); second=copy.deepcopy(doc["work_packages"][0])
        second["id"]="WP-002"; second["status"]="IN_PROGRESS"; second["depends_on"]=[]
        doc["work_packages"].append(second); doc["work_packages"][0]["depends_on"]=["WP-002"]
        errors,_=self.validate(doc)
        self.assertTrue(any("READY package has dependencies not ACCEPTED" in error for error in errors))

    def test_unknown_work_package_capability_is_rejected(self):
        doc=copy.deepcopy(self.document); doc["work_packages"][0]["capability_ids"]=["missing"]
        errors,_=self.validate(doc)
        self.assertTrue(any("unknown capability missing" in error for error in errors))

    def test_work_package_scope_rejects_parent_paths(self):
        doc=copy.deepcopy(self.document); doc["work_packages"][0]["allowed_paths"]=["../outside/**"]
        errors,_=self.validate(doc)
        self.assertTrue(any("safe non-empty repository path patterns" in error for error in errors))

    def test_production_side_effects_require_human_gate_and_pause(self):
        doc=copy.deepcopy(self.document)
        doc["work_packages"][0]["acceptance"]["production_side_effects"]=True
        errors,_=self.validate(doc)
        self.assertTrue(any("production side effects require a human gate and PAUSED status" in error for error in errors))

    def test_program_cannot_authorize_execution(self):
        doc=copy.deepcopy(self.document); doc["program"]["execution_authorized"]=True
        errors,_=self.validate(doc)
        self.assertTrue(any("program.execution_authorized must remain false" in error for error in errors))

    def test_semantics_dimensions_must_match_completion_policy(self):
        doc=copy.deepcopy(self.document); doc["semantics"]["dimensions"]=["implementation","tests"]
        errors,_=self.validate(doc)
        self.assertTrue(any("semantics.dimensions must exactly match" in error for error in errors))


if __name__=="__main__":
    unittest.main()
