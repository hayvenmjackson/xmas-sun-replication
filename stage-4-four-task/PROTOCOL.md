# Stage 4 protocol: joint four-task baseline/SADL replication

Status: written 2026-12-16 before any Stage 4 resource was created. This is the
pre-specified plan for the headline experiment.

## Objective

Test Sun et al.'s **epoch-1 joint four-task** claim directly, because Stage 3a
(single-task PushT) did not test it. From scratch, one epoch, official SADL:

- INTACT: baseline ~28–54% → SADL ~95.4–95.6% macro control success.
- LeWM: baseline ~23.8–47.7% → SADL ~62.8–75.3% macro control success.

The README epoch-1 chart is **joint four-task training** (PushT, Cube, Reacher,
TwoRoom), mean over training seeds 3072/3073/3074. Stage 4 reproduces that.

The toy sweep is a separate project and is not part of this experiment
(`../TOY_SEPARATE_PROJECT.md`).

## Cells

12 cells, all from scratch, official `src/train_mixed.py` path and official
`INTACT_4T_S*` / `LEWM_4T_S*` settings:

| Model | Object. | Seed | Baseline | SADL |
|---|---:|---:|---|---|
| INTACT | intact | 3072 | `INTACT_4T_S3072_BASE` (`sadl_weight=0.0`) | `INTACT_4T_S3072` (`0.01`) |
| INTACT | intact | 3073 | same | same |
| INTACT | intact | 3074 | same | same |
| LeWM | lewm | 3072 | `LEWM_4T_S3072_BASE` (`sadl_weight=0.0`) | `LEWM_4T_S3072` (`0.01`) |
| LeWM | lewm | 3073 | same | same |
| LeWM | lewm | 3074 | same | same |

- n=3 published seeds; no added seeds in the primary. n=3 is the published
  seed set and the paper's epoch-1 mean is over exactly these three.
- All official settings: `sigreg_weight=0.015`, SADL 0.01 (baseline 0.0),
  `epochs=1`, 8 frames, frameskip 5, history 3, ViT-tiny 192, batch 256,
  AdamW 5e-4, wd 1e-3, clip 1.0, cosine 1% warmup, one epoch = **22,782
  optimizer steps**.
- No old checkpoint, warm start, or continuation. Same seed and data split for
  baseline and SADL. Baseline and SADL differ only in `sadl_weight`.
- Single-GPU adaptation as in Stage 3: `world_size=1`, `micro_batch=256`,
  `global_batch=256`; global BN/SIGReg/CCM batch preserved. On H100, if the
  optional FlashAttention-4 fast kernels are not installed, the official
  portable path is used; `effective_model.json` records which path ran.
- Official 4-GPU cells were unavailable at Stage 3 (no 4×A40/4×RTX PRO 4500
  stock). A 4-GPU H100 node would be closer to the paper; if available at
  comparable cost, prefer it. Otherwise the same official code runs with
  world_size=1 as a declared layout deviation.

## Data

Official four HDF5 datasets from `DavidSunok/SADL` on Hugging Face:

| task | file | size |
|---|---|---:|
| pusht | `pusht_expert_train.h5` | 46.3 GB |
| cube | `cube_single_expert.h5` | 101.9 GB |
| reacher | `reacher.h5` | 98.9 GB |
| tworoom | `tworoom.h5` | 12.8 GB |
| **total** | | **~260 GB** |

They go on a **300 GB network volume** shared by all training pods. Download
once, run `tools/prepare_datasets.py --root <datasets> --output datasets.json`,
record file sizes and SHA-256. The training pods mount the same volume; no
per-pod 260 GB copy.

## Hardware and budget

Current RunPod balance before Stage 4 is about **$21.85**. No active pods.

Planned option (recommended for wall time because A40 stock is LOW and the
single-task allocation used seven A40s): **6 × H100 SXM 80 GB** in one data
center with the 300 GB high-performance volume, two cells per pod (same-seed
baseline then SADL), evaluating after each cell.

- H100 SXM secure price: **$4.39/hr** per pod.
- H100 NVL 94 GB secure: **$3.19/hr** (CUDA 12.8; stock LOW).
- A100 SXM 80 GB secure: **$2.19/hr** (stock MEDIUM in US-MD-1 but no volume
  there; LOW in US-KS-2/US-WA-1; would need a separate volume).
- A40 secure: **$0.59/hr** (stock LOW; only CA-MTL-1 with a volume).
- 300 GB high-performance network volume: $0.14/GB/month = ~$42/month, a few
  dollars for a day; standard volume $0.09/GB/month where available.
- Estimated Stage 4 compute: **~$105–$160** for 6 H100 SXM pods over ~4–6 h,
  plus a few dollars volume/downloader. A 6-pod A40 run would be ~$35 but
  ~10–12 h and stock-limited; an A100 run ~$70–$110 and ~6–8 h.
- Request: add approximately **$150** to RunPod so the H100 plan plus a buffer
  is covered. No billable Stage 4 resource is created until the user says go.
- StopAt on every pod: 10 h. All pods deleted after artifacts are collected;
  the network volume and checkpoint/backup decision are reported explicitly.

If the user chooses A40/A100 instead, the cells and analysis do not change;
only wall time/cost and the data-center/volume choice change.

## Evaluation

Each 4T cell has four exports, one per task. Evaluate each task with its own
export and the task's dataset:

- INTACT: `--planner direct` (the epoch-1 chart's search-free Direct).
- LeWM: `--planner cem` (Pure CEM).
- Evaluation seeds **0, 1, 42**, **10 episodes each** = 30 episodes/task, the
  same budget as Stage 3a. Macro = unweighted mean of the four task success
  rates. Mean over training seeds 3072/3073/3074.
- Primary outcome: macro success, SADL vs matched baseline, INTACT and LeWM
  separately; paired exact McNemar across the 360 evaluation episodes
  (3 training seeds × 4 tasks × 30), plus per-task rates.
- Pre-registered expectation if Sun et al. reproduce: INTACT baseline ~28–54%
  → SADL ~95%, LeWM baseline ~24–48% → SADL ~63–75%.
- The published final table uses 100 episodes per seed per task (300/task);
  the epoch-1 chart is mean over three training seeds but does not state its
  episode budget in the README. The 30/task primary is a declared lower-budget
  deviation, chosen so the whole 12-cell run is affordable. If the primary is
  ambiguous or near-null, extend to 100/task for all 12 cells before drawing a
  conclusion; do not extend only the arms that look favorable.
- Secondary: per-task rates; training metrics (task loss, SIGReg, capacity gap,
  bridge active); comparison to the official published four-task final table.

## Decision rules

- Strong replication: baseline macro in/near the published range and SADL much
  higher with non-significant overlap / large paired gap; report per-task.
- If SADL does not improve and baselines are already high (>80%), the epoch-1
  initial-training claim did not replicate under this layout; report the
  deviation and do not call SADL dead.
- Do not pool Stage 3a single-task or Stage 2b continuation into this primary.
- Do not pool the toy sweep into this paper.

## TI-JEPA on four tasks

TI-JEPA has no official four-task training cell in Sun et al.'s protocol. Its
repo trains CartPole/InertiaBall/Pendulum and retrains PushT and Reacher; its
"four tasks" results evaluate the official LeWM checkpoints, not a TI-JEPA 4T
model. A four-task TI-JEPA with SADL would be a new exploratory adaptation
(new data pipeline/action handling for Cube and TwoRoom), not a replication of
Sun et al. It is **deferred** until the INTACT/LeWM 4T headline is done; if
budget remains, it can be designed as a separate Stage 4b with its own
protocol, clearly labeled exploratory. It is not part of Stage 4's primary.

## Artifacts and integrity

- Save all 12 cells' contracts, metrics, logs, eval JSONs and per-episode
  sidecars; record exported weight SHA-256.
- Archive to GitHub/HF; do not delete the network volume until the checkpoint
  preservation decision is made (raw 4T checkpoints are ~12 × 4 exports; decide
  whether to keep the volume or copy weights).
- No arXiv, website or X post from this stage without a separate user decision.

## Actual execution (2026-12-16)

- **User choice:** 6 × A40 plan, ~$40 top-up. Balance went from $20.42 to
  $60.42 after the add.
- **Volume:** `m7r6xwanzb`, 300 GB HIGH_PERFORMANCE, CA-MTL-1, $0.14/GB/month
  (~$42/month, billed hourly). Mounted at `/workspace/stage4` on every pod.
- **Data:** downloaded 2026-12-16 12:50–12:53 UTC; 243 GiB on disk (the
  catalog sizes are decimal GB: ~260 GB). SHA-256 in `datasets_sha256.txt`;
  `datasets.json` in this folder. Downloader pod `xw82u6np5u2vjg` deleted
  after hashing at 13:02 UTC.
- **Training pods (6 × A40, 100 GB container disk, $0.59/hr each):**
  - `tigmo5fv3i82p7` — INTACT 3072
  - `msdiyeymcnsajp` — INTACT 3073
  - `cp8gnmqoobnwg1` — INTACT 3074
  - `manwlfyzlygg83` — LeWM 3072
  - `s1xjc1kp9r7z1s` — LeWM 3073
  - `69piydbs0clc3d` — LeWM 3074
  All started 2026-12-16 12:56 UTC; StopAt 2026-12-17 03:15 UTC. Each pod runs
  `run_seed.sh`, baseline then SADL, with four-task evaluation after each arm.
- **Measured speed (corrected):** 4T on one A40 is **~1.8–2.0 s/step** (data
  loading for four HDF5 streams is the bottleneck; 126 samples/s), i.e.
  **~12 h per 22,782-step cell**, not the ~4.6 h projected from single-task.
  Two cells per pod would be ~24 h. At 13:15 UTC the six baseline arms were
  restarted as **one cell per pod** (`run_cell.sh`: INTACT 3072–3074 BASE,
  LEWM 3072–3074 BASE).
- **Revised plan (user choice, 13:15 UTC):** 12 A40 pods, **one cell each**:
  the six existing pods run the baseline arms; six new pods run the SADL arms
  (INTACT 3072–3074, LEWM 3072–3074). Wall ~12–14 h plus evaluation; estimated
  compute 12 × ~13 h × $0.59 ≈ **$92**, plus volume. The ~$35 top-up arrived
  (balance $93.68); all six SADL pods were created 13:18–13:19 UTC and started
  13:20–13:21 UTC. Baseline arms started 13:22–13:23 UTC after removing
  incomplete pre-checkpoint directories (the first restart hit the official
  "Existing valid training requires --resume" guard; `run_cell.sh` now deletes
  an incomplete run without `last.ckpt` and resumes when `last.ckpt` exists).
  A second ~$20 buffer was added (balance $110.71). StopAt: baseline pods
  2026-12-17 03:30 UTC, SADL pods 2026-12-17 05:00 UTC. Measured rate at ~650
  steps: baseline ~2.05 s/step, SADL ~2.15 s/step; projected finish ~02:20–03:00
  UTC, evaluation after, within the stop times and budget.
- **Pod map:** base `tigmo5fv3i82p7`/`msdiyeymcnsajp`/`cp8gnmqoobnwg1` (INTACT
  3072/73/74), `manwlfyzlygg83`/`s1xjc1kp9r7z1s`/`69piydbs0clc3d` (LEWM
  3072/73/74); SADL `3dvf2direl8akc`/`1hh0yzaztreiws`/`ocg90hekgyx940`
  (INTACT 3072/73/74), `kba5mskntmikjh`/`at1mwz6w8bh5j6`/`pbqe085a4laa2h`
  (LEWM 3072/73/74).
- **TI-JEPA:** deferred (no official 4T TI-JEPA cell; see above).
- **Preservation:** the volume keeps the data and all four-task checkpoints
  until the checkpoint/backup decision is made. No pod/volume deletion until
  artifacts are collected; raw checkpoints are not assumed disposable this time.

### Completion (2026-12-17)

All 12 cells completed 22,782 steps. Evaluation recovery took two fixes:
`libegl1` was installed for MuJoCo, and Cube/Reacher were run with
`MUJOCO_GL=osmesa` because EGL hung on those tasks. All 48 evals are 30
episodes/task (3 eval seeds ×10), INTACT Direct, LeWM CEM. Final results:
[RESULTS.md](RESULTS.md), summary in `stage4_summary.json`, per-episode sidecars
under `artifacts/evals/`. Training/eval pods were stopped; the temporary H100
collector was terminated; volume `m7r6xwanzb` retains data and the 12 checkpoint
sets.

