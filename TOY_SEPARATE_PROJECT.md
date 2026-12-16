# The toy regularization sweep is a separate research project

**Decision (2026-12-16):** the tiny-model SIGReg/SADL weight sweep is not part of
the SADL replication or its paper. It is a separate research project / separate
paper. This file records that boundary so the two lines of work are not mixed in
a write-up, a blog post, an X thread, or an arXiv abstract.

## What belongs to the toy project

- The Stage 1 tiny visual JEPA (31,688 parameters, synthetic moving-shape data,
  10 paired seeds, 64 CPU updates) and its official-SADL rerun.
- The Stage 3b 42-cell coarse grid and 12-cell post-hoc refinement of
  SIGReg output weight x SADL bridge weight.
- The finding that the relative SADL gain is much larger when SIGReg is
  weakened (official 2.33%; best pre-specified 11.48%; post-hoc best 12.27%,
  10/10 seeds), while the best absolute SADL probe remains the official setting
  (0.220413 vs 0.222253).
- Any future continuation tuning or further toy-model experiments.

Files: `stage-1-tiny/`, `stage-3-fromscratch/TOY_RESULTS.md`,
`stage-3-fromscratch/toy_sweep/`, `stage-3-fromscratch/toy_refine/`,
`stage-3-fromscratch/toy_sweep.py`, `run_toy_sweep.py`, `run_toy_refine.py`.

## What belongs to the SADL replication project

- Stage 2: TI-JEPA trained-checkpoint continuation pilot.
- Stage 2b: historical INTACT E1 / LeWM matched continuation.
- Stage 3a: from-scratch single-task PushT (the pilot that preceded the
  four-task run).
- The planned Stage 4: joint four-task PushT/Cube/Reacher/TwoRoom baseline/SADL
  run on INTACT and LeWM (and TI-JEPA if feasible).
- Only those results speak to Sun et al.'s claims. The toy sweep should be cited
  as a separate companion project, if at all, not used as evidence for or
  against the official INTACT/LeWM cells.

## Why the boundary matters

The toy's relative gain is largely a denominator effect: weakening SIGReg makes
the baseline worse, so SADL's rescue looks larger. It is not a test of the
official four-task initial-training claim and never was. Mixing it into the SADL
paper would overstate both the toy and the replication.

No toy paper has been written or posted yet.
