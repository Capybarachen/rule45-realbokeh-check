"""Step 2 (after plan45.py, before rendering): keep the first 25 ELIGIBLE scenes in numeric id order (frozen rule).
usage: python cap_rb.py <data root> [25]   (rewrites plan45.json, original kept as plan45_all.json)"""
import json, shutil, sys
ROOT, M = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 25
p = json.load(open(f"{ROOT}/plan45.json"))
shutil.copy(f"{ROOT}/plan45.json", f"{ROOT}/plan45_all.json")
keep = sorted(p["plan"], key=lambda s: int(s.split("_")[1]))[:M]
p["plan"] = {k: p["plan"][k] for k in keep}
p["coverage"]["cap"] = dict(rule=f"first {M} eligible by numeric id", kept=keep)
json.dump(p, open(f"{ROOT}/plan45.json", "w"), indent=1)
print("kept", len(keep), keep)
