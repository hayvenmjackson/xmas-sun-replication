# Stage 2 pilot result: TI-JEPA CartPole checkpoint with official SADL

**Pilot only: one checkpoint, one paired continuation, 32 updates per arm.**
The pre-specified primary outcome was the held-out velocity probe from the
explicit motion representation `v_t`. **The pilot is negative on that
primary**: SADL made the primary probe worse than baseline.

The bridge did do what it is designed to do to the encoder geometry: it became
strongly active, raised encoder energy, and improved the secondary `h_t` and
`q_t` velocity probes. It also degraded the motion branch and latent
prediction. This is a real trade-off in this pilot, not a positive
replication of Sun et al.

## Primary and secondary results

All three columns use the same frozen-ridge probe protocol (fit episodes seed
910731, test episodes seed 812017, alpha 1.0, features standardized on fit).

| metric (lower is better) | before (checkpoint) | baseline after | SADL after |
|---|---:|---:|---:|
| **velocity probe from `v_t` (primary)** | 0.080812 | **0.086409** | **0.108567** |
| velocity probe from `q_t` | 0.689017 | 0.671048 | **0.634603** |
| velocity probe from `h_t` | 0.730584 | 0.718261 | **0.677724** |
| held-out latent prediction MSE | 0.641910 | 0.684938 | 2.934448 |
| encoder `h_t` effective rank | 4.919 | 4.942 | 3.894 |
| encoder `h_t` energy | 0.000222 | 0.000145 | **0.051473** |

- Pre-specified primary gain (`baseline - SADL`): **-0.022158** (-25.64%
  relative). Negative means SADL's `v_t` probe is worse.
- SADL bridge was active on **32/32** continuation steps. Mean unweighted
  bridge loss: 14.982; mean capacity gap: 3.712. The bridge was still active at
  the last step (loss 7.615, gap 2.760).
- `h_t` velocity MSE improved 5.7% relative to baseline after continuation, and
  `q_t` improved 5.4%, while the primary `v_t` probe worsened 25.6% and
  held-out latent prediction worsened sharply.
- The SADL arm's `h_t` effective rank fell relative to baseline while its
  energy rose by roughly 355x. Energy increase alone is not the same as the
  paper's rank recovery.

These secondary numbers do not rescue the pre-specified primary outcome, and
the pilot has no p-value (n=1 pair).

## What was tested

- Starting checkpoint: TI-JEPA ViT-Tiny CartPole, `official_scale/cartpole_tijepa.pt`
  from `TingheOliver/TI-JEPA-checkpoints`, SHA-256
  `62717a29698f588d7d10013f95b96a3f80ec5df68043d64d2a793eaeed377392`, matching
  the Hugging Face LFS hash. The release is non-SADL and the checkpoint args
  contain no SADL parameter.
- Baseline arm: native TI-JEPA objective, continued for 32 updates
  (`l_q + l_v + 5.0 * native_SIGReg(q_all) + 1.0 * variance_floor(v)`), AdamW,
  lr 5e-5, weight decay 1e-3, gradient clip 1.0, batch size 8.
- SADL arm: same objective and data, plus the official
  `CanonicalCapacityMatching` bridge (`bridge_weight=0.01`,
  `output_weight=5.0` matching the native `lambda_reg`, `ridge=1e-3`,
  `snr=9.0`, `mode=reference_excitation_free_energy`, `demand_alpha=0.5`).
  The bridge connects the ViT backbone CLS features `H` (192-d) to the pose
  projector output `q` (96-d) for context and target frames. The demand term
  remains TI-JEPA's native SIGReg; only the SADL one-sided bridge is added.
- Data: native TI-JEPA CartPole at 224x224, `k=3`, 40-step episodes.
  Probe fit/test: 4 episodes each, seeds 910731 / 812017.
  Continuation: 8 episodes, seed 501003; 32 updates at batch 8.
- Paired RNG: the two arms share the starting checkpoint, data order, probe,
  and Torch RNG state (projection and dropout draws).

## Preflight parity

`preflight_results.json` records the native-vs-compact check on one batch:

- native vs compact loss difference: `3.6e-7`; max parameter-gradient
  difference: `5.3e-5` with gradient norm ~672.
- CCM with `bridge_weight=0` produced the same loss as the native demand term
  (difference 0.0) and a max parameter-gradient difference of `5.7e-6`.
- The bridge with weight 0.01 was active at initialization: input capacity
  `0.000816`, target capacity `0.344`, gap `6.043`, unweighted bridge loss
  `36.52`.

The parity result indicates the compact implementation preserves the TI-JEPA
objective; the SADL addition is the bridge itself.

## Interpretation and limitations

- This is a **pilot**, not a replication. It uses one trained checkpoint, one
  continuation data seed, 32 updates, and a linear probe rather than the
  paper's planning evaluation.
- The demand term here is TI-JEPA's native SIGReg, not Sun et al.'s `SIGReg`
  configuration. SADL is designed to work with any demand regularizer, and
  keeping the native demand was intended to isolate the bridge as the only
  change. A variant using the official SIGReg demand at `0.015` has not been
  run.
- The SADL hyperparameter was the official bridge weight 0.01, but the native
  `lambda_reg=5.0` is much larger than the official world-model SIGReg weight
  0.015, so the relative scale of bridge to demand differs from the paper's
  released recipe. The pilot result should not be read as a test of SADL under
  the paper's exact LeWM/INTACT configuration.
- The primary probe is from `v_t`; SADL's bridge directly targets `H -> q`, so
  the improved `h_t` and `q_t` probes are consistent with where the bridge
  acts, while the separate motion branch degrades.
- No multi-seed p-value, no planning evaluation, and no publication claim.

## Next step

Before drawing a conclusion about SADL on trained checkpoints, the next
pre-registered step is a multi-seed replication of this exact pilot protocol
(several continuation data seeds), followed by a separate pre-registered variant
that uses the official SIGReg demand. The separate motion-branch degradation
should be tracked as a primary diagnostic in that replication.
