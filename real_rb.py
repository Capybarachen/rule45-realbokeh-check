"""Secondary measure (CPU, frozen before the primary scores were looked at): blur ADDED by the real f/2.0 lens.
For each scored scene: r_real = round 40 estimator (blur40.TileStack, the scene's EVALUATION tiles) fitted from the f/22
input to the real f/2.0 capture (same crop/scale). Reported: distribution of r_real; and, per arm, at the target
(4/8/12) nearest to r_real, whether the BokehDiff output's delivered blur is within TOL(r_real) of r_real.
Caveat: the real lens focuses at its own plane; BokehDiff focuses at the mask's median depth.
usage (repo root): python bokeh/realbokeh_ctl/real_rb.py <data> <run out> <results dir> <review45.json>
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import blur40 as BL  # noqa: E402
import common40 as C  # noqa: E402

DATA, OUT, RES, REVIEW = sys.argv[1:5]
os.makedirs(RES, exist_ok=True)
P = json.load(open(f"{DATA}/plan45.json"))["plan"]
excl = set(json.load(open(REVIEW))["exclude"])
run = json.load(open(f"{OUT}/bd45.json"))["rows"]
ids = [i for i in sorted(P, key=lambda s: int(s.split("_")[1])) if i not in excl and len(P[i]["eval_tiles"]) >= 2]
rows = []
for i in ids:
    x = C.img(f"{DATA}/input/{i}.png")
    st = BL.TileStack(x, P[i]["eval_tiles"])
    m = st.measure(C.img(f"{DATA}/targets/{i}_f2.0.png"))
    r = m["r"]
    row = dict(id=i, r_real=r, n_good=m["n_good"], n_tiles=m["n_tiles"])
    if np.isfinite(r):
        t = min([4.0, 8.0, 12.0], key=lambda v: abs(v - r))
        row["nearest_target"] = t
        for a in ("fixed", "linear", "monotone"):
            f = [q for q in run if q["id"] == i and q["arm"] == a and q["target"] == t][0]["file"]
            b = st.measure(C.img(f"{OUT}/{f}"))["r"]
            row[a] = dict(blur=b, match=bool(np.isfinite(b) and abs(b - r) <= C.TOL(r)))
    rows.append(row)
    print(i, f"r_real {r:.2f}", f"({m['n_good']}/{m['n_tiles']} tiles)", flush=True)
rr = np.array([q["r_real"] for q in rows], float)
ok = rr[np.isfinite(rr)]
summ = dict(n=len(rows), measurable=int(len(ok)),
            median=float(np.median(ok)) if len(ok) else None,
            q25=float(np.percentile(ok, 25)) if len(ok) else None, q75=float(np.percentile(ok, 75)) if len(ok) else None,
            frac_below_4=float(np.mean(ok < 4)) if len(ok) else None,
            frac_4_12=float(np.mean((ok >= 4) & (ok <= 12))) if len(ok) else None,
            frac_above_12=float(np.mean(ok > 12)) if len(ok) else None,
            match={a: [sum(q[a]["match"] for q in rows if a in q), sum(1 for q in rows if a in q)]
                   for a in ("fixed", "linear", "monotone")})
json.dump(dict(summary=summ, rows=rows), open(f"{RES}/real_rb.json", "w"), indent=1, default=float)
print("summary:", json.dumps(summ))
