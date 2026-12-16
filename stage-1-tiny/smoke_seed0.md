# Clean tiny-JEPA SADL rerun (official Sun et al. implementation)

Official SADL commit: `dc19e23622091251d84ce31cf69b6f8c9e5c493c`
Model: 31,688 parameters; 1 paired seeds; 64 CPU updates per arm.

Baseline frozen-probe MSE: `0.221578`  
SADL frozen-probe MSE: `0.223095`  
Paired mean gain (baseline - SADL): `-0.001517`  
Relative reduction: `-0.68%`  
Seeds improved: `0/1`  
Exact paired sign-flip p: `1.000000`

| seed | arm | probe MSE | rank | energy | latent MSE | bridge active |
|---:|---|---:|---:|---:|---:|---:|
| 0 | baseline | 0.221578 | 4.241 | 0.090 | 0.005824 | 64/64 |
| 0 | sadl | 0.223095 | 4.949 | 0.377 | 0.005655 | 16/64 |

Settings: SIGReg `knots=17, num_proj=1024`; CCM `output_weight=0.015`, `bridge_weight=0.01` (SADL) or `0.0` (baseline), `ridge=1e-3`, `snr=9.0`, `mode=reference_excitation_free_energy`, `demand_alpha=0.5`.

The prior `krummholz-sadl-2026-12-15` SADL results are void and were not used.
