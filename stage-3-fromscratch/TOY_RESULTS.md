# Stage 3b: toy regularization-weight sweep

> **Separate research project.** This toy sweep is not part of the SADL
> replication or its paper. See [../TOY_SEPARATE_PROJECT.md](../TOY_SEPARATE_PROJECT.md).

**Bottom line.** On the 31,688-parameter Stage 1 tiny visual JEPA, increasing the
SADL bridge weight and weakening the SIGReg output weight produced much larger
*relative* probe gains than the official 0.015/0.01 anchor: best pre-specified
coarse cell **11.48%** (10/10 seeds, exact paired sign-flip p = 0.001953 at
output weight 0.0025 / bridge 0.1), and post-hoc best **12.27%** (10/10,
p = 0.001953 at 0.001 / 0.4). The official anchor reproduced Stage 1 exactly:
2.33%, 7/10, p = 0.027344.

This is a **relative-gain** result, not a better absolute endpoint: the lowest
SADL probe MSE remains the official setting (0.220413) versus 0.222253 at
0.001/0.4. Weakening SIGReg makes the baseline much worse (0.225666 -> 0.253351)
while SADL brings it back near 0.222; the relative gain grows because the
baseline weakens, not because SADL beats its own official endpoint. That is the
supply/demand behavior one would expect, and it is the main reason the toy is
not a substitute for the official INTACT/LeWM cells.

## Pre-specified grid (42 cells, 10 paired seeds, 64 updates)

Official anchor: output weight 0.015, bridge 0.01.

| output weight | bridge | baseline probe MSE | SADL probe MSE | relative gain | seeds | p (sign-flip) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.0025 | 0.1 | 0.251188 | 0.222352 | **11.48%** | 10/10 | 0.001953 |
| 0.0025 | 0.05 | 0.251188 | 0.222714 | 11.34% | 10/10 | 0.001953 |
| 0.0025 | 0.02 | 0.251188 | 0.224686 | 10.55% | 10/10 | 0.001953 |
| 0.005 | 0.1 | 0.247706 | 0.222334 | 10.24% | 10/10 | 0.001953 |
| 0.005 | 0.05 | 0.247706 | 0.222569 | 10.15% | 10/10 | 0.001953 |
| 0.0025 | 0.01 | 0.251188 | 0.228065 | 9.21% | 10/10 | 0.001953 |
| 0.015 | 0.01 | 0.225666 | 0.220413 | 2.33% | 7/10 | 0.027344 |

Full grid: [toy_sweep/grid_summary.json](toy_sweep/grid_summary.json).

The exact sign-flip p at 10/10 is the floor 2 / 2^10 = 0.001953. The 42-cell
grid has no multiple-comparison correction; the pattern is a smooth trend
(stronger bridge, weaker endpoint) rather than a single isolated winner.

## Post-hoc refinement (12 cells)

After the coarse grid, a refinement around the low-endpoint/high-bridge corner
was run (not confirmatory):

| output weight | bridge | baseline probe MSE | SADL probe MSE | relative gain | seeds | p |
|---:|---:|---:|---:|---:|---:|---:|
| 0.001 | 0.4 | 0.253351 | 0.222253 | **12.27%** | 10/10 | 0.001953 |
| 0.001 | 0.1 | 0.253351 | 0.222377 | 12.23% | 10/10 | 0.001953 |
| 0.001 | 0.2 | 0.253351 | 0.222442 | 12.20% | 10/10 | 0.001953 |
| 0.001 | 0.05 | 0.253351 | 0.222825 | 12.05% | 10/10 | 0.001953 |
| 0.0025 | 0.4 | 0.251188 | 0.222182 | 11.55% | 10/10 | 0.001953 |

Full refinement: [toy_refine/grid_summary.json](toy_refine/grid_summary.json).
The refinement was chosen after seeing the coarse grid and is exploratory.

## Interpretation

- The toy confirms that the SADL bridge can lift a weak-demand/from-scratch
  representation strongly and consistently: 10/10 seeds at every low-SIGReg
  cell, including the official 10-seed set.
- It does **not** show that tuning beats the official SIGReg setting in absolute
  probe MSE. It shows that the *relative* SADL effect is large when the demand
  term is weak and the baseline has more room to fall.
- The continuation result from Stage 1 remains weak (0.70%, 7/10, p = 0.119);
  this sweep did not test a tuned continuation, so the non-significant
  continuation should not be promoted to a positive result.
- Multiple comparisons are substantial; the best cell should be replicated in a
  fresh seed set before any publication claim. The official anchor is the only
  confirmatory configuration.

Code: `toy_sweep.py`, `run_toy_sweep.py`, `run_toy_refine.py`; the fixed official
SIGReg/CCM implementation is imported from `sadl-official`.
