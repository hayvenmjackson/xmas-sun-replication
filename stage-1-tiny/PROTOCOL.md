# Clean rerun of the tiny visual-JEPA SADL experiment

Status: pre-specified before the new run. The earlier `krummholz-sadl-2026-12-15`
results are treated as void and are not used as evidence here.

## Question

For a <10M-parameter, locally generated visual JEPA, does adding the SADL
regularizer from Sun et al. to a matched training run improve initial training
under a frozen linear probe?

## Official method used

Source: https://github.com/zju3dv/SADL, commit
`dc19e23622091251d84ce31cf69b6f8c9e5c493c`.

Components imported without modification from that checkout:

- `src/model/module.py::SIGReg` (the official Demand regularizer)
- `src/model/collapse_study/regularizers.py::CanonicalCapacityMatching`

Settings, matching the official world-model path (`src/engine.py` and the
`COMMON` contract in `src/protocol.py`):

- `SIGReg(knots=17, num_proj=1024)`
- `CanonicalCapacityMatching(..., output_weight=0.015, ridge=1e-3, snr=9.0,
  mode="reference_excitation_free_energy", demand_alpha=0.5)`
- baseline arm: the same demand term with `bridge_weight=0.0`
- SADL arm: `bridge_weight=0.01`

The official code expects encoder readouts `[batch, time, dim]` and projected
latents `[time, batch, dim]`; the toy feeds both views of each training pair
as `time=2`.

The earlier run did *not* use this method: it used a hand-written VICReg-style
demand and a hand-written supply term. That implementation and its results are
not used in this rerun.

## Toy model and data

The model is the same 31,688-parameter two-frame visual JEPA architecture as the
earlier toy: a 3-layer strided CNN encoder, a BatchNorm+MLP projector, and an
MLP predictor trained with next-view latent MSE. The ten untrained
initializations are copied from the prior `init/` directory; their SHA-256
hashes are checked against the included `init/manifest.json` before use.

The synthetic task and probe are reproduced from the earlier design:

- 32x32 frames containing a moving disk or square, with observation noise.
- Training: 2,048 windows (seed 501003), batch 32, one pass = 64 updates.
- Probe fit: 512 windows (seed 910731); held-out test: 512 windows (seed 812017).
- Target: normalized final position (2 dims) and velocity (2 dims).
- Probe: ridge regression fitted to the frozen encoder output on the probe set,
  evaluated by MSE on the held-out set. Lower is better.

## Training protocol

- 10 paired seeds: 0, 42, 101, 223, 509, 719, 1009, 2027, 3072, 4093.
- AdamW, lr 5e-4, weight_decay 1e-3, no scheduler, no gradient clipping.
- Each arm starts from the same untrained initialization, uses the same batch
  order, and is run for the same 64 updates.
- To pair the stochastic SIGReg projections, the global Torch RNG is reset to
  the same state before each arm. The two arms therefore see the same random
  projection directions at each step.
- The old continuation/recovery comparison is **not** part of this rerun; this
  is the original initial-training experiment only.

## Outcomes

Primary, pre-specified: paired difference in held-out frozen-probe MSE after
the 64 updates (`baseline - SADL`; positive means SADL is better). Secondary:
per-seed probe MSE, effective rank and energy of the encoder readout, latent
prediction MSE, and how often the SADL bridge is active.

The configuration above is fixed before looking at the new results; I will not
tune the weights to produce a positive result. If the result is null or
negative, that is the result reported.
