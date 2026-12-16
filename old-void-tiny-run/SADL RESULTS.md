# SADL preliminary results — December 15, 2026

## Result
Ten paired seeds per comparison; 31,688-parameter visual JEPA. Lower frozen-probe mean squared error (MSE) is better.

| Comparison | Baseline MSE | +SADL MSE | Relative reduction | Paired mean gain [95% t interval] |
|---|---:|---:|---:|---:|
| Scratch, one epoch | 0.249758 | 0.222661 | 10.85% | 0.02710 [0.01729, 0.03690] |
| Continued from our own untreated checkpoint | 0.250896 | 0.224702 | 10.44% | 0.02619 [0.01304, 0.03935] |

10/10 seeds improved in each comparison. Two-sided exact paired sign-flip p = 0.001953125 per comparison, conditional on the test's sign-exchangeability assumption. The trials share the same architecture and synthetic data generator and are not independent replications. Only scratch's frozen-probe MSE was the primary prospective outcome; continuation is supportive. These are single-benchmark results, not field performance or expected deployment gains.

In both comparisons, sample-varying encoder energy increased and effective rank fell: scratch rank 8.44 to 5.34 and energy 1.20% to 36.06%; continuation rank 7.92 to 3.94 and energy 1.28% to 26.17%. More variation did not mean more occupied dimensions. Latent MSE is descriptive only because the learned target space changes by arm. This result does not reproduce Sun et al.'s effective-rank result or test the separate December announcement.

## Method and provenance
- Locally generated ten actual FP32 initialization files on Hayven's Windows laptop (Intel Core 5 120U) in Belfast, Maine. On the runner, reconstructed bytes matched all ten laptop SHA-256 digests before training. See init/manifest.json.
- Training and evaluation: RunPod US-MD-1, two vCPUs on AMD EPYC 7702P, PyTorch 2.15.0+cpu. The initialization was in Maine; training was not. The temporary pod was stopped and removed after log capture.
- Separate RNG seeds for train, probe fit and holdout. Generated 32×32 moving disk/square clips; predicted future embeddings. Compared a frozen linear ridge probe on held-out position and velocity. 2,048 training clips per arm, 64 optimizer steps, batch size 32. The baseline retained the same endpoint variance/covariance regularizer. Only the treatment added the detached-demand, one-sided supply penalty with weight 0.01.
- Continuation used a newly generated, untreated checkpoint for each seed; its encoder, projector, predictor, batch-norm buffers and AdamW state were cloned across arms before 64 matched continuation updates. It was not an externally acquired or demonstrably collapsed checkpoint. No external checkpoint test is included in these results.
- Initial code and detailed prospective protocol are alongside this file. The raw RunPod log contains per-seed metrics. Report only the first completed run; RunPod started its default restart before the pod was stopped.

## What would warrant a paper
Use a public non-synthetic test and branch a verified untreated pretrained checkpoint with matched training and evaluation. [Sun et al.](https://arxiv.org/abs/2611.21596v1) and the [official SADL code](https://github.com/zju3dv/SADL) are the comparison references. [Original LeWorldModel PushT](https://huggingface.co/quentinll/lewm-pusht) is a candidate for the external test; the later [SADL checkpoint export](https://huggingface.co/DavidSunok/SADL) is useful for artifact reproduction but should not be relabeled as untreated. No arXiv, website or X publication yet.