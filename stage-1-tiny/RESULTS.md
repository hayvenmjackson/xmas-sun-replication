# Clean tiny-JEPA SADL rerun with Sun et al.'s official implementation

**Bottom line.** Using the official `zju3dv/SADL` implementation (commit
`dc19e23622091251d84ce31cf69b6f8c9e5c493c`), SADL improved the held-out frozen
probe by **2.33%** in the initial-training experiment: 7/10 seeds improved,
paired mean MSE gain 0.005253, two-sided exact paired sign-flip
*p* = 0.027344. The old 10.85% / 10-of-10 result does **not** reproduce. The old
continuation row also does not reproduce: 0.70%, 7/10 seeds, *p* = 0.119141.
The old result is treated as void.

All numbers below are on the same synthetic 31,688-parameter visual JEPA, CPU,
PyTorch 2.14.1+cpu, 64 updates per arm, 10 paired seeds.

## Primary: initial training (pre-specified)

| | Baseline | + official SADL |
|---|---:|---:|
| Mean held-out probe MSE (lower is better) | 0.225666 | 0.220413 |
| Relative reduction | — | **2.33%** |
| Seeds improved | — | **7/10** |
| Paired mean gain (baseline - SADL), 95% t interval | — | 0.005253 [0.00117, 0.00934] |
| Exact two-sided paired sign-flip p | — | 0.027344 |
| Mean encoder rank | 3.57 | 4.14 |
| Mean encoder energy | 8.05% | 46.57% |
| Mean latent prediction MSE (descriptive) | 0.005160 | 0.006197 |
| Mean steps with SADL bridge active | 64/64* | 12.7/64 |

\* The baseline's bridge gap is still computed diagnostically, but its bridge
weight is exactly zero; it is not a treatment. SADL's bridge was active on
average only 12.7 of 64 steps, i.e. the one-sided penalty switched off when
supply caught up.

SADL increased encoder rank in 9/10 seeds and encoder energy in 10/10 seeds.
That direction is consistent with Sun et al.'s claim; the previous run's
opposite rank direction was not reproduced with the official regularizer.
The magnitude is much smaller than the paper's 3.4–6.4x rank effect: here the
mean rank ratio is 4.14/3.57 = 1.16x. This toy is not their training regime.

Per-seed gains (baseline - SADL): `-0.001517, +0.007158, +0.003213, -0.000484,
+0.009836, +0.010730, +0.010948, -0.003365, +0.012116, +0.003897`.

## Secondary: continuation (post-hoc, not pre-specified)

The old table's second row was a continuation from a model already trained for
64 baseline updates. I reran it with the same official SADL loss, clearly as a
secondary test.

| | Baseline | + official SADL |
|---|---:|---:|
| Mean held-out probe MSE | 0.208545 | 0.207086 |
| Relative reduction | — | **0.70%** |
| Seeds improved | — | 7/10 |
| Paired mean gain, 95% t interval | — | 0.001459 [-0.00041, 0.00333] |
| Exact two-sided paired sign-flip p | — | 0.119141 |
| Mean encoder rank | 1.73 | 2.34 |
| Mean encoder energy | 47.54% | 97.74% |
| Mean latent prediction MSE (descriptive) | 0.037890 | 0.036850 |

This continuation is not statistically significant. The old 10.44% claim does
not reproduce. It also was not an externally acquired or collapsed checkpoint;
the old report said as much.

## Old void result vs clean rerun

| Comparison | Old baseline | Old SADL | New baseline | New SADL | Old gain | New gain |
|---|---:|---:|---:|---:|---:|---:|
| Scratch | 0.249758 | 0.222661 | 0.225666 | 0.220413 | 10.85% | **2.33%** |
| Continuation | 0.250896 | 0.224702 | 0.208545 | 0.207086 | 10.44% | **0.70%** |

The old SADL endpoint was close to the new one (0.222661 vs 0.220413), but the
old baseline was far weaker (0.249758 vs 0.225666). That inflated the apparent
SADL gain. The old implementation used a hand-written VICReg-style demand
(`(1 - sqrt(var))_+ + off-diagonal covariance`) and a hand-written supply term.
It did not use Sun et al.'s SIGReg or `CanonicalCapacityMatching`. This is the
main reason the old numbers are not a valid test of the official method.

## What was used

- Official source: <https://github.com/zju3dv/SADL>, commit
  `dc19e23622091251d84ce31cf69b6f8c9e5c493c`.
- Demand regularizer: `src/model/module.py::SIGReg(knots=17, num_proj=1024)`.
- Bridge: `src/model/collapse_study/regularizers.py::CanonicalCapacityMatching`
  with `output_weight=0.015`, `bridge_weight=0.01` (SADL) or `0.0` (baseline),
  `ridge=1e-3`, `snr=9.0`, `mode="reference_excitation_free_energy"`,
  `demand_alpha=0.5`. These are the values used by the official world-model
  path (`src/engine.py`, `src/protocol.py`).
- The toy exposes its two views as `T=2`; encoder readout is `[B,T,32]` and
  projected latent is `[T,B,16]`, matching the layout required by the official
  code.
- 31,688-parameter visual JEPA; two-frame next-view latent prediction; 2,048
  training windows; 64 AdamW updates, lr 5e-4, weight decay 1e-3.
- Ten untrained initializations copied from the prior `init/`; their SHA-256
  hashes were checked against the included `init/manifest.json` before use.
- Probe: frozen ridge regression fit on 512 separate windows (seed 910731) and
  evaluated on 512 held-out windows (seed 812017). Target = normalized final
  position + velocity.
- The two arms in a pair use the same initialization, batch order, and SIGReg
  projection RNG stream. The global Torch RNG is reset before each arm.

## Recent result from Sun et al. compared with old run

The old report said effective rank *fell* (8.44→5.34) while energy rose. The
clean official-SADL run shows rank *rising* relative to the official baseline
(3.57→4.14, 9/10 seeds) while energy also rises. The old rank direction
contradicted Sun et al.; it does not survive a clean implementation.

## Limitations

- Single synthetic toy benchmark; 31,688 parameters; 64 updates.
- The official world-model configuration was used (SIGReg 0.015, SADL 0.01).
  The repo's independent single-task helper has a different SIGReg endpoint
  preset (0.03, bridge 0.01); that variant was not run here.
- The second original experiment (an externally trained, verified untreated
  checkpoint) has not been run. The E5/TI-JEPA Runpod attempts were abandoned.
- The previous `krummholz-sadl-2026-12-15` result was not used as evidence and
  was not modified.
- No paper, website or X post has been published.

## Artifacts

- `PROTOCOL.md` — pre-specified primary protocol.
- `run_official_sadl.py` / `run_official_sadl_continuation.py` — clean code.
- `results_official_sadl.json` / `.md` — primary raw metrics and per-seed table.
- `results_official_sadl_continuation.json` / `.md` — secondary raw metrics.
- `MANIFEST.json` — SHA-256 hashes of the official components, init manifest, data tensors, code and result files.
- `models/` — final checkpoints from the clean run.
