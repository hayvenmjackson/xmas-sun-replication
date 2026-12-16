# Stage 3 results: from-scratch single-task INTACT/LeWM, toy tuning, TI-JEPA exploratory

**Bottom line.** In the single-task PushT setting that matches the historical
INTACT E1 and LeWM checkpoints, a matched from-scratch baseline/SADL run at one
epoch, n=7 seeds, showed **no SADL improvement**:

- INTACT: baseline **192/210 = 91.43%**, SADL **194/210 = 92.38%**
  (+0.95 pp; 4 baseline-only vs 6 SADL-only episodes, exact McNemar p = 0.754).
- LeWM: baseline **181/210 = 86.19%**, SADL **177/210 = 84.29%**
  (−1.90 pp; 23 baseline-only vs 19 SADL-only, exact McNemar p = 0.644).

This does **not** adjudicate the headline epoch-1 claim in the SADL README.
That headline is explicitly **joint four-task training**: the published
`28.2–54.4 → 95.4–95.6%` (INTACT) and `23.8–47.7 → 62.8–75.3%` (LeWM) numbers
come from four-task cells, not the single-task PushT cells used here. The
four-task datasets total about **260 GB** (PushT 46.3 GB, Cube 101.9 GB, Reacher
98.9 GB, TwoRoom 12.8 GB) and one epoch is **22,782 optimizer steps**, so the
joint four-task replication did not fit the overnight one-GPU/100 GB-pod
budget. It remains the key untested Stage 3 question.

## 3a: matched single-task from-scratch cells

Protocol: [PROTOCOL.md](PROTOCOL.md). Official SADL code at
`dc19e23622091251d84ce31cf69b6f8c9e5c493c`, official `src/train_mixed.py` path,
single-task `INTACT_PUSHT_S*` and `LEWM_PUSHT_S*` cells, official SIGReg
0.015 and SADL bridge 0.01 (baseline bridge 0.0), one epoch = 5,654 optimizer
steps, global batch 256, seed 3072-3078, one A40 per seed.

One-GPU adaptation: the official 4-GPU cells were unavailable; the same code
ran with `world_size=1`, `micro_batch=256`, `global_batch=256`, preserving the
global BatchNorm/SIGReg/CCM batch and all official loss weights. A40 has no
FlashAttention-4 fast path, so `sadl_fast` automatically used the official
portable path. This is a layout deviation from 4 × 64 per GPU.

Evaluation: official `evaluate.py`, PushT, seeds 0/1/42, 10 episodes each
(30 episodes per checkpoint), INTACT Direct, LeWM CEM.

| Model | Baseline | SADL | SADL − baseline |
|---|---:|---:|---:|
| INTACT (n=7) | 192/210 = **91.43%** | 194/210 = **92.38%** | **+0.95 pp** |
| LeWM (n=7) | 181/210 = **86.19%** | 177/210 = **84.29%** | **−1.90 pp** |
| INTACT (published seeds 3072–3074 only) | 82/90 = 91.11% | 84/90 = 93.33% | +2.22 pp (p = 0.625) |
| LeWM (published seeds 3072–3074 only) | 78/90 = 86.67% | 75/90 = 83.33% | −3.33 pp (p = 0.607) |

Per-training-seed successes (out of 30 evaluation episodes):

| seed | INTACT base | INTACT SADL | LeWM base | LeWM SADL |
|---:|---:|---:|---:|---:|
| 3072 | 28 | 28 | 26 | 26 |
| 3073 | 26 | 28 | 26 | 24 |
| 3074 | 28 | 28 | 26 | 25 |
| 3075 | 27 | 27 | 25 | 25 |
| 3076 | 28 | 28 | 27 | 27 |
| 3077 | 28 | 27 | 27 | 26 |
| 3078 | 27 | 28 | 24 | 24 |
| **total** | **192/210** | **194/210** | **181/210** | **177/210** |

Training diagnostics (mean final metrics over seeds):

| Arm | task loss | loss | SIGReg loss | capacity gap | canonical capacity | bridge active |
|---|---:|---:|---:|---:|---:|---:|
| INTACT baseline | −0.1560 | −0.1387 | 1.1545 | 1.538 | 0.459 | diagnostic only |
| INTACT SADL | −0.1644 | −0.1481 | 1.0542 | 0.216 | 0.686 | 1.0 |
| LeWM baseline | 0.0131 | 0.0298 | 1.1102 | 1.379 | 0.437 | diagnostic only |
| LeWM SADL | 0.0117 | 0.0274 | 1.0169 | 0.219 | 0.630 | 1.0 |

So the SADL bridge was active on every step and improved the training-side
capacity gap/task loss, but this did not translate into a planning gain. The
single-task baselines were already strong: INTACT 91.4% and LeWM 86.2% at epoch 1
with the official SIGReg configuration, consistent with the final single-task
public values (INTACT 85.1%, LeWM 83.1% under the 300-episode protocol). With
both arms near ceiling, the primary outcome is a null; the tiny INTACT positive
and tiny LeWM negative are not statistically distinguishable.

## 3b: toy regularization-weight sweep

Full report: [TOY_RESULTS.md](TOY_RESULTS.md).

- Official anchor (SIGReg output 0.015, bridge 0.01): **2.33%** relative probe
  gain, 7/10 seeds, p = 0.027344 (Stage 1 reproduced exactly).
- Pre-specified 42-cell grid best: **11.48%** at output 0.0025 / bridge 0.1,
  10/10 seeds, exact p = 0.001953.
- Post-hoc 12-cell refinement best: **12.27%** at output 0.001 / bridge 0.4,
  10/10 seeds, p = 0.001953.
- Important: this is mainly a **relative** effect from weakening SIGReg: the
  baseline probe degrades from 0.225666 to 0.253351 while SADL brings it back to
  ~0.222. The best absolute SADL probe MSE is still the official setting
  (0.220413), not the high-bridge/low-SIGReg cells (0.222253). The 42+12 grid is
  exploratory with multiple comparisons; the official anchor is the only
  confirmatory configuration.
- The Stage 1 continuation remains non-significant (0.70%, 7/10, p = 0.119);
  no tuned continuation was run.

## 3c: exploratory from-scratch TI-JEPA with official SIGReg

Full report: [TIJEPA_RESULTS.md](TIJEPA_RESULTS.md).

Three seeds, CartPole, 512 updates, official SIGReg 0.015 and CCM bridge 0.01,
random init per seed. Mean `v_t` velocity-probe MSE: baseline 0.522744, SADL
0.528681 (**SADL 1.14% worse**; 2/3 seeds improved; exact sign-flip p = 1.0).
`q_t` probes worsened and `h_t` probes improved. This is exploratory, not a
PushT planning test; it does not add evidence for a SADL gain on TI-JEPA.

## Interpretation and limitations

1. **The headline four-task claim remains untested.** The single-task cells do
   not reproduce the 28–54 → 95% epoch-1 gap; they also do not refute it. A
   real replication needs the 260 GB of four-task data and 22,782-step cells
   (ideally a 4-GPU node or a 300 GB network volume). That is the next clean
   experiment.
2. n=7 single-task seeds, 30 evaluation episodes per checkpoint; the published
   protocol uses 100 episodes per seed and 300 in the summary table. The null
   is consistent but not measured at full evaluation resolution.
3. A40 has no FA4 fast path; the portable official path was used with a
   single-GPU layout. Global batch/BN/SIGReg/CCM were preserved.
4. The single-task baseline is already strong, so there is little headroom.
   SADL's early-training mechanism is expected to matter most under the
   four-task joint setup where the baseline is much weaker.
5. Stage 3b is a toy regularization sweep, not a substitute for the official
   cells. Stage 3c is exploratory and not a Sun et al. cell.

## Artifacts

- `stage3_summary.json` — full per-seed evaluation and paired-test summary.
- `artifacts/s3072 .. s3078/` — per-seed evaluation JSONs, per-episode sidecars,
  training metrics, contracts, logs and exported configs.
- `weights_sha256.txt` — SHA-256 of all 28 arm weights (raw weights were not
  copied off the ephemeral pods).
- `toy_sweep/`, `toy_refine/` — 42-cell and 12-cell toy grids.
- `tijepa/` — exploratory TI-JEPA JSONs and logs.
- The extracted per-seed artifacts are archived in the GitHub/HF backups; the
  raw pod tarballs were removed after extraction to keep the folder small.

All 8 training/evaluation pods were deleted; no Runpod resources are active.
No arXiv submission, website update, or X post has been made.
