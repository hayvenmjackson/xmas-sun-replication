# Stage 3 protocol: from-scratch INTACT/LeWM replication and toy weight sweep

Status: written after the first baseline cell started but before any cell completed
and before any evaluation. This is the pre-specified Stage 3 analysis plan.

**Post-hoc scope note (Dec 16).** The SADL README epoch-1 chart that reports
28.2–54.4 → 95.4–95.6% (INTACT) and 23.8–47.7 → 62.8–75.3% (LeWM) is explicitly
**joint four-task training**, not single-task PushT. This protocol's 3a cells
are single-task PushT, matching the historical E1/LeWM checkpoints. The
four-task datasets total about 260 GB and one epoch is 22,782 steps, which did
not fit the overnight single-GPU/100 GB-pod budget; 4T remains untested. The
3a result is therefore a single-task null, not a test of the 4T headline. See
`RESULTS.md`.

## Objective

Stage 2b showed that SADL did not help when added to already-trained historical
checkpoints. Stage 3 tests the claim in the regime where Sun et al. reported it:
**from-scratch, one-epoch, initial training**. It also tunes the SIGReg/SADL
weights on the tiny Stage 1 model, which is the cheapest from-scratch testbed.

Two independent workstreams:

1. **3a — official from-scratch baseline/SADL cells** for historical INTACT and
   LeWM families on PushT, with Sun et al.'s exact training configuration:
   SIGReg weight 0.015, SADL bridge 0.01, one epoch, global batch 256, and the
   official single-task cells (`INTACT_PUSHT_S*`, `LEWM_PUSHT_S*`).
2. **3b — tiny-model regularization sweep**, 42 pre-specified SIGReg x bridge
   weight combinations on the Stage 1 model, 10 paired seeds, same data and
   frozen probe.

TI-JEPA is an exploratory third item; it is not part of the 3a/3b primary
outcomes.

## 3a: from-scratch INTACT and LeWM on PushT

- Code: official SADL at `dc19e23622091251d84ce31cf69b6f8c9e5c493c`, official
  `src/train_mixed.py` / `src/engine.py` path, not the single-baseline helper.
- Models/objective: official single-task `INTACT_PUSHT_S*` (latent prediction +
  goal-conditioned action) and `LEWM_PUSHT_S*` (latent prediction only). No old
  checkpoint is used; every arm starts from the seeded random initialization of
  its training cell.
- Seeds: **3072, 3073, 3074, 3075, 3076, 3077, 3078** (n=7; 3072-3074 are the
  published seeds, 3075-3078 are added for power within the overnight budget).
  Baseline and SADL use the same seed.
- Exact common settings: `sigreg_weight=0.015`, `sadl_weight=0.01` (SADL) or
  `0.0` (baseline), `epochs=1`, PushT split 90% (seed-dependent), 8 frames,
  frameskip 5, history 3, ViT-tiny/14 224px, batch 256 windows, AdamW lr 5e-4,
  wd 1e-3, grad clip 1.0, bf16, cosine with 1% warmup, 5,654 optimizer steps.
- **One-GPU execution adaptation:** the official cells require four GPUs. No
  4-GPU A40 capacity was available, so the same official code is run with
  `world_size=1`, `micro_batch=256`, `global_batch=256`, `accumulation=1`.
  The global batch, logical BatchNorm groups, SIGReg and CCM site are unchanged;
  the single rank sees all 256 windows. `execution='sadl_fast'` is requested;
  on A40 it automatically falls back to the official portable operator path.
  This is recorded as a deviation from the paper's 4 x 64 GPU layout.
- **Arms:** baseline cells have `sadl_weight=0.0` and are otherwise identical
  (SIGReg 0.015 is the endpoint in both arms). SADL cells have 0.01 bridge.
  The 28 cells are `{INTACT,LEWM}_PUSHT_S{3072..3078}_1G[_BASE]`.
- Primary outcome: mean PushT planning success over evaluation seeds 0/1/42 x
  10 episodes (30 episodes per checkpoint), SADL minus baseline, paired by
  evaluation episode. Report the seven-seed result and the published-seed
  (3072-3074) subset. Also report exact McNemar tests and per-seed values.
- Secondary: loss / capacity / bridge diagnostics from `metrics.jsonl`; old
  Stage 2b checkpoint success rates for context (not a paired comparison).
- No early stopping or seed replacement; complete all seven seeds unless a pod
  fails.

## 3b: toy regularization sweep

- Model/data/inits/probe: exactly Stage 1 (`stage-1-tiny`), 31,688 parameters,
  64 CPU updates, paired seeds 0, 42, 3072, 101, 223, 509, 719, 1009, 2027,
  4093, frozen ridge probe from `v_t`, exact official `SIGReg(knots=17,
  num_proj=1024)` and `CanonicalCapacityMatching` (ridge 1e-3, snr 9.0, mode
  reference_excitation_free_energy, demand_alpha 0.5).
- Pre-specified grid: SIGReg output weight in
  `{0.0025, 0.005, 0.01, 0.015, 0.03, 0.05, 0.075}` x bridge weight in
  `{0.0025, 0.005, 0.01, 0.02, 0.05, 0.1}` = 42 configurations, 10 seeds each.
  The official anchor (0.015, 0.01) is included and is the Stage 1 reference.
- Each configuration is a paired baseline/SADL comparison; primary metric is
  the mean paired frozen-probe MSE gain. Report exact paired sign-flip p per
  configuration, all 42 rows, and the best settings. The grid is exploratory
  (multiple comparisons); no single grid winner is claimed as confirmatory.
- Optionally follow the best settings with a continuation check if time allows;
  it is secondary and labelled post-hoc.

## TI-JEPA (exploratory)

If time and budget permit after 3a, include TI-JEPA in a from-scratch
baseline/SADL comparison with official SIGReg/CCM rather than its native demand
regularizer. It will be reported separately and will not alter 3a/3b outcomes.

## Evaluation and budget

- Official `evaluate.py`; PushT; INTACT Direct and LeWM CEM; seeds 0/1/42;
  10 episodes each. The published protocol uses 100 episodes/seed; 30 is the
  overnight pilot budget. If the primary contrast is ambiguous, extend the
  published-seed checkpoints only.
- One A40 pod per training seed, seven pods in parallel, $0.59/hr each. Toy
  sweep runs locally on CPU. The account balance at start was $45.33; expected
  GPU spend for 28 cells is under ~$25, leaving reserve. All pods are deleted
  after archiving.
- All training logs, `metrics.jsonl`, contracts, exports, evaluation JSONs and
  sidecars are archived; checkpoints are copied to persistent storage/HF if
  time permits.

## Interpretation

- If SADL improves from-scratch PushT success over matched baseline, that
  replicates the qualitative initial-training claim; if not, it is evidence
  against it under the official config.
- Stage 2b and Stage 3 answer different questions: add-on to strong historical
  checkpoints versus initial training from random initialization.
- The toy sweep asks how much the SIGReg/bridge weights move the small-model
  effect; it does not substitute for the official INTACT/LeWM cells.
