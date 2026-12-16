# Stage 3c exploratory: from-scratch TI-JEPA with official SIGReg/CCM

**Status: exploratory, negative on the pre-specified velocity probe.** Three
seeds of a from-scratch TI-JEPA on CartPole, 512 updates per arm, with the
official SIGReg output weight 0.015 and CCM bridge 0.01. This is not part of the
official INTACT/LeWM 3a test.

| seed | baseline `v_t` probe MSE | SADL `v_t` probe MSE | direction |
|---:|---:|---:|---|
| 0 | 0.614189 | 0.462331 | SADL better |
| 1 | 0.318017 | 0.582387 | SADL worse |
| 2 | 0.636025 | 0.541324 | SADL better |
| mean | **0.522744** | **0.528681** | **SADL +1.14% worse** |

2/3 seeds improved; exact paired sign-flip p = 1.0 (n=3; all 8 sign patterns).
Secondary probes: mean `q_t` MSE 0.604758 -> 0.655001 (worse), mean `h_t` MSE
0.773933 -> 0.613732 (better). The result is high-variance and does not support
a SADL improvement for this model.

**Conclusion (2026-12-16):** in this single-task TI-JEPA setup, SADL does not
improve the velocity representation. The p-value near 1 also means we cannot
claim SADL harms TI-JEPA; the honest statement is "no detectable improvement,
not evidence of harm." This is a single-task exploratory result, not one of the
official four-task cells.

Protocol/implementation:

- Model/data: Stage 2 TI-JEPA (`TIJEPAEncoder` ViT-tiny, `OfficialTIJEPAPredictor`,
  CartPole, 32 training episodes, 8-frame windows as in Stage 2's data loader).
- Random initialization per seed; both arms start from the same state; both use
  the same training order.
- Baseline: official `SIGReg(knots=17, num_proj=1024)` on `q_all`, weight 0.015.
- SADL: official `CanonicalCapacityMatching(official SIGReg, output_weight=0.015,
  bridge_weight=0.01, ridge=1e-3, snr=9.0, mode=reference_excitation_free_energy,
  demand_alpha=0.5)` on `(h_all, q_all^T)`.
- Task loss: `l_q + l_v + 1.0 * l_var`; AdamW lr 5e-4, weight decay 1e-3,
  gradient clip 1.0, batch 8, 512 updates.
- Evaluation: Stage 2's frozen ridge velocity probe from `v_t`; fit/test episodes
  as in Stage 2. Only post-training probes are in the JSON; the from-scratch
  starting probe is not meaningful for a random model.
- This is **not** a PushT planning test and not a replication of Sun et al.'s
  INTACT/LeWM cells. It is exploratory because the user asked to include
  TI-JEPA with the official regularizer.

Raw results and logs: `tijepa/` and `logs/` in this stage's folder.
