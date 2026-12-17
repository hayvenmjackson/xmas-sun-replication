# Stage 4 results: joint four-task baseline vs SADL

**Status: complete.** 12 cells (INTACT/LEWM × baseline/SADL × seeds 3072–3074),
one joint four-task epoch (22,782 optimizer steps) each, from scratch, official
SADL code/config; 48 task evaluations, 30 episodes per task (3 eval seeds ×10),
n=3 training seeds.

## Headline

| Model | Baseline macro | SADL macro | Difference | Paired exact McNemar |
|---|---:|---:|---:|---:|
| INTACT | 92.50% | 93.33% | +0.83 pp | p = 0.728 (ns) |
| LeWM | 54.17% | 72.22% | **+18.06 pp** | **p = 1.21 × 10⁻⁹** |

**The four-task initial-training result replicates for LeWM, not for INTACT in
this run.** LeWM starts low (54.17%) and SADL lifts it strongly (72.22%), inside
the paper's SADL epoch-1 range (62.8–75.3%) and above the baseline range
(23.8–47.7%). INTACT's baseline was already **92.50%** (published epoch-1
baseline: 28.2–54.4%), leaving no room; SADL 93.33% is a null +0.83 pp. The
published INTACT SADL value is 95.4–95.6%.

## Per-task control success (mean over training seeds 3072/3073/3074)

| Model | Planner | Arm | PushT | Cube | Reacher | TwoRoom | Macro |
|---|---|---|---:|---:|---:|---:|---:|
| INTACT | Direct | baseline | 85.56 | 100.00 | 85.56 | 98.89 | 92.50 |
| INTACT | Direct | SADL | 88.89 | 100.00 | 84.44 | 100.00 | 93.33 |
| LeWM | CEM | baseline | 52.22 | 41.11 | 43.33 | 80.00 | 54.17 |
| LeWM | CEM | SADL | 75.56 | 63.33 | 53.33 | 96.67 | 72.22 |

Paired exact McNemar across all 360 evaluation episodes per arm (3 training
seeds ×4 tasks ×30):

- INTACT: baseline 333 / 360, SADL 336 / 360; baseline-only 15, SADL-only 18;
  p = 0.728.
- LeWM: baseline 195 / 360, SADL 260 / 360; baseline-only 26, SADL-only 91;
  p = 1.21 × 10⁻⁹.

Per-task paired tests and per-seed macros are in `stage4_summary.json`.

## What was run

- Official `src/train_mixed.py`, cells `INTACT_4T_S*` / `LEWM_4T_S*`; baseline
  differs only in `sadl_weight=0.0`; SADL 0.01; SIGReg 0.015; 1 epoch; 22,782
  steps; batch 256; 8 frames; ViT-tiny; AdamW 5e-4, wd 1e-3, cosine.
- One A40 per cell, `world_size=1`, `micro_batch=256`, `global_batch=256`;
  portable `sadl_fast` fallback (sm80, no FlashAttention-4). All 12 cells
  finished with `COMPLETE.json`; 8,990,716 parameters, one shared model.
- Four-task data: official HDF5s, 243 GiB; SHA-256 matches the Hugging Face LFS
  metadata (`datasets_sha256.txt`).
- Evaluation: 30 episodes/task (eval seeds 0/1/42 ×10), INTACT Direct, LeWM CEM.
  Cube/Reacher needed `MUJOCO_GL=osmesa`: the image lacked `libegl1` and EGL
  hung on cube/reacher; OSMesa is the only evaluation change. All 48 evals were
  run with OSMesa for consistency.
- Protocol: [PROTOCOL.md](PROTOCOL.md). 12 cells, seeds 3072–3074, no old
  checkpoint, no warm start.

## Interpretation

- **LeWM supports the headline claim** in the joint four-task, from-scratch,
  epoch-1 setting: the baseline is weak and SADL produces a large, highly
  significant macro gain (+18.06 pp), with every task improving (PushT +23.3,
  Cube +22.2, Reacher +10.0, TwoRoom +16.7 pp). This is the first test in this
  project that directly targets Sun et al.'s initial-training regime.
- **INTACT does not replicate** here: its baseline is already 92.50%, not
  28–54%. SADL is +0.83 pp and non-significant. This is a ceiling/baseline-
  strength result under our layout, not evidence that SADL harms INTACT.
- **Layout caveat:** published cells used 4 GPUs; ours used one A40 with the
  same global batch (world_size=1, micro_batch=256) and the official portable
  path. That could make the from-scratch INTACT baseline stronger than the
  published 4-GPU baseline. The LeWM result is robust despite this layout.
- **Evaluation budget:** 30 episodes/task rather than the published 300/task;
  effect sizes for LeWM are far larger than the sampling noise (p ≈ 1.2e-9),
  but the absolute values carry the 30-episode sampling error.
- **Final published four-task references:** INTACT Direct 94.8 macro, LeWM CEM
  66.3 macro. Our SADL arms are 93.33 and 72.22, respectively — close to the
  published final numbers after only one epoch.

## Artifacts

- `stage4_summary.json` — per-task/per-seed results, paired tests, diagnostics.
- `artifacts/evals/` — 48 eval JSONs plus per-episode sidecars.
- `artifacts/logs/` — eval/training logs.
- `weights_sha256.txt` — SHA-256 of all 12 final weight files.
- Training runs (`contract.json`, `metrics.jsonl`, exports, `last.ckpt`,
  `shared_weights_epoch_1.pt`) and the 243 GiB data are on network volume
  `m7r6xwanzb` (CA-MTL-1). The 12 weight sets are **35 MB each**; they are not
  yet copied to Hugging Face/GitHub — volume retention is the current
  preservation mechanism.
- Training/eval pods are all stopped/terminated; the volume remains.

## Not done

- TI-JEPA four-task: not run. No official TI-JEPA 4T cell exists; it needs a
  new data/action adaptation for Cube/TwoRoom and is exploratory, not a Sun et
  al. cell.
- The toy sweep remains a separate project (`../TOY_SEPARATE_PROJECT.md`).
- No arXiv/website/X post.
