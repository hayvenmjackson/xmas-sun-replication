# Clean tiny-JEPA SADL rerun (official Sun et al. implementation)

Official SADL commit: `dc19e23622091251d84ce31cf69b6f8c9e5c493c`
Model: 31,688 parameters; 10 paired seeds; 64 CPU updates per arm.

Baseline frozen-probe MSE: `0.225666`  
SADL frozen-probe MSE: `0.220413`  
Paired mean gain (baseline - SADL): `0.005253`  
Relative reduction: `2.33%`  
Seeds improved: `7/10`  
Exact paired sign-flip p: `0.027344`

| seed | arm | probe MSE | rank | energy | latent MSE | bridge active |
|---:|---|---:|---:|---:|---:|---:|
| 0 | baseline | 0.221578 | 4.241 | 0.090 | 0.005824 | 64/64 |
| 0 | sadl | 0.223095 | 4.949 | 0.377 | 0.005655 | 16/64 |
| 42 | baseline | 0.219812 | 2.686 | 0.060 | 0.004222 | 64/64 |
| 42 | sadl | 0.212655 | 3.036 | 0.591 | 0.006922 | 24/64 |
| 3072 | baseline | 0.213352 | 3.596 | 0.104 | 0.006102 | 64/64 |
| 3072 | sadl | 0.210139 | 4.276 | 0.750 | 0.007780 | 4/64 |
| 101 | baseline | 0.218613 | 2.268 | 0.216 | 0.009391 | 64/64 |
| 101 | sadl | 0.219096 | 2.744 | 0.773 | 0.010017 | 25/64 |
| 223 | baseline | 0.238530 | 3.608 | 0.033 | 0.003006 | 64/64 |
| 223 | sadl | 0.228695 | 4.569 | 0.200 | 0.003593 | 9/64 |
| 509 | baseline | 0.240919 | 4.362 | 0.030 | 0.003295 | 64/64 |
| 509 | sadl | 0.230189 | 4.918 | 0.178 | 0.003802 | 4/64 |
| 719 | baseline | 0.238096 | 5.806 | 0.038 | 0.004341 | 64/64 |
| 719 | sadl | 0.227148 | 5.702 | 0.162 | 0.005172 | 4/64 |
| 1009 | baseline | 0.212074 | 4.075 | 0.044 | 0.003713 | 64/64 |
| 1009 | sadl | 0.215439 | 4.249 | 0.445 | 0.004701 | 4/64 |
| 2027 | baseline | 0.240115 | 2.197 | 0.083 | 0.004709 | 64/64 |
| 2027 | sadl | 0.227999 | 3.312 | 0.540 | 0.005723 | 19/64 |
| 4093 | baseline | 0.213572 | 2.820 | 0.106 | 0.006999 | 64/64 |
| 4093 | sadl | 0.209675 | 3.627 | 0.639 | 0.008602 | 18/64 |

Settings: SIGReg `knots=17, num_proj=1024`; CCM `output_weight=0.015`, `bridge_weight=0.01` (SADL) or `0.0` (baseline), `ridge=1e-3`, `snr=9.0`, `mode=reference_excitation_free_energy`, `demand_alpha=0.5`.

The prior `krummholz-sadl-2026-12-15` SADL results are void and were not used.
