# Secondary continuation: official-SADL tiny-JEPA rerun

Post-hoc secondary; not part of the pre-specified primary outcome.
Official SADL commit: `dc19e23622091251d84ce31cf69b6f8c9e5c493c`. Model: 31,688 parameters.

Untreated checkpoint: 64 official-SIGReg baseline updates on train seed 501003. Branches: 64 matched updates on train seed 601003.

Baseline frozen-probe MSE: `0.208545`  
SADL frozen-probe MSE: `0.207086`  
Paired mean gain (baseline - SADL): `0.001459`  
Relative reduction: `0.70%`  
Seeds improved: `7/10`  
Exact paired sign-flip p: `0.119141`

| seed | pretrain probe | baseline probe | SADL probe | gain | baseline rank | SADL rank |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.221578 | 0.208996 | 0.210340 | -0.001344 | 2.183 | 2.814 |
| 42 | 0.219812 | 0.206686 | 0.208223 | -0.001536 | 1.643 | 2.334 |
| 3072 | 0.213352 | 0.205569 | 0.203435 | 0.002134 | 1.828 | 2.506 |
| 101 | 0.218613 | 0.210921 | 0.212303 | -0.001382 | 1.827 | 2.380 |
| 223 | 0.238530 | 0.214591 | 0.209641 | 0.004950 | 1.554 | 2.115 |
| 509 | 0.240919 | 0.216168 | 0.214850 | 0.001318 | 1.560 | 2.012 |
| 719 | 0.238096 | 0.205015 | 0.203693 | 0.001322 | 1.791 | 2.141 |
| 1009 | 0.212074 | 0.200718 | 0.200227 | 0.000492 | 1.702 | 2.463 |
| 2027 | 0.240115 | 0.214506 | 0.208399 | 0.006107 | 1.472 | 2.142 |
| 4093 | 0.213572 | 0.202283 | 0.199753 | 0.002530 | 1.743 | 2.536 |

Same official settings as the primary run: SIGReg `knots=17, num_proj=1024`; CCM `output_weight=0.015`, `bridge_weight=0.01` (SADL) or `0.0` (baseline), `ridge=1e-3`, `snr=9.0`, `mode=reference_excitation_free_energy`, `demand_alpha=0.5`.
