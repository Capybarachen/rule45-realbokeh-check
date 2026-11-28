"""Real-photo check of rule45 (Brian). Step 1: pick and prepare RealBokeh VALIDATION scenes (split never used in this repo).
Frozen selection rule (fixed before looking at any image): validation scene ids sorted numerically, the first N (default 40).
Each f/22 input and its f/2.0 capture: centre square crop, Lanczos resize to 768 px (round 45 input scale).
usage: python prep_rb.py <data root> [N]  -> input/rb_<id>.png, targets/rb_<id>_f2.0.png, gen45.json (id list), meta/
"""
import json, os, sys
from huggingface_hub import hf_hub_download, list_repo_files
from PIL import Image, ImageOps

REPO, SPLIT, S = "timseizinger/RealBokeh_3MP", "validation", 768
ROOT, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 40
for d in ("input", "targets", "meta"):
    os.makedirs(f"{ROOT}/{d}", exist_ok=True)
files = set(list_repo_files(REPO, repo_type="dataset"))
ids = sorted({f.split("/")[2] for f in files if f.startswith(f"{SPLIT}/gt/")}, key=int)[:N]
get = lambda p: hf_hub_download(REPO, p, repo_type="dataset")

def square(p):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    w, h = im.size
    s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((S, S), Image.LANCZOS), (w, h)

rows = []
for i in ids:
    meta = json.load(open(get(f"{SPLIT}/metadata/{i}.json")))
    x, size_in = square(get(f"{SPLIT}/{meta['source_image']}"))
    t, size_t = square(get(f"{SPLIT}/gt/{i}/{i}_f2.0.JPG"))
    assert size_in == size_t, (i, size_in, size_t)
    x.save(f"{ROOT}/input/rb_{i}.png")
    t.save(f"{ROOT}/targets/rb_{i}_f2.0.png")
    json.dump(meta, open(f"{ROOT}/meta/rb_{i}.json", "w"), indent=1)
    rows.append(dict(id=f"rb_{i}", split=SPLIT, source=meta["source_image"], orig_size=list(size_in),
                     focus_plane_distance=meta.get("focus_plane_distance")))
    print(f"rb_{i}", size_in, flush=True)
json.dump(dict(dataset=REPO, split=SPLIT, rule=f"first {N} validation ids (numeric order)", size=S, rows=rows),
          open(f"{ROOT}/gen45.json", "w"), indent=1)
print("prepared", len(rows), "scenes:", ids[0], "...", ids[-1])
