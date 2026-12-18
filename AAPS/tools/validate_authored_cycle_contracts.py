"""Validate authored AAPS eight-cycle contracts."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
REG = ROOT / "AAPS/registry/authored_cycle_contract_registry.v1.0.0.json"
EXPECTED = {"C12","C13","C14","C16","C17","I74","I75","F28"}
HEADINGS = ["## 1. Purpose and boundary","## 2. Inputs","## 3. Outputs","## 4. Operations","## 5. Invariants","## 6. Validation and acceptance","## 7. Interfaces and dependencies","## 8. Versioning and lifecycle","## 9. Security, rights and safety","## 10. Required evidence record","## 11. Explicit non-goals","## 12. Production activation checklist"]
def validate(data):
    errors=[]
    if data.get("schema_version")!="1.0.0": errors.append("schema_version must be 1.0.0")
    if data.get("canonical") is not True: errors.append("canonical must remain true")
    if data.get("owner_ratification_required") is not False: errors.append("owner ratification must be false after explicit owner delegation")
    cycles=data.get("cycles",[])
    ids=[c.get("id") for c in cycles if isinstance(c,dict)]
    if set(ids)!=EXPECTED or len(ids)!=8: errors.append("must contain each target cycle exactly once")
    by={c.get("id"):c for c in cycles if isinstance(c,dict)}
    for cid in EXPECTED:
        c=by.get(cid)
        if not c: continue
        if c.get("contract_status")!="CANONICAL_AUTHORED_BASELINE": errors.append(f"{cid}: wrong contract status")
        if c.get("production_enabled") is not False: errors.append(f"{cid}: production must remain disabled")
        for field in ("contract_path","historical_status_ref"):
            if not (ROOT / c.get(field,"")).is_file(): errors.append(f"{cid}: missing {field}")
        opids=[x.get("id") for x in c.get("operations",[])]
        if not opids or len(opids)!=len(set(opids)): errors.append(f"{cid}: operations missing or duplicate")
        p=ROOT / c.get("contract_path","")
        if p.is_file():
            body=p.read_text(encoding="utf-8")
            for h in HEADINGS:
                if h not in body: errors.append(f"{cid}: missing {h}")
            if "AUTHORED_BASELINE" not in body or "not a recovered historical original" not in body: errors.append(f"{cid}: provenance label missing")
    graph={cid:c.get("dependencies",[]) for cid,c in by.items()}
    visiting=set(); visited=set()
    def visit(n):
        if n in visiting: return True
        if n in visited: return False
        visiting.add(n)
        for p in graph.get(n,[]):
            if p not in EXPECTED: errors.append(f"{n}: unknown dependency {p}")
            elif visit(p): return True
        visiting.remove(n); visited.add(n); return False
    if any(visit(n) for n in graph if n not in visited): errors.append("dependency graph contains a cycle")
    consumers=data.get("consumers",{})
    for cid in EXPECTED:
        actual={n for n,c in by.items() if cid in c.get("dependencies",[])}
        if set(consumers.get(cid,[]))!=actual: errors.append(f"{cid}: consumers mismatch dependencies")
    if any(e.get("executable") is not False for e in data.get("dependency_edges",[])): errors.append("dependency edges must remain non-executable")
    return errors
def main():
    data=json.loads(REG.read_text(encoding="utf-8"))
    errors=validate(data)
    if errors:
        print("\n".join("FAIL: "+e for e in errors)); return 1
    print("VALID: eight authored cycle contracts; provenance, DAG and production boundary OK"); return 0
if __name__=="__main__": raise SystemExit(main())
