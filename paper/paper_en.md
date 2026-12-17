[[ABSTRACT]]
SADL (Sun et al., 2026a) argues that a well-regularized projector can hide a collapsed encoder, and that the fix is to constrain the encoder when the differences it can supply fall short of the differences the projected representation demands. We test the joint four-task, one-epoch gain on LeWorldModel (LeWM) and INTACT from scratch with the released code and data, three training seeds, twelve cells and 48 task evaluations. The release differs from the paper's reported configuration: 256 vs 1,024 clips per joint batch, 22,782 vs 5,695 optimizer updates, SIGReg weight 0.015 vs 0.03, shared vs task-specific predictor and actor, and a two-layer vs six-block predictor. We test the released configuration and document these differences. LeWM replicates: macro success rises from 54.17% to 72.22% (+18.06 percentage points; exact McNemar p = 1.21e-9 over 360 paired episodes; all three seeds positive). INTACT does not: its baseline is already 92.50%, SADL reaches 93.33% (+0.83 pp; p = 0.728), and both sit near the published final 94.8%; the like-for-like published SIGReg rows are 28.2% to 95.6% for INTACT and 37.2% to 63.0% for LeWM. The release's fourfold update budget is a leading candidate for the strong INTACT baseline. Episodes are clustered in three seeds, and a seed-level sign-flip test on LeWM gives p = 0.25, so seed-level significance is not established. Training diagnostics show the bridge active and capacity improving in both models, with planning gains only for LeWM. The four-task initial-training claim is therefore supported directionally for LeWM under the released-code configuration, while INTACT is a ceiling result and the paper's reported configuration remains untested.

[[KEYWORDS]]
SADL; joint-embedding predictive architectures; representation collapse; world models; LeWM; INTACT; replication; exact McNemar; seed-level inference.

## 1. Introduction

Joint-embedding predictive architectures (JEPAs) learn a world model by predicting in a learned latent space rather than reconstructing pixels (LeCun, 2022; Assran et al., 2023). The promise is compact, action-relevant representations that support planning. The central failure mode is representation collapse: the encoder can map different inputs to nearly the same vector, the predictor becomes easy, and the latent loses the differences that control requires. A large family of methods fights this failure with negative pairs, moving targets, variance and covariance penalties, or distribution matching (Chen et al., 2020; Grill et al., 2020; Zbontar et al., 2021; Bardes et al., 2022). SADL (Sun et al., 2026a) adds a different diagnosis: the endpoint regularizer can be satisfied while the encoder upstream of it remains collapsed.

The SADL argument is geometric. Let h be an encoder representation and z a projected latent. A batch-normalized projector can remove a component shared by all inputs, so a demand regularizer on z can look healthy while the sample differences in h are tiny. SADL measures the canonical capacity of the channel from h to z and compares its supply with a target derived from the output regularizer. When supply is below demand, a bridge term is applied to the encoder; when supply is sufficient, the bridge is inactive. The method introduces no new trainable parameters and one weight, the bridge strength. On jointly trained four-task LeWM and INTACT models, the paper reports that after one epoch SADL raises LeWM from 23.8-47.7% to 62.8-75.3% and INTACT from 28.2-54.4% to 95.4-95.6% mean control success, with a collapse rate over ten seeds falling from 50% to 0% (Sun et al., 2026a). The published four-task final table reports 94.8% for INTACT Direct and 66.3% for LeWM CEM.

Those numbers are a strong claim about training dynamics, not a claim about a new planner. They also sit at a specific point in the literature. LeWM (Maes et al., 2026) trains a JEPA from pixels with two losses, next-embedding prediction and the sketched isotropic Gaussian regularizer (SIGReg) of LeJEPA (Balestriero & LeCun, 2025). INTACT (Sun et al., 2026b) adds a shared intent-to-action operator, so that local transition intents and terminal-goal intents train the same action model and planning can be search-free. SADL keeps both objectives and changes only where the regularizer acts: it adds a bridge on the encoder when the projected output asks for more than the encoder supplies. A replication has to preserve the joint four-task setting, the one-epoch budget, the model families and the evaluation planners. It also has to say which configuration it is testing. The SADL paper and the released code do not agree on every protocol detail: the paper reports a 1,024-clip joint batch, 5,695 optimizer updates per epoch and a SIGReg weight of 0.03, with task-specific predictor and control modules, task-local capacity statistics and a six-block predictor, while the release defaults to a 256-clip batch, 22,782 updates, a SIGReg weight of 0.015, shared predictor and actor modules, global capacity statistics and a two-layer predictor (Sun et al., 2026a, Appendices B.5 and C.1; release at commit dc19e236). A single-task PushT run, a continuation from an old checkpoint, or a tuned toy model does not test the headline; neither does a run that silently mixes the two configurations.

We ran the joint four-task experiment from scratch: twelve cells (INTACT and LeWM, baseline and SADL, seeds 3072, 3073 and 3074), one epoch of the released code or 22,782 optimizer steps per cell, the official four-task data, the released losses and weights, and 30 control episodes per task for each of three evaluation seeds. We did not warm-start from old checkpoints, tune the SADL weight, or choose seeds after seeing results. The run follows the released defaults: 256 clips per global batch, 22,782 updates, SIGReg weight 0.015, shared predictor and actor, global capacity statistics and a two-layer predictor. The paper's reported configuration is different: 1,024 clips, 5,695 updates, SIGReg weight 0.03, task-specific predictor and control modules, task-local capacity statistics and a six-block predictor. The two step counts expose the model to about 5.83 million windows; the release performs about four times as many optimizer updates. The run used one A40 per cell with the released portable path, because the paper reports four GPUs and single-node A40 capacity was what we had. These deviations are explicit and matter for interpretation.

The result is narrower than either a confirmation or a refutation. LeWM shows the predicted pattern: its baseline is weak at 54.17%, SADL reaches 72.22%, every seed moves in the positive direction, all four task rates improve, and three of the four paired tests are below 0.001 at the episode level. INTACT does not show the predicted pattern: its baseline is already 92.50%, far above the like-for-like published SIGReg baseline of 28.2% and close to the published final result; SADL reaches 93.33% and the difference is not distinguishable from noise. The LeWM result supports the SADL mechanism at the level reported in the original paper, with the qualification that its baseline is also higher than the like-for-like 37.2% and the SADL endpoint is 72.22% rather than 63.0%. The INTACT result is not a test of SADL under the paper's configuration, because the baseline is not the published baseline and the released protocol differs from the paper's on the step budget and endpoint weight. We also show that the seed-level evidence for LeWM is weaker than the episode-level p-value suggests: with only three seeds, the smallest attainable two-sided sign-flip p is 0.25, and all three seeds are positive. The honest summary is: the four-task gain replicates for LeWM under the released-code configuration, the INTACT baseline does not reproduce, and the seed-level inference is limited.

This paper makes six contributions.

1. It provides a completed, from-scratch, joint four-task replication of the SADL epoch-1 headline under the released-code configuration, with all twelve baseline and SADL cells, three training seeds, and 48 task evaluations at 30 episodes per task. All data, code, evals and weight hashes are archived.
2. It separates model families and finds a strong asymmetry. LeWM's weak baseline moves by +18.06 pp; INTACT's baseline is already strong and moves by +0.83 pp. This is evidence for a boundary condition, not a uniform effect.
3. It reports the training-side diagnostics. SADL reduces the capacity gap and raises canonical capacity in both models, and the bridge is active. Planning gains appear only where the baseline leaves headroom. Capacity health is therefore not sufficient for control gains, and the paper's mechanism and its control results should be reported separately.
4. It connects the result to earlier stages: a negative matched-continuation pilot on historical pre-SADL checkpoints, a single-task null, an exploratory TI-JEPA null, and a separate toy sweep. None of those tests the joint four-task headline; together they explain why the four-task run was necessary and why the present result is the one that speaks to the paper.
5. It documents a protocol mismatch between the SADL paper and the released code on batch size, optimizer updates, SIGReg weight, predictor and actor sharing, predictor depth and capacity scope. The fourfold update budget is a leading candidate for the strong INTACT baseline. This is a release-code replication, not an exact reproduction of the paper's reported configuration.
6. It makes the statistical limits explicit: episode-level exact McNemar tests, Wilson intervals, per-seed differences, seed-level sign-flip and cluster-bootstrap sensitivity checks, and the multiple-comparison status of the four task tests. The episode-level p-value is not a substitute for seed-level replication.

## 2. Background and related work

### 2.1 JEPA, world models, and the four-task testbed

A JEPA has three learned pieces: an encoder that maps observations to a latent, a predictor that predicts a future latent conditioned on actions and history, and a target representation used to define the prediction loss (LeCun, 2022; Assran et al., 2023). I-JEPA (Assran et al., 2023) applies this idea to images with masked latent prediction and no pixel decoder. V-JEPA (Bardes et al., 2024) extends the approach to video, and V-JEPA 2 (Assran et al., 2025) adds action-conditioned training and planning. The common lesson is that the predictor is only as useful as the latent differences it is asked to predict: if the representation loses sample variation, the loss can fall while planning remains poor.

LeWM (Maes et al., 2026) is a lean, end-to-end JEPA trained from raw pixels. It uses a next-embedding prediction loss and a single regularizer, SIGReg, that encourages the latent distribution to be isotropic Gaussian. The paper emphasizes stability without an EMA target, a pretrained encoder, or a multi-term recipe, and reports about 15M parameters trainable on one GPU. INTACT (Sun et al., 2026b) keeps the latent prediction model but adds an action operator trained on two kinds of attached intents: a physically grounded local transition intent and a terminal-goal intent. In Direct mode, the operator maps a goal to an action plan without search; optional local verification raises success further. The shared four-task testbed is PushT, Cube, Reacher and TwoRoom, with PushT using a Direct or Guarded A planner for INTACT and CEM for LeWM. Four tasks make the experiment a joint-training test; single-task PushT is a different experiment and does not test the headline.

### 2.2 Collapse, regularizers, and the projector blind spot

Self-supervised learning has a long history of collapse prevention. Contrastive methods use negative pairs and large batches (Chen et al., 2020). BYOL uses a predictor and a moving target (Grill et al., 2020). Barlow Twins reduces redundancy between feature dimensions (Zbontar et al., 2021). VICReg penalizes variance, invariance and covariance terms (Bardes et al., 2022). These methods place most of their constraints on the projected representation or on the predicted target. The projector is usually batch-normalized or otherwise standardized, which makes the output distribution look well conditioned even when the encoder is not.

SADL's diagnosis (Sun et al., 2026a) is that this creates a blind spot. If a component is shared by all inputs, a batch-normalized projector removes it; moving the encoder along that shared direction leaves z unchanged. A regularizer on z sees a healthy marginal, and the task loss sees the projected target, so neither produces a gradient that restores sample-specific variation in h. SADL measures the channel from h to z, not only the marginal of z, and adds a bridge when the encoder cannot supply the requested differences. This is a supply-side correction to a demand-side objective. The paper argues that the correction is only needed when supply is short, so it should be inactive in a healthy model, and that it requires no architectural change.

### 2.3 Distribution matching and SIGReg

SIGReg is the output regularizer used by LeWM and by the SADL experiments (Maes et al., 2026; Sun et al., 2026a; Balestriero & LeCun, 2025). It is a sketched homogeneity test. Draw J random unit directions u_j, project each latent z_i to s_ij = <u_j, z_i>, and compare the empirical characteristic function of each projection with the standard normal characteristic function. If every one-dimensional projection is Gaussian, the distribution is Gaussian by the Cramér-Wold theorem. The test uses a finite grid of frequencies and an Epps-Pulley-type statistic (Epps & Pulley, 1983), a characteristic-function goodness-of-fit test that requires no density estimate. Related distribution-matching objectives include maximum mean discrepancy (Gretton et al., 2012), which also compares characteristic functions through a kernel, and the LeJEPA theory that motivates SIGReg (Balestriero & LeCun, 2025). The empirical statistic is cheap, differentiable, and invariant to orthogonal rotations of the latent; it is not a full normality test and its random projections add Monte Carlo variance.

### 2.4 Canonical correlation, capacity, and free energy

SADL's supply measure descends from canonical correlation analysis (CCA) (Hotelling, 1936; Hardoon et al., 2004). CCA finds linear projections of two random vectors that maximize correlation; ridge CCA adds a penalty to the covariance estimates (Hoerl & Kennard, 1970), which stabilizes the whitening and makes the measure usable on finite batches. SADL's particular form is a finite-signal-to-noise log-determinant capacity: it whitens h and z, forms the cross-covariance, computes the canonical correlations, and evaluates a normalized log-determinant at a fixed SNR of 9.0. This is a second-order proxy for how much of the encoder's variation can be transmitted to the projected latent, not a Shannon mutual information for the nonlinear network. The information bottleneck (Tishby et al., 1999) is the broader conceptual relative: a representation should keep information relevant to the task while discarding irrelevant variation. SADL's bridge compares a demand from the output regularizer with a supply from the encoder channel; the name "free energy" refers to the log-partition gap between demand and supply, not to a thermodynamic system.

### 2.5 Replication, seeds, and statistics in deep learning

Replication is not a single event. A result can reproduce in direction but not in magnitude, reproduce for one model family and not another, or depend on an unstated implementation choice. Psychology's large-scale replication work showed how much effect sizes can shrink under pre-registration and independent execution (Open Science Collaboration, 2015), and the wider literature on researcher degrees of freedom explains why small analytical choices can create apparent significance (Simmons et al., 2011). Pre-registration and reproducibility programs in machine learning make the same point from the engineering side: the protocol, the code version and the evaluation budget are part of the claim (Nosek et al., 2018; Pineau et al., 2021; Raff, 2019). Deep reinforcement learning has a parallel literature on seed variance and evaluation noise: results can change with the number of seeds, the evaluation budget, and the choice of aggregate (Henderson et al., 2018; Colas et al., 2019; Agarwal et al., 2021). For JEPA evaluation, the relevant units are nested: episodes are nested in evaluation seeds, evaluation seeds are nested in training seeds, and tasks are a fixed set of four. Treating all episodes as independent inflates precision. Exact McNemar tests (McNemar, 1947) and Wilson intervals (Wilson, 1927) are useful for describing paired episode-level outcomes, but they do not remove the clustering. Seed-level sign-flip tests and cluster bootstrap are honest sensitivity checks when the number of training seeds is small; with three seeds the attainable resolution is limited.

### 2.6 The gap this paper fills

The SADL paper reports several experiments: single-task and four-task LeWM and INTACT training, rescue from collapsed checkpoints, ImageNet-100 and image-classification results. The headline that is most often repeated is the four-task epoch-1 gain. No independent from-scratch four-task replication with the released code, official data, official weights and the same three seeds was available at the time of writing. Earlier stages of this project tested the wrong unit: a matched continuation from historical INTACT and LeWM checkpoints, single-task PushT cells, and a toy model with a different architecture and data. None of those can confirm or refute the joint four-task, one-epoch claim. The present study closes that specific gap for the released-code configuration. It is not a replication of the full paper, it is not an exact reproduction of the paper's reported training configuration, and it does not test SADL on ImageNet or on the rescue protocol.

## 3. The SADL objective: algebra, calculus and statistics

### 3.1 Notation and model family

For a window of T frames, let x_t be the image at time t and a_t the action. The encoder f_theta maps x_t to a representation h_t in R^{d_h}; the projector p_psi maps h_t to a latent z_t in R^{d_z}. The predictor g_phi maps a context of latents and actions to a next-latent estimate z_hat_{t+1}. We write H for the matrix of encoder readouts with N = B T rows and d_h columns, and Z for the matrix of projected latents with N rows and d_z columns. In the released code the same predictor and actor are shared across tasks; the paper's Appendix C.1 describes task-specific predictor and control modules. The four-task models use an 8-frame window, a frame skip of 5, a 224-pixel image, a 192-dimensional latent, a ViT-tiny encoder, a two-layer shared Transformer core and 8,990,716 parameters; the paper's training table lists a six-block predictor. The released configuration trains for one epoch, which is 22,782 optimizer steps at a global batch of 256; the paper reports 5,695 updates at 1,024 clips. We follow the released configuration and flag the difference here and in Section 6.

### 3.2 Task losses

The latent prediction loss is the mean squared error between the predicted and observed next latent. With a batch of B windows and T-1 transitions per window,

$$L_pred = (1 / (B (T - 1))) * sum_{b=1}^{B} sum_{t=1}^{T-1} || z_hat_{b,t+1} - z_{b,t+1} ||_2^2.$$

For INTACT, the model also contains an intent actor A_phi that receives the current latent, an intent, and the previous action, and outputs a Gaussian mean mu and log standard deviation log sigma for each action dimension. Two intents are constructed from the latent sequence. The local intent is the one-step latent difference u_t = z_{t+1} - z_t. The goal intent is the displacement from the current latent to the terminal latent, g_t = stopgrad(z_T) - z_t, where stopgrad blocks the gradient through the target. The same actor is applied to both. For an action target a_t with dimension d_a and a mask over valid dimensions, the Gaussian negative log-likelihood is

$$L_NLL = (1 / d_a) * sum_{j=1}^{d_a} (1/2) * [ (a_j - mu_j)^2 * exp(-2 log sigma_j) + 2 log sigma_j ].$$

The local and goal losses are the means of this expression over the valid dimensions and batch. The INTACT task loss is

$$L_task = L_pred + 0.1 * L_local + 0.05 * L_goal.$$

The LeWM task loss omits the actor terms: L_task = L_pred. The weights 0.1 and 0.05 are the official INTACT defaults; the baseline and SADL arms use the same task losses. The Gaussian NLL has the standard derivatives

$$dL_NLL / d mu_j = (mu_j - a_j) * exp(-2 log sigma_j),$$

$$dL_NLL / d(log sigma_j) = (a_j - mu_j)^2 * exp(-2 log sigma_j) - 1.$$

The first pulls the mean toward the target in inverse proportion to the predicted variance; the second increases the predicted variance when the squared error is larger than the current variance and decreases it otherwise. The actor is trained through these derivatives and the chain rule, with the target and goal representation treated as constants where the code detaches them.

The predictor receives a residual option in the code; the official INTACT configuration disables it, and we keep the official settings. The action encoder is shared, and the previous-action context is part of the INTACT history. The exact matrix layout and masking are in the public code; the equations above are the objective, not a reimplementation.

### 3.3 SIGReg as a characteristic-function test

Let Z be the T by B by d_z tensor of projected latents in the regularizer's batch-second layout; the encoder matrix H is B by T by d_h. SIGReg draws J = 1024 random unit vectors u_j in R^{d_z}, with u_j = g_j / ||g_j||_2 and g_j ~ Normal(0, I). It projects each latent z_{t,b} to s_{t,b,j} = <u_j, z_{t,b}>. For a grid t_k = 3 (k - 1) / (K - 1), k = 1, ..., K with K = 17, the standard normal characteristic function is phi(t) = exp(-t^2 / 2). The empirical characteristic function of projection j at frame t, over the B windows, is

$$phi_hat_{t,j}(t_k) = (1/B) * sum_{b=1}^{B} [ cos(t_k s_{t,b,j}) + i sin(t_k s_{t,b,j}) ].$$

The real and imaginary errors at frequency t_k are

$$e_{t,j}(t_k) = ( Re phi_hat_{t,j}(t_k) - phi(t_k) )^2 + ( Im phi_hat_{t,j}(t_k) )^2.$$

The Epps-Pulley-type statistic used in the code is

$$D(Z) = T_SIG(Z) = (B/(T J)) * sum_{t=1}^{T} sum_{j=1}^{J} sum_{k=1}^{K} w_k * e_{t,j}(t_k),$$

with quadrature weights w_k = Delta t * exp(-t_k^2 / 2), where Delta t = 3 / (K - 1) = 0.1875, and the endpoints are half-weighted in the trapezoid rule, so the weights correspond to 2 times the trapezoid approximation of the integral over [-3, 3]. The window exp(-t^2 / 2) suppresses high frequencies; the factor B appears because the code multiplies by the number of windows in the per-frame batch. At each frame, the empirical characteristic function is computed over the B windows, not over all B T samples. This is the released implementation: x_{t,b,j,k} = (Z u_j)_{t,b} t_k, error = (mean over b of cos - phi)^2 + (mean over b of sin)^2, then error is multiplied by the weights and by B, and averaged over frames T and projections J. The target is the standard normal for every projection, so the loss encourages an isotropic standard Gaussian in z. The test is a one-dimensional goodness-of-fit test repeated over random directions. It is invariant to orthogonal rotations, but not to arbitrary rescaling; the ridge and normalization choices in the bridge set the scale. SIGReg does not standardize each coordinate before the test, so it encourages zero mean and unit variance as well as Gaussian shape and decorrelation.

The zero-input reference has a closed form. At Z = 0, the empirical characteristic function is 1 + 0i at every frequency, so e_{t,j}(t_k) = (1 - phi(t_k))^2. Therefore

$$D_0 = D(0) = B * sum_{k=1}^{K} w_k * (1 - phi(t_k))^2.$$

For B = 256 and the released quadrature, D_0 = 102.924180411306. The recorded Stage 4 SIGReg values are around 1.0, so D / D_0 is near 0.01 and the demand term 1 - D / D_0 is near 0.99. The D_0 reference is therefore not a near-boundary value in this run; it is a shape-matched calibration of the output scale.

The gradient through the statistic is the ordinary chain rule. For a projection value s_{t,b,j},

$$d e_{t,j}(t_k) / d s_{t,b,j} = (2/B) * [ (Re phi_hat_{t,j} - phi) * (-sin(t_k s_{t,b,j})) + (Im phi_hat_{t,j}) * cos(t_k s_{t,b,j}) ] * t_k.$$

The empirical characteristic function is differentiable in s_{t,b,j}; the random directions are sampled once per regularizer call and are not optimized. The direction average is a Monte Carlo sketch of the Cramér-Wold principle, not a maximum over directions. The Monte Carlo variance from J projections decreases with J, but adds a nonsmooth component to the training signal; the official implementation uses a fixed seed offset per step so that logical groups share directions. SIGReg is applied to z only; the bridge is applied to the encoder side. A Gaussian target is a choice, not a theorem about world models: it is a tractable distribution with an isotropic covariance, and the paper's experiments vary the demand regularizer. The published epoch-1 ranges are over different demand regularizers; our run uses the official Gaussian SIGReg.

### 3.4 Canonical capacity matching

The bridge compares the variation the output demands with the variation the encoder can supply. Let H be the centered encoder matrix and Z the centered projected matrix, both with N rows. Define the population covariances

$$Sigma_h = H^T H / N,  Sigma_z = Z^T Z / N,  Sigma_hz = H^T Z / N.$$

The scales s_h = tr(Sigma_h) / d_h and s_z = tr(Sigma_z) / d_z set a relative ridge. With rho = 1e-3, form

$$Sigma_h^rho = Sigma_h + rho s_h I,  Sigma_z^rho = Sigma_z + rho s_z I,$$

and the Cholesky factors L_h = chol(Sigma_h^rho), L_z = chol(Sigma_z^rho). The whitened cross-covariance and its canonical correlations are

$$R = L_h^{-1} Sigma_hz L_z^{-T},  sigma_i = singular values of R,  lambda_i = sigma_i^2.$$

The code computes R by two triangular solves and then evaluates a Gram matrix, R R^T or R^T R, depending on which dimension is smaller. Let r = min(d_h, d_z), and let gamma = 9.0 be the finite SNR. The canonical capacity retained by the h-to-z channel is

$$C_hz = (1 / (r log(1 + gamma))) * log det(I_r + gamma R R^T).$$

Equivalently, in terms of the squared canonical correlations, C_hz = (1 / (r log(1 + gamma))) * sum_{i=1}^{r} log(1 + gamma lambda_i). The factor log(1 + gamma) is the maximum per-mode capacity at this SNR, so C_hz lies in [0, 1]; a perfect rank-r channel approaches 1 as rho goes to 0, and complete collapse approaches 0. This is a finite-SNR proxy, not a Shannon capacity of the nonlinear channel. The code comments make the same point.

The bridge also needs a marginal measure and an excitation measure. The marginal capacity normalizes the covariance by its mean diagonal, and is used by some modes of the code; our mode uses the excitation form. The relative excitation capacity is

$$C_exc(X) = (1 / (d log(1 + gamma))) * log det(I_d + gamma * Sigma_X / E||X||^2),$$

where E||X||^2 is the mean squared feature norm, Sigma_X is the population covariance, and d is the feature dimension. The matrix Sigma_X / E||X||^2 has mean eigenvalue equal to the fraction of feature energy that is centered variation. A shared mean consumes energy without contributing sample differences, so this normalization detects a mean-dominated collapse that a pure covariance penalty can miss. The same formula is applied to H, giving C_in, and to Z, giving C_exc(Z).

The demand is derived from the output regularizer. Let D(Z) be the SIGReg statistic, and let D_0 = D(Z = 0) be the complete-collapse reference for the same batch shape. Define the detached ratio f = D(Z) / D_0, the external demand d = max(0, 1 - f), and the attainable demand a = C_exc(Z), both detached. The target health is the geometric mixture

$$tau = d^{1 - alpha} * a^{alpha},  alpha = 0.5.$$

The bridge supply is the weaker of the encoder excitation and the h-to-z channel,

$$C_cut = min(C_in, C_hz).$$

The bridge gap and loss are

$$g = max(0, log((tau + eps) / (C_cut + eps))),  L_bridge = g^2,$$

with eps = 1e-6. The full objective is

$$L = L_task + lambda_SIG * D(Z) + lambda_SADL * L_bridge,$$

with lambda_SIG = 0.015 and lambda_SADL = 0.01. The baseline arms set lambda_SADL = 0 and use the same SIGReg weight. The official code's mode is named reference_excitation_free_energy; the "free energy" language refers to the log-capacity gap, and the mode is one of several variants in the repository. Our run does not change the mode or the weights.

The bridge is one-sided. If C_cut is at least tau, g = 0 and the bridge contributes no loss and no gradient. If supply is short, g is positive; the gradient with respect to the supply is

$$dL_bridge / dC_cut = -2 g / (C_cut + eps)$$

inside the active region, and the gradient with respect to the target (which is detached in the code) would be 2 g / (tau + eps). The target is built from a detached output and a detached excitation capacity, so it is a moving target rather than a direct anti-collapse loss on z. The encoder receives gradients through C_in and through C_hz; the projected latent z is detached in the capacity computation, so the bridge does not directly reshape the projector output. This stop-gradient routing is the key algebraic difference from adding another regularizer to z. The channel capacity is differentiable through the whitening and the log-determinant. For a scalar gamma and a matrix R, the matrix calculus identities are

$$d log det(I + gamma R R^T) / dR = 2 gamma (I + gamma R R^T)^{-1} R,$$

and the chain rule through L_h and L_z gives the encoder gradient. The code relies on automatic differentiation; the identity is a check on the direction, not a hand-coded update. The ridge rho keeps Sigma_h^rho and Sigma_z^rho positive definite; without it the Cholesky factors can fail on a small batch. The canonical correlations are the singular values of the whitened cross-covariance. The log-determinant is concave in the eigenvalues, so the capacity rewards spreading the canonical spectrum rather than a single dominant mode. The trace normalization in C_exc makes the measure sensitive to a shared mean, which is the failure mode SADL is designed to catch.

### 3.5 Optimization

All cells use AdamW with learning rate 5e-4, weight decay 1e-3, a cosine schedule with 1% warmup, gradient clipping at norm 1.0, and bf16 mixed precision. If theta is the parameter vector, the AdamW update is

$$theta_{t+1} = theta_t - eta_t * ( m_hat_t / (sqrt(v_hat_t) + eps_opt) + lambda_w * theta_t ),$$

where m_hat_t and v_hat_t are bias-corrected first and second moment estimates, eta_t is the scheduled learning rate, and lambda_w is the weight decay. The cosine schedule lowers eta_t from its peak to zero over the 22,782 steps. The released code uses a global batch of 256 in every cell, a SIGReg weight of 0.015, a shared predictor and actor, global capacity statistics and a two-layer predictor. The paper's reported configuration uses 1,024 clips, 5,695 updates, a SIGReg weight of 0.03, task-specific predictor and control modules, task-local capacity statistics and a six-block predictor (Sun et al., 2026a, Appendices B.5 and C.1). The two step budgets correspond to about the same number of training windows (5,695 x 1,024 and 22,782 x 256 both round to 5.83 million), but the release performs about four times as many optimizer updates. Our cells follow the released defaults with one A40 instead of four GPUs, a per-GPU microbatch of 256 instead of 64 and the portable attention path instead of the FlashAttention-4 path. The A40 does not support FlashAttention-4, and we did not test numerical equivalence to it. With one GPU there is no cross-device batch-normalization synchronization. The run therefore has two layers of deviation: the paper-to-release differences, and our one-GPU and 30-episode deviations from the release. Both are part of the result.

### 3.6 Statistical terms and tests

The primary outcome is the macro success rate: the mean of the four task success rates. For task k, training seed s, evaluation seed e and episode i, let Y_{k,s,e,i} be 1 for success and 0 for failure. The task success rate is the mean over 3 training seeds, 3 evaluation seeds and 10 episodes, which is 90 episodes per task for each arm. The macro is the mean over the four tasks, which is 360 episodes per arm. The SADL minus baseline difference is reported in percentage points. The paired exact McNemar test uses the 360 matched episodes. Let b be the number of episodes where baseline succeeds and SADL fails, and c the number where baseline fails and SADL succeeds. Under the null of equal marginal success probabilities, b and c are binomial with n = b + c and probability 1/2. The exact two-sided p-value is

$$p = min(1, 2 * sum_{k=0}^{min(b,c)} C(b+c, k) * (1/2)^{b+c}).$$

Wilson intervals (Wilson, 1927) for a proportion p_hat with n trials are

$$[ (p_hat + z^2/(2n) +- z sqrt(p_hat(1-p_hat)/n + z^2/(4n^2))) / (1 + z^2/n) ],  z = 1.95996.$$

We report them descriptively for the 360-episode arms; they treat episodes as independent and therefore understate uncertainty from the three training seeds. The seed-level check uses the three paired macro differences. A two-sided sign-flip test enumerates all 2^3 sign assignments and computes the share with an absolute mean at least as large as the observed mean. The smallest attainable two-sided p with three seeds is 2/8 = 0.25; this is a resolution limit, not a failure of the test. We also compute a cluster bootstrap (Efron, 1979) that resamples the three training seeds with replacement and reports the 2.5th and 97.5th percentiles of the mean difference. With three clusters this interval is a sensitivity check, not a definitive confidence interval. The four task-level p-values are secondary; we do not apply a multiple-comparison correction, and we label them exploratory. The primary tests are the two model-level macro tests. The sample size is fixed by the three published seeds; a power analysis would be misleading at n = 3. The unit of replication is the training seed, not the episode. This distinction is central to how the results should be read.

## 4. Experimental protocol

### 4.1 Design and data

The design is a 2 x 2 x 3 factorial: model family (INTACT or LeWM), arm (baseline or SADL), and training seed (3072, 3073 or 3074), for twelve cells. Baseline sets the SADL bridge weight to 0 and keeps SIGReg at 0.015. SADL sets the bridge weight to 0.01 and keeps SIGReg at 0.015. The two arms use the same data order, the same initial distribution, the same optimizer and the same task losses. The only treatment is the bridge weight. Each cell trains for one released-code epoch on the joint four-task data: PushT, Cube, Reacher and TwoRoom. The data are the official HDF5 files; their sizes are 46.3 GB, 101.9 GB, 98.9 GB and 12.8 GB, for 243 GiB on disk. SHA-256 hashes for all four files match the Hugging Face LFS metadata; they are listed in Appendix A. The model has 8,990,716 parameters and one shared prediction model; task identity enters through the data and the shared action operator.

We follow the released code at commit dc19e236: world_size = 1, microbatch 256, global batch 256, 22,782 updates, SIGReg 0.015, a shared predictor and actor, global capacity statistics and a two-layer predictor. The paper reports 1,024 clips, 5,695 updates, SIGReg 0.03, task-specific predictor and control modules, task-local capacity statistics and a six-block predictor. The release and our run differ from the paper on all of these. Our cells also use one A40 each rather than four GPUs, so the data-parallel batch composition and cross-GPU batch-normalization synchronization differ. The frame count, frame skip, image size, latent width, encoder, loss weights, SADL weight, optimizer and cosine schedule follow the released defaults. The portable attention path is the released fallback for A40; it is slower than the FlashAttention-4 path, and we did not test numerical equivalence to the FlashAttention-4 path. All twelve cells completed and wrote COMPLETE.json, final weights and four task exports. Table A1 lists the cells; Table A3 lists the paper-to-release differences.

### 4.2 Evaluation

We evaluate every exported task head with the official evaluate.py and the official planners: Direct for INTACT, CEM for LeWM. Each task is evaluated at evaluation seeds 0, 1 and 42, with 10 episodes per seed, giving 30 episodes per task per training seed, 90 per task across the three training seeds, and 120 per model arm for each training seed. This is one tenth of the published 100 episodes per evaluation seed, or 30 per task instead of 300. The reduction was a pre-declared budget deviation; it lowers the precision of each task estimate and is one reason we report Wilson intervals and raw counts. The evaluation order, start states and goals are the official defaults. The four-task results in the paper's final table use the same planners. We did not use Guarded A, which is an optional INTACT planner, and we did not tune the CEM budget or the Direct planner. The metric is control success: the fraction of episodes that reach the goal. The macro is the unweighted mean of the four task success rates.

Cube and Reacher required one environment change. The image lacked libegl1, and EGL hung on those tasks; importing MuJoCo was not enough. We installed libegl1 and ran all 48 evaluations with MUJOCO_GL=osmesa. OSMesa is a software OpenGL renderer; it changed the renderer, not the model, data, planner or metric. We used OSMesa for all four tasks in the final pass so that the four tasks share one renderer. The 48 eval JSONs and 144 per-episode sidecars are archived. This renderer change is a deviation from the published environment and is recorded in Appendix A.

### 4.3 What was not tested

This is not a replication of the full SADL paper. We did not run the ten-seed collapse-rate experiment, the ImageNet-100 experiments, the image-classification experiments, the rescue experiment from collapsed checkpoints, the single-task cells, or Guarded A. We did not run the paper's reported four-task configuration (1,024 clips, 5,695 updates, SIGReg 0.03, task-specific predictor and control modules, task-local capacity statistics, six-block predictor, four GPUs, 300 evaluation episodes); we ran the released-code configuration with one A40 and 30 episodes per task. We did not run a four-task TI-JEPA model, because no official TI-JEPA four-task cell exists in the SADL repository and TI-JEPA is a different architecture; a TI-JEPA four-task adaptation would be exploratory and would not be a Sun et al. cell. We did not fold the toy sweep into this paper; it is a separate project with a different model, data and research question.

Earlier stages are reported in Section 5.6 for context only. The matched-continuation pilot used historical pre-SADL checkpoints and 128 optimizer steps; it is a test of an add-on, not of from-scratch training. The single-task study used PushT only and is a different cell. The TI-JEPA study used CartPole and a velocity probe. None of these is a substitute for the four-task run. The primary claim of this paper is limited to the four-task, one-epoch, from-scratch, released-code configuration with one A40 and 30 episodes per task.

### 4.4 Reproducibility and artifacts

The official code is at commit dc19e23622091251d84ce31cf69b6f8c9e5c493c. The Stage 4 matrix, protocol, run scripts, evaluation scripts, per-episode sidecars, logs and summary are kept in the replication repository and in the archived release. The full per-episode sidecars allow the paired tests to be recomputed without rerunning. The 12 weight sets are 35 MB each and are stored on a network volume; their SHA-256 hashes are listed. The four-task data are public in the SADL Hugging Face repository. The four-task evaluation data and the model weights are available from the author under the terms of the original release. Appendix A lists the hashes and the compute budget; Appendix B gives the statistical details.
