# Real-photo check of the monotone controller (rule45) — Brian, Nov 27

**Result.** On 17 real RealBokeh photos never used before, rule45 hits the target blur 71% of the time
(95% CI 49–90%), vs 73% on round 45's generated scenes. Fixed K 29%, linear rule 43%. score45's own decision: **CONFIRMED**.

| Arm | Real photos (17) | 95% CI | Round 45 generated (21) | median abs error |
|---|---|---|---|---|
| fixed | 29% | 12–53% | 33% | 3.8 px |
| linear | 43% | 31–55% | 41% | 1.8 px |
| monotone (rule45) | 71% | 49–90% | 73% | 0.7 px |

monotone − linear: +27.5 pts [+13.7, +41.2]; per target +53 (4 px), −6 (8 px), +35 (12 px).

## What changed vs round 45

Only the inputs and the machine. BokehDiff (38ff937), rule42/rule45, regions40.py, plan45.py, bd45.py and score45.py
were run unchanged (sha256 in FROZEN.txt match main @ 9af14c9).

- **Inputs:** RealBokeh_3MP **validation** split (`timseizinger/RealBokeh_3MP`, CC BY-NC-SA 4.0); this repo only used
  the test split (round 40, train47). Frozen rule: first 40 validation ids in numeric order; f/22 input and f/2.0
  capture, centre square crop, Lanczos 768 px (prep_rb.py). gen45.json here is just the id list for score45.
- **Eligibility:** plan45 unchanged → 23 of 40 eligible; cap_rb.py keeps the first 25 eligible (all 23).
- **Input-only review** (review45.json, before rendering, looking at input / mask / depth / real f/2.0): 6 excluded,
  17 scored. Done by Brian with Claude (AI); please double-check.
- **Environment:** GTX 1080 Ti, DSMLP torch 2.2.1+cu121, diffusers 0.32.1, transformers 4.44.2, peft 0.13.2,
  kornia 0.7.3, cupy-cuda12x 13.6, numpy 1.26.4. PISA fp32 wrapper active (3726 calls float16→float32).
  Not yet confirmed to match the round 45 environment.
- **Secondary (real_rb.py, frozen before scoring):** blur added by the real f/2.0 lens on the evaluation tiles.

## Limitations

- 17 scenes; wide CI.
- Real-lens comparison mostly unmeasurable: only 6/17 f/2.0 captures fit the blur40 estimator; all arms 4/6.
- Hitting the target ≠ looking like the real lens (rb_19: rule45 hits 4 px, real lens adds 0.1 px there).
- Misses: rb_37 (rule45 under-blurs at all targets; fixed looks closer to the real lens), rb_24 (all arms miss,
  hf_ratio 0.11–0.15 at 12 px; looks strongly blurred, may be under-measured), rb_36 (over), rb_25 (unmeasurable).
- rb_20 hf_ratio 2.6–6.9 (subject 1% of the image); score45 uses medians.

## Reproduce (DSMLP pod, BokehDiff venv, PYTHONNOUSERSITE=1)

```bash
D=$HOME/DSC180-Capstone/outputs/rbctl/data
python bokeh/realbokeh_ctl/prep_rb.py $D 40
(cd ~/bokehdiff-smoke/repo && python prepare_data.py --root $D)
python bokeh/common/regions40.py $D
R40_DATA=$D python bokeh/controller/plan45.py $D
python bokeh/realbokeh_ctl/cap_rb.py $D 25
# render: R45_DATA=$D R45_OUT=<out> python bd45.py ... (as in dsmlp45.sh, from the BokehDiff repo)
python bokeh/controller/score45.py $D <out> bokeh/realbokeh_ctl/results bokeh/realbokeh_ctl/review45.json
python bokeh/realbokeh_ctl/real_rb.py $D <out> bokeh/realbokeh_ctl/results bokeh/realbokeh_ctl/review45.json
```
