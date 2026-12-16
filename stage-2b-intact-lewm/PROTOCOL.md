# Stage 2b protocol: matched SADL continuation from historical INTACT and LeWM checkpoints

Status: pre-specified before the continuation results. This is a **pilot**
(n = 1 historical checkpoint per model, 128 optimizer steps per arm), not a
from-scratch replication of the one-epoch initial-training claim.

## Objective

Take the old, pre-SADL Hugging Face releases of LeWorldModel and INTACT, add the
official SADL bridge to a matched continuation, and ask whether PushT planning
success improves over an otherwise identical baseline continuation.

This is the model family Sun et al. actually trained. It replaces the TI-JEPA
Stage 2 pilot, which used a different model and a native-demand continuation
setup.

## Historical checkpoints

- **LeWM**: `quentinll/lewm-pusht/weights.pt`, repo created 2026-03-27.
  - Local SHA-256: `48938400ae3464c9680731287f583a9cb516f55a8ec64ea13a91be47fb15b607`.
  - Config: ViT-Tiny/14, 224px, predictor `num_frames=3`, 4-frame LeWM windows,
    frameskip 5, 10-d action blocks, no actor.
- **INTACT**: original E1 task-specific checkpoint
  `INTACT-JEPA/INTACT/INTACT/intact-goal-e1-single-seed42.tar.gz`, repo created
  2026-08-03; PushT shard `intact_goal_pusht_s42_p77_v1`.
  - Local SHA-256: `b5535232e79e7672832dc824c4b19111c18f4fd43f692f3db49aff0fb562343c`.
  - Task-specific E1, PushT, 8-frame windows, history 3, four-slot actor,
    previous-action context.
- Both checkpoints are from before SADL and contain no SADL/bridge parameter.
  Both load strictly into the current SADL `jepa.JEPA` model classes after
  exact key remapping of the March-2026 LeWM encoder/predictor naming (the
  remap is recorded in `prepare_historical.py` and is a pure key rename).

## Arms

Both arms are trained with the official single-task SADL path
(`src/model/train.py`, `single_baseline.py`, commit
`dc19e23622091251d84ce31cf69b6f8c9e5c493c`) from the historical checkpoint:

- **baseline**: SIGReg endpoint, `endpoint_weight=0.03`, no SADL bridge.
- **SADL**: same SIGReg endpoint, `bridge_weight=0.01` (official single-task
  SADL default) via `CanonicalCapacityMatching`, mode
  `reference_excitation_free_energy`, demand alpha 0.5, ridge 1e-3, snr 9.0.
- INTACT keeps the E1 goal-displacement objective: local 0.1, goal 0.05,
  8 frames, history 3, four-slot actor, action block 10.
- LeWM uses the LeWM objective (no actor; local/goal weights 0), 4-frame
  windows, history 3, action block 10.
- Both arms use AdamW lr 5e-4, weight decay 1e-3, gradient clip 1.0, bf16,
  128 optimizer steps, and a global batch of 256 implemented as two 128-window
  microbatches per step on one A40 (the original 4-GPU cell used 64 windows
  per GPU).
- Both arms in a pair use the same historical weights, data split seed 42,
  loader/sampler seed, and continuation data.
- One A40 48 GB; `encoder_sdpa=all_math`, `predictor_sdpa=math`; no FlashAttention
  dependency.

Local compatibility patches to the official code (recorded here; diff is in
`patches/`):

1. `single_baseline.py::TASKS['pusht']` points at the released HDF5 filename
   `pusht_expert_train.h5` (the official helper names a Lance path; the training
   data loader and the released PushT archive are HDF5).
2. The single-baseline helper's guard rejecting `init_weights_path` is removed
   only to permit warm-starting from the verified historical checkpoints.

## Data and evaluation

- Official PushT expert archive: `pusht_expert_train.h5` (13,136,247,974-byte
  `.zst`, SHA-256 `7cfbd6d90fa2f27876379a5ff169715a36ed82edbda64f9e5b5bfa34d212f318`,
  expands to 46,300,921,856 bytes).
- Training: 90% of PushT windows, split seed 42; 128 optimizer steps.
- Planning: official `evaluate.py`, PushT, evaluation seeds 0, 1 and 42,
  10 episodes each (30 episodes per checkpoint):
  - INTACT: Direct (search-free), native interface.
  - LeWM: CEM 300x30, native interface.
- Before continuation, seed 0 scored 10/10 for INTACT and 8/10 for LeWM;
  baseline seeds 1 and 42 are part of the same 3-seed baseline evaluation.
- Primary outcome: change in mean PushT planning success over the 30
  episodes/checkpoint from the matched baseline-continuation checkpoint to the
  SADL-continuation checkpoint, for each model. Secondary: the same for
  historical-vs-after, SADL bridge diagnostics, and training loss components.

## Interpretation

This tests SADL as an add-on to already-trained historical models on their
native planning benchmark. It does **not** reproduce Sun et al.'s from-scratch
epoch-1 training claim; a from-scratch run is a separate, larger experiment.
If the old models are already near ceiling on PushT (INTACT seed 0 is 10/10),
a null or negative planning result is expected and informative about headroom.

No publication claim will be made from this pilot; no Stage 3 work starts until
this result is recorded.
