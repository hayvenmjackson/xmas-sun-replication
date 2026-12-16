# Stage 2 pilot: TI-JEPA CartPole checkpoint + official SADL bridge

**Pilot only, n = 1 paired replicate; no p-value or population claim.**

Checkpoint: `ti-jepa-vit-tiny-cartpole.pt`, SHA-256 `62717a29698f588d7d10013f95b96a3f80ec5df68043d64d2a793eaeed377392` (matches the Hugging Face LFS hash).
Official SADL commit: `dc19e23622091251d84ce31cf69b6f8c9e5c493c`; native demand SIGReg, bridge weight 0.01.

| metric (lower is better) | before | baseline after | SADL after |
|---|---:|---:|---:|
| velocity probe from v_t | 0.080812 | 0.086409 | 0.108567 |
| velocity probe from q_t | 0.689017 | 0.671048 | 0.634603 |
| velocity probe from h_t | 0.730584 | 0.718261 | 0.677724 |
| held-out latent prediction MSE | 0.641910 | 0.684938 | 2.934448 |
| encoder h_t effective rank | 4.919 | 4.942 | 3.894 |
| encoder h_t energy | 0.000222 | 0.000145 | 0.051473 |

Primary gain (baseline - SADL) on v_t probe: `-0.022158` (-25.64% relative).
SADL bridge active on 32/32 steps; mean unweighted bridge loss 14.982; mean capacity gap 3.712.

Preflight native-vs-compact parity and bridge diagnostics are in `preflight_results.json`.
