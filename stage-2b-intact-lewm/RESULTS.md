# Stage 2b results: matched SADL continuation from historical INTACT and LeWM checkpoints

**Bottom line: negative add-on pilot.** Starting from the old, pre-SADL
Hugging Face checkpoints, 128 matched continuation steps did not improve PushT
planning with the official SADL bridge. SADL was numerically below the
otherwise identical baseline continuation for both models:

| Model (historical checkpoint) | Old checkpoint | Baseline continuation | SADL continuation | SADL − baseline |
|---|---:|---:|---:|---:|
| INTACT E1 seed 42 (8-frame) | 27/30 = **90.00%** | 25/30 = **83.33%** | 24/30 = **80.00%** | **−3.33 pp** (−1 episode) |
| LeWM March 2026 (4-frame) | 25/30 = **83.33%** | 26/30 = **86.67%** | 22/30 = **73.33%** | **−13.33 pp** (−4 episodes) |

Evaluation: official `evaluate.py`, PushT, seeds 0/1/42, 10 episodes each
(30 episodes per checkpoint); INTACT Direct, LeWM CEM. Paired exact McNemar on
the 30 episodes: INTACT baseline vs SADL has 2 baseline-only and 1 SADL-only
success (p = 1.0); LeWM baseline vs SADL has 4 baseline-only and 0 SADL-only
successes (p = 0.125). Neither difference is statistically distinguishable
from noise at n = 30, but neither is in SADL's favor.

The old checkpoints are strong on PushT (90.0% and 83.33% with this 30-episode
protocol), so there was little headroom; SADL did not preserve their planning
performance in this short continuation.

## What was tested

Protocol: [PROTOCOL.md](PROTOCOL.md). Protocol was written before treatment
results and is unchanged except for the pre-result choices recorded there
(128 optimizer steps; 3 evaluation seeds).

- **INTACT**: original E1 task-specific PushT checkpoint
  `INTACT-JEPA/INTACT/INTACT/intact-goal-e1-single-seed42.tar.gz`
  (SHA-256 `b5535232…`), 8-frame windows, goal-displacement objective, four-slot
  actor, previous-action context.
- **LeWM**: `quentinll/lewm-pusht/weights.pt` (SHA-256 `48938400…`, repo created
  2026-03-27), 4-frame LeWM windows, no actor. The March-2026 ViT key naming
  was remapped to the current SADL encoder naming; both old checkpoints load
  **strictly** (`strict=True`) into the current `jepa.JEPA` classes.
- Neither old checkpoint contains any SADL/bridge parameter.
- Official SADL code at `dc19e23622091251d84ce31cf69b6f8c9e5c493c`, single-task
  `single_baseline.py` path: endpoint `sig` weight 0.03, bridge weight 0.01 in
  SADL, baseline bridge 0.0, `CanonicalCapacityMatching` reference-excitation
  free-energy mode. One A40, bf16, AdamW lr 5e-4, weight decay 1e-3, gradient
  clip 1.0, global batch 256 as 2 × 128 microbatches, 128 optimizer steps,
  data split seed 42 (90% of PushT).
- Data: official PushT expert archive, `.zst` SHA-256
  `7cfbd6d90fa2f27876379a5ff169715a36ed82edbda64f9e5b5bfa34d212f318`.
- The only local code changes are in
  [patches/stage2b_local.patch](patches/stage2b_local.patch): the single-baseline
  helper maps `pusht` to the released HDF5 name and allows warm-starting from a
  verified checkpoint. Training configs and logs are in
  [artifacts/](artifacts/).

## Planning results

Per-seed successes (out of 10 per seed):

| Checkpoint | seed 0 | seed 1 | seed 42 | Total | Success rate |
|---|---:|---:|---:|---:|---:|
| INTACT old | 10 | 8 | 9 | 27/30 | 90.00% |
| INTACT baseline continuation | 9 | 8 | 8 | 25/30 | 83.33% |
| INTACT SADL continuation | 8 | 8 | 8 | 24/30 | 80.00% |
| LeWM old | 8 | 9 | 8 | 25/30 | 83.33% |
| LeWM baseline continuation | 9 | 9 | 8 | 26/30 | 86.67% |
| LeWM SADL continuation | 8 | 8 | 6 | 22/30 | 73.33% |

Paired episode changes:

| Comparison | Successes (A → B) | A-only | B-only | Exact McNemar p |
|---|---:|---:|---:|---:|
| INTACT old → baseline | 27 → 25 | 2 | 0 | 0.500 |
| INTACT old → SADL | 27 → 24 | 4 | 1 | 0.375 |
| INTACT baseline → SADL | 25 → 24 | 2 | 1 | 1.000 |
| LeWM old → baseline | 25 → 26 | 2 | 3 | 1.000 |
| LeWM old → SADL | 25 → 22 | 5 | 2 | 0.453 |
| LeWM baseline → SADL | 26 → 22 | 4 | 0 | 0.125 |

The evaluation harness and historical checkpoints are validated by the old
checkpoint scores: INTACT E1 is in the published range, and old LeWM is
similarly strong. The old INTACT E1 seed-0 result was 10/10 in an independent
earlier 10-episode run.

## Training diagnostics

The SADL bridge was active on every logged step of both SADL arms
(`joint_bridge_active = 1.0`), and the joint health/capacity diagnostics were
non-degenerate:

| Arm | pred loss | Δ vs baseline | action loss | joint loss | joint health | bridge active |
|---|---:|---:|---:|---:|---:|---:|
| INTACT baseline | 0.032866 | — | −0.14453 | 0 | — | — |
| INTACT SADL | 0.032705 | −0.49% | −0.14386 | 0.06412 | 0.938 | 1.0 |
| LeWM baseline | 0.028536 | — | 0 | 0 | — | — |
| LeWM SADL | 0.029943 | +4.93% | 0 | 0.03416 | 0.966 | 1.0 |

- INTACT SADL predictor loss was marginally lower than baseline, while its
  planning success was lower. So this is not a case of the bridge being
  inactive or obviously broken.
- LeWM SADL predictor loss was worse than baseline, and planning was also
  lower. Its capacity-gap diagnostics were non-degenerate (canonical capacity
  0.700, capacity gap 0.648).
- Action NLL/MAE entries are from the INTACT actor; they are zero for LeWM
  because LeWM has no actor (`intent_actor: null`, intent losses zero).

Full metrics, weights hashes, configs and logs are in `artifacts/`.

## Interpretation

This is evidence about **SADL as an add-on to already-trained historical
checkpoints**, not about Sun et al.'s from-scratch initial-training claim. The
two are different experiments:

- Sun et al. report gains from starting at an untrained/collapsed model and
  training with SADL from the beginning.
- Here both arms start from models with 90.00% / 83.33% PushT success and then
  receive a short, fresh-optimizer continuation. The baseline continuation
  itself moved INTACT down (90.00 → 83.33) and LeWM up slightly
  (83.33 → 86.67); SADL did not rescue INTACT and hurt LeWM by 13.33 pp in the
  paired episodes.
- With n = 30 episodes and one historical checkpoint per model, the differences
  are not statistically significant. The direction is nevertheless consistently
  non-positive for SADL, and the LeWM arm has zero SADL-only successes.
- Because both old models are already near ceiling on PushT, a null result is
  unsurprising. It is also possible that the 128-step continuation is too short
  or that a fresh AdamW optimizer at 5e-4 perturbs trained models before the
  bridge can help. Those are follow-up questions, not excuses for the recorded
  primary outcome.

**What this does not show:** it does not refute SADL's initial-training results,
and it does not show that SADL is inert. It shows that in this minimal
historical-checkpoint continuation, the official bridge did not improve PushT
planning over the matched baseline.

## Limitations

1. One historical checkpoint per model; no seed replication at the checkpoint
   level.
2. 30 evaluation episodes per checkpoint (seeds 0/1/42 × 10), not the paper's
   100 episodes per seed.
3. 128 optimizer steps per arm is ~2.3% of a PushT epoch; this is a pilot, not
   a full continuation.
4. Different native protocols are retained for the two old models: INTACT E1
   uses 8 frames/Direct; old LeWM uses 4 frames/CEM. Comparisons are matched
   within each model, not across models.
5. The old LeWM training objective had SIGReg; the SADL single-task baseline
   uses the official `sig` endpoint at weight 0.03. This is the official
   matched baseline recipe, but not necessarily the exact original LeWM
   optimizer/schedule.
6. The final arm weights were generated on the ephemeral RunPod container and
   were not copied off it; the pod was deleted after archiving. Configs, logs,
   eval sidecars, metadata, and SHA-256 hashes of the four arm weights are
   preserved in `artifacts/`. The run is reproducible from the archived
   configs and the two old Hugging Face checkpoints.

## Artifacts

- `artifacts/results/` — six 3-seed evaluation JSONs (old, baseline, SADL per
  model).
- `artifacts/eval_sidecars/` — per-episode sidecars used for the paired
  comparisons.
- `artifacts/training/<arm>/` — final training metadata, exported model config,
  full train config, run metadata.
- `artifacts/logs/` — full training and old-baseline evaluation logs.
- `artifacts/trained_weights.sha256` — SHA-256 of the four continuation
  checkpoints.
- `artifacts/configs/`, `artifacts/patches/`, `prepare_historical.py` — exact
  configs, the two-line local patch and the old-checkpoint conversion script.
- `stage2b_summary.json` — machine-readable summary (training, evaluation,
  paired tests).
- `stage2b_artifacts.tar.gz` — archive of `artifacts/`.

No Stage 3 work was started. No publication claim is made from this pilot.
