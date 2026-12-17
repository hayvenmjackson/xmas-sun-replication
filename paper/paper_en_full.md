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

SIGReg is the output regularizer used by LeWM and by the SADL experiments (Maes et al., 2026; Sun et al., 2026a; Balestriero & LeCun, 2025). It is a sketched homogeneity test. Draw J random unit directions u_j, project each latent z_i to s_ij = <u_j, z_i>, and compare the empirical characteristic function of each projection with the standard normal characteristic function. If every one-dimensional projection is Gaussian, the distribution is Gaussian by the CramÃ©r-Wold theorem. The test uses a finite grid of frequencies and an Epps-Pulley-type statistic (Epps & Pulley, 1983), a characteristic-function goodness-of-fit test that requires no density estimate. Related distribution-matching objectives include maximum mean discrepancy (Gretton et al., 2012), which also compares characteristic functions through a kernel, and the LeJEPA theory that motivates SIGReg (Balestriero & LeCun, 2025). The empirical statistic is cheap, differentiable, and invariant to orthogonal rotations of the latent; it is not a full normality test and its random projections add Monte Carlo variance.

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

The empirical characteristic function is differentiable in s_{t,b,j}; the random directions are sampled once per regularizer call and are not optimized. The direction average is a Monte Carlo sketch of the CramÃ©r-Wold principle, not a maximum over directions. The Monte Carlo variance from J projections decreases with J, but adds a nonsmooth component to the training signal; the official implementation uses a fixed seed offset per step so that logical groups share directions. SIGReg is applied to z only; the bridge is applied to the encoder side. A Gaussian target is a choice, not a theorem about world models: it is a tractable distribution with an isotropic covariance, and the paper's experiments vary the demand regularizer. The published epoch-1 ranges are over different demand regularizers; our run uses the official Gaussian SIGReg.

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

## 5. Results

### 5.1 The headline: LeWM replicates, INTACT does not

Table 1 gives the primary result. LeWM moves from 54.17% to 72.22% macro success, a gain of 18.06 percentage points. The count rises from 195 to 260 successes out of 360 episodes; 91 episodes are SADL-only and 26 are baseline-only, so the exact McNemar p-value is 1.21e-9. INTACT moves from 92.50% to 93.33%, a gain of 0.83 points; 18 episodes are SADL-only and 15 are baseline-only, so p = 0.728. The two models do not look like two samples from one effect. LeWM starts in the weak regime that SADL is designed to repair, and it improves. INTACT starts near the ceiling, and it does not.

[[TABLE:Table 1. Primary joint four-task result after one epoch. Macro is the mean of the four task success rates. Each arm has 360 evaluation episodes (4 tasks x 3 training seeds x 3 evaluation seeds x 10 episodes). The p-value is the two-sided exact McNemar test over matched episodes.]]
| Model | Baseline macro (%) | SADL macro (%) | Difference (pp) | Baseline-only / SADL-only | Exact McNemar p |
| INTACT | 92.50 | 93.33 | +0.83 | 15 / 18 | 0.728 |
| LeWM | 54.17 | 72.22 | +18.06 | 26 / 91 | 1.21e-9 |

Figure 1 shows the same result graphically. The left panel gives macro success and the three training-seed means; the right panel gives the four task rates. The open circles in the left panel are the seed-level values, not confidence intervals. They show that the LeWM mean is not carried by one outlier: the three seed differences are +2.50, +30.83 and +20.83 points, all positive. They also show that the INTACT mean hides a mixed pattern: the seed differences are 0.00, +8.33 and -5.83 points. A single average would obscure both facts.

[[FIGURE:fig1_en.png|Figure 1. Joint four-task control success. (a) Macro success for baseline and SADL arms, with open circles at the three training-seed means. (b) Per-task success; within each task, the first two bars are INTACT (baseline, SADL) and the last two are LeWM (baseline, SADL). Values are percentages. Table 2 gives the paired task-level tests.]]

### 5.2 Per-task results

Table 2 reports the task-level rates and paired tests. For LeWM, all four tasks improve: PushT 52.22 to 75.56 (+23.33 points), Cube 41.11 to 63.33 (+22.22), Reacher 43.33 to 53.33 (+10.00), and TwoRoom 80.00 to 96.67 (+16.67). Three of the four paired tests are small: PushT p = 0.00075, Cube p = 1.10e-5, TwoRoom p = 6.10e-5. Reacher is the exception: +10.00 points, but 17 baseline-only and 26 SADL-only episodes give p = 0.222. Reacher is the weakest task for both LeWM arms and the only one where the task-level evidence is not clearly separated from noise. This does not erase the macro result; it tempers the claim that every task improves significantly. The task-level tests are secondary and unadjusted.

For INTACT, the task rates are already high: PushT 85.56 to 88.89 (+3.33), Cube 100.00 to 100.00 (0.00), Reacher 85.56 to 84.44 (-1.11), and TwoRoom 98.89 to 100.00 (+1.11). None is significant: p = 0.581, 1.000, 1.000 and 1.000. Cube is at the ceiling in both arms. Reacher moves slightly in the wrong direction. TwoRoom moves by one episode. The INTACT macro difference is a weighted average of these small, mixed changes.

[[TABLE:Table 2. Per-task control success and paired exact McNemar tests. Each cell has 90 episodes per arm (3 training seeds x 3 evaluation seeds x 10 episodes). The p-values are two-sided and unadjusted.]]
| Model | Task | Baseline (%) | SADL (%) | Difference (pp) | Baseline-only / SADL-only | Exact McNemar p |
| INTACT | PushT | 85.56 | 88.89 | +3.33 | 5 / 8 | 0.581 |
| INTACT | Cube | 100.00 | 100.00 | 0.00 | 0 / 0 | 1.000 |
| INTACT | Reacher | 85.56 | 84.44 | -1.11 | 10 / 9 | 1.000 |
| INTACT | TwoRoom | 98.89 | 100.00 | +1.11 | 0 / 1 | 1.000 |
| LeWM | PushT | 52.22 | 75.56 | +23.33 | 8 / 29 | 0.00075 |
| LeWM | Cube | 41.11 | 63.33 | +22.22 | 1 / 21 | 1.10e-5 |
| LeWM | Reacher | 43.33 | 53.33 | +10.00 | 17 / 26 | 0.222 |
| LeWM | TwoRoom | 80.00 | 96.67 | +16.67 | 0 / 15 | 6.10e-5 |

### 5.3 Per-seed differences and seed-level checks

Table 3 gives the per-seed macro values. The LeWM seed 3072 baseline is 60.83% and SADL is 63.33%, a difference of +2.50 points; this is the smallest of the three. Seed 3073 moves from 50.83% to 81.67% (+30.83), and seed 3074 from 50.83% to 71.67% (+20.83). The direction is consistent, but the magnitude is not: the gain ranges from 2.5 to 30.8 points. A claim of a precise +18-point effect would overstate the precision.

For INTACT, seed 3072 is identical in both arms (93.33%), seed 3073 improves by 8.33 points, and seed 3074 drops by 5.83 points. The mean is +0.83. This is what a null looks like with three seeds and modest episode budgets: small signs in both directions. The per-seed means also show why the episode-level INTACT test is not evidence of a small positive effect. Two of three seeds are at or below 93.33%, and the highest INTACT baseline value (97.50% at seed 3074) is above the SADL values in that same seed.

The Wilson intervals in Table 1 are descriptive. The LeWM baseline arm has an episode-level Wilson interval of 49.00 to 59.24 and the SADL arm 67.38 to 76.60; the intervals do not overlap. The INTACT intervals are 89.31 to 94.79 and 90.27 to 95.48 and overlap heavily. These intervals treat 360 episodes as independent and therefore understate the uncertainty from training seeds. They are not the basis for our seed-level claim.

The seed-level check is less favorable than the episode-level p-value. With three seeds, a two-sided sign-flip test can return only p = 0.25, 0.50, 0.75 or 1.00. All three LeWM differences are positive, so the smallest attainable value is p = 0.25. For INTACT, the two-sided sign-flip p is 1.00. The cluster bootstrap, which resamples the three seeds with replacement, gives a 95% percentile interval of 2.50 to 30.83 points for LeWM and -5.83 to 8.33 for INTACT. These are sensitivity checks, not definitive intervals. The correct reading is that LeWM is directionally consistent at the seed level and that the study is underpowered for a seed-level significance claim. A confirmatory study should use more than three seeds; the original paper used three seeds for the headline table and ten for the collapse-rate experiment, and those are different levels of evidence.

[[TABLE:Table 3. Per-training-seed macro success and paired differences. Each value is a mean over four tasks and 30 evaluation episodes per task (120 episodes per seed).]]
| Model | Seed | Baseline macro (%) | SADL macro (%) | Difference (pp) |
| INTACT | 3072 | 93.33 | 93.33 | 0.00 |
| INTACT | 3073 | 86.67 | 95.00 | +8.33 |
| INTACT | 3074 | 97.50 | 91.67 | -5.83 |
| LeWM | 3072 | 60.83 | 63.33 | +2.50 |
| LeWM | 3073 | 50.83 | 81.67 | +30.83 |
| LeWM | 3074 | 50.83 | 71.67 | +20.83 |

### 5.4 Training-side diagnostics

Table 4 reports the final training diagnostics. In both model families, the SADL arm has a smaller capacity gap and a higher canonical capacity than the baseline. For INTACT, the capacity gap falls from 0.869 to 0.143 and canonical capacity rises from 0.491 to 0.649; SIGReg loss falls from 1.102 to 1.043 and task loss from -0.0352 to -0.0366. For LeWM, the gap falls from 0.891 to 0.166 and canonical capacity rises from 0.385 to 0.605; SIGReg loss falls from 1.266 to 1.072 and task loss from 0.00811 to 0.00752. The reported bridge-active diagnostic is 1.0 for the SADL arms. The baseline arms do not have a bridge weight; their bridge-active field is a diagnostic of the capacity gap, not a loss term.

The diagnostics establish that the treatment did something on the training objective. They do not establish that the change caused the planning difference. The training-side shift is similar in the two model families, while the planning shift is very different. INTACT's capacity gap improves by roughly the same amount as LeWM's, but its planning success is flat. LeWM's capacity gap and planning success both improve. This is consistent with a headroom story: the bridge repairs a representation problem in both models, but only the model with a weak baseline has room to turn that repair into better control. It is not proof of that story, because the diagnostics are a final snapshot, the two architectures differ in more than capacity, and the number of seeds is small. It does mean that "the bridge was active and capacity improved" cannot be presented as a planning result on its own.

[[TABLE:Table 4. Final training diagnostics, mean over the three training seeds. Capacity gap and canonical capacity are computed on h and z by the official CCM module. Task loss is the task objective; SIGReg loss is the output regularizer. The baseline bridge-active value is diagnostic only, because the baseline bridge weight is zero.]]
| Model | Arm | Task loss | SIGReg loss | Capacity gap | Canonical capacity | Bridge active |
| INTACT | Baseline | -0.0352 | 1.102 | 0.869 | 0.491 | diagnostic |
| INTACT | SADL | -0.0366 | 1.043 | 0.143 | 0.649 | 1.0 |
| LeWM | Baseline | 0.00811 | 1.266 | 0.891 | 0.385 | diagnostic |
| LeWM | SADL | 0.00752 | 1.072 | 0.166 | 0.605 | 1.0 |

### 5.5 Comparison with the published numbers

Table 5 compares the paper's like-for-like SIGReg row, the range across demand regularizers, our released-code results and the published final four-task table. The LeWM baseline is higher than both the like-for-like published SIGReg baseline (54.17% against 37.2 Â± 8.3) and the published range across demand regularizers (23.8-47.7%). Our SADL endpoint of 72.22% is above the like-for-like published SIGReg endpoint of 63.0 Â± 1.3 and inside the published range (62.8-75.3%). The gain is in the right direction and the endpoint is in the published band; the baseline is not the published weak baseline. A cautious reading is "LeWM replicates the qualitative and magnitude pattern under the released-code configuration, with a stronger baseline than the paper." A stronger claim would require a baseline that matches the paper's weak starting point.

The INTACT pattern is different. Our baseline is 92.50%, far above the like-for-like published SIGReg baseline of 28.2 Â± 6.4 and the range of 28.2-54.4%, and close to the published final result of 94.8%. Our SADL result is 93.33%, below the like-for-like SIGReg endpoint of 95.6 Â± 0.2, below the range of 95.4-95.6 and below the published final 94.8% by 1.5 points. The fact that our baseline almost reaches the published final number is the central obstacle to interpreting the INTACT null.

The largest documented difference between the paper and the release is the optimizer-step budget. The paper reports 5,695 updates at 1,024 clips; the release and our run use 22,782 updates at 256 clips. The two settings expose the model to about 5.83 million windows, but the release performs about four times as many optimizer updates. Other documented differences are the SIGReg weight (0.03 in the paper, 0.015 in the release), shared versus task-specific predictor and actor, two-layer versus six-block predictor, global versus task-local capacity statistics, one A40 versus four GPUs, the portable versus Flash attention path, and 30 versus 300 evaluation episodes. We cannot isolate which of these produces the strong INTACT baseline; the fourfold update budget is the leading single candidate, and the paper-release mismatch is itself a finding. The INTACT arm is therefore a ceiling result for the released-code configuration, not a test of the paper's reported configuration.

[[TABLE:Table 5. Published and observed four-task results. The published SIGReg columns are the like-for-like Gaussian SIGReg row of the paper's joint table; the README ranges across demand regularizers are 28.2-54.4 (INTACT baseline), 95.4-95.6 (INTACT SADL), 23.8-47.7 (LeWM baseline) and 62.8-75.3 (LeWM SADL). Our values use the released-code defaults and 30 episodes per task. The published final columns are the paper's four-task final table.]]
| Model | Published SIGReg baseline | Published SIGReg SADL | Our baseline | Our SADL | Published final 4T |
| INTACT | 28.2 Â± 6.4 | 95.6 Â± 0.2 | 92.50 | 93.33 | 94.8 |
| LeWM | 37.2 Â± 8.3 | 63.0 Â± 1.3 | 54.17 | 72.22 | 66.3 |

### 5.6 Earlier stages and exploratory evidence

Table 6 collects the earlier tests. The matched-continuation pilot started from historical pre-SADL INTACT and LeWM checkpoints, trained 128 matched steps with or without the bridge, and evaluated PushT (Jackson, 2026a). The old checkpoints were strong (90.00% and 83.33%), the baseline continuation was 83.33% and 86.67%, and the SADL continuation was 80.00% and 73.33%. The paired tests are not significant (p = 1.0 and 0.125), but the point estimates are not in SADL's favor. This is a negative add-on result from strong old checkpoints, not a test of from-scratch training.

The single-task from-scratch study used PushT only, seven seeds, and the official single-task cells (Jackson, 2026b). INTACT went from 91.43% to 92.38% (+0.95, p = 0.754); LeWM went from 86.19% to 84.29% (-1.90, p = 0.644). Both baselines were high, consistent with the published single-task values. The result is a null. It does not adjudicate the four-task headline, because the published headline is joint four-task training and the single-task baseline is already strong.

The exploratory TI-JEPA study used a from-scratch TI-JEPA on CartPole, three seeds, 512 updates and a frozen ridge velocity probe. SADL did not improve the pre-specified v_t probe: the mean MSE went from 0.522744 to 0.528681, about 1.14% worse, with two of three seeds improving and a sign-flip p of 1.0. This is a null with high variance. It is not evidence that SADL harms TI-JEPA, and it is not an official INTACT or LeWM cell. TI-JEPA has no official four-task cell in the SADL repository; we did not run a four-task TI-JEPA adaptation.

The toy sweep is a separate project and is not part of this paper; its results are reported in its own note. It is not evidence for or against the four-task claim, and we do not use it in the argument here.

[[TABLE:Table 6. Earlier and exploratory stages, for context only. None of these rows is a joint four-task from-scratch test. The continuation rows use 30 PushT episodes; the single-task rows use 210 PushT episodes (7 seeds x 30); the TI-JEPA row is a velocity-probe MSE (lower is better).]]
| Stage / setting | Model | Baseline | SADL | Change | p | Notes |
| Matched continuation, 128 steps | INTACT | 83.33 | 80.00 | -3.33 pp | 1.000 | Old checkpoint 90.00; PushT, 30 episodes |
| Matched continuation, 128 steps | LeWM | 86.67 | 73.33 | -13.33 pp | 0.125 | Old checkpoint 83.33; PushT, 30 episodes |
| Single-task PushT, 7 seeds | INTACT | 91.43 | 92.38 | +0.95 pp | 0.754 | 210 episodes; 5,654 steps |
| Single-task PushT, 7 seeds | LeWM | 86.19 | 84.29 | -1.90 pp | 0.644 | 210 episodes; 5,654 steps |
| TI-JEPA CartPole, 3 seeds | TI-JEPA | 0.522744 | 0.528681 | +1.14% worse | 1.000 | v_t probe MSE, not planning |

### 5.7 Summary of the evidence

Three findings are robust to the checks we can run. First, LeWM's weak baseline improves under SADL, with every seed positive and all four task rates higher; three of the four paired tests are separated from noise at the episode level. Second, INTACT's baseline is already strong in this layout, and SADL does not move it; the published INTACT baseline is not reproduced. Third, the training-side capacity measures improve for both models, so the treatment is not inert even when planning is flat. The seed-level inference is weaker than the episode-level p-values. The per-task Reacher result for LeWM is not significant. The INTACT baseline mismatch is the largest threat to the INTACT conclusion. The LeWM result is the part of the paper that speaks most directly to SADL's claim.

## 6. Discussion

### 6.1 What replicated

The LeWM result is a qualified replication of the four-task, one-epoch, from-scratch pattern under the released-code configuration. The baseline is low, SADL is much higher, the direction holds in all three seeds, and the SADL value falls inside the published epoch-1 SADL range. The gain is large enough that the episode-level test is not close to the threshold; all four LeWM task effects are positive and three are individually separated from noise. The training diagnostics move in the expected direction: the capacity gap falls, canonical capacity rises, SIGReg loss falls and the task loss falls. The bridge is active. The result is consistent with the paper's claim that a weak encoder can be repaired by matching demand and supply, and that the repair can translate into control gains.

It is worth being precise about what "replicated" means here. Our LeWM baseline is 54.17%, above both the published range of 23.8-47.7% and the like-for-like SIGReg baseline of 37.2 Â± 8.3. Our SADL value is 72.22%, within the published 62.8-75.3% range and above the like-for-like SIGReg endpoint of 63.0 Â± 1.3. Our gain is +18.06 points, against a like-for-like published difference of +25.8 points. The direction and the post-treatment level replicate; the baseline is stronger and the gain is smaller. The paper-to-release differences (fourfold update budget, SIGReg weight 0.03 versus 0.015, shared versus task-specific modules, predictor depth) and our own one-GPU and 30-episode deviations are all plausible reasons. We have not isolated them. The seed-level test cannot reach p < 0.05 with three seeds; the strongest statement is that all three seeds move in the same direction and the cluster bootstrap interval excludes zero. A reader who requires seed-level significance should treat this as suggestive, not confirmatory.

### 6.2 What did not replicate, and why that matters

The INTACT result is not a failed replication of SADL in the usual sense. A failed replication would start from the published weak baseline and end without the gain. Our INTACT baseline starts at 92.50%, roughly 38 to 64 points above the published epoch-1 baseline range and 64 points above the like-for-like SIGReg baseline, and ends at 93.33%, 2.3 points below the like-for-like SIGReg endpoint and 1.5 points below the published final number. The baseline is the anomaly. The leading single explanation is the release-code optimizer budget: the paper reports 5,695 updates at 1,024 clips, while the release and our run use 22,782 updates at 256 clips. The two settings expose about 5.83 million windows, but the release performs about four times as many optimizer updates. Other documented differences are the SIGReg weight (0.03 in the paper, 0.015 in the release), shared versus task-specific predictor and actor, a two-layer versus six-block predictor, global versus task-local capacity statistics, one A40 versus four GPUs, the portable versus Flash attention path, and 30 versus 300 evaluation episodes. Any of these could change the baseline without changing the SADL arm by the same amount. Without a paper-configuration run we cannot attribute the gap.

The practical consequence is that the INTACT arm of this study does not test whether SADL helps INTACT under the paper's reported configuration. It tests a stronger baseline under the released-code configuration. We report the null because it is the result we observed, and because it is important not to present the LeWM success as a universal SADL result. The correct conclusion about INTACT is "not established in the released-code layout, and the paper's reported configuration remains untested", not "SADL does not help INTACT" and not "SADL helps INTACT." The distinction matters for how the paper's claim should be cited.

### 6.3 Model dependence and headroom

The two models differ in baseline strength and in whether SADL changes planning. LeWM starts at 54.17% and moves to 72.22%; INTACT starts at 92.50% and moves to 93.33%. The training-side capacity improves in both. The simplest interpretation is that SADL is a repair for a weak representation, and its control effect depends on whether the baseline has room to improve. The SADL paper's own single-task values are high (INTACT around 95%, LeWM around 78-83%), and the single-task cells in our Stage 3a were also high; the four-task baseline is where LeWM is weak and where SADL helps. This is consistent with a headroom explanation, but it is not the only possible one. The released code gives both models four times as many optimizer updates as the paper at matched data exposure, which could raise both baselines; INTACT may simply hit the ceiling sooner. INTACT's architecture also includes an actor that may stabilize the encoder without SADL, while LeWM relies on the predictor and the latent geometry alone. The models differ in parameter sharing, action conditioning and planner; headroom, architecture and protocol are confounded. A clean test would cross the model families with several baseline strengths and include a paper-configuration INTACT arm.

The result also qualifies the phrase "SADL prevents collapse." The diagnostics show that capacity improves in both models. The control results show that preventing collapse is not the same as improving planning. A model can have a healthier encoder and still fail to convert that health into better control, either because its baseline is already near the ceiling or because the planner does not use the recovered variation. SADL's claim should be read as a training-dynamics claim with a downstream benefit that is contingent on the task, the baseline and the architecture.

### 6.4 Training-side and planning-side evidence should be reported together

A paper that reported only the LeWM planning gain would overstate the generality of SADL. A paper that reported only the INTACT null would understate the evidence for the mechanism. Reporting both, with the diagnostics, is the more useful contribution. The diagnostics are also a warning to readers of representation-learning papers: a lower capacity gap, a higher effective rank, or a better probe does not by itself establish a control gain. The original SADL paper reports both training-side and control-side results; our replication finds the same separation. The field would benefit from a standard table that reports baseline strength, capacity, probe performance and planning success in the same place.

### 6.5 Statistical practice and the seed-level problem

The exact McNemar test is the right test for paired binary outcomes if the episodes are independent. They are not. Each training seed produces a model, and the 120 episodes from that model are correlated; the three training seeds are the effective replication units. With three seeds, the seed-level sign-flip test has a floor of 0.25. Our LeWM result has all three seed differences positive, so it reaches that floor, not a significant p-value. The episode-level p-value of 1.21e-9 is a statement about the 360 paired episodes under an independence assumption; it is not a statement about three independent replications. We report both and label the episode-level test as descriptive of conditional performance.

This is not a reason to ignore the result. The effect is large, every seed is positive, and the task-level effects are consistent with the macro effect, with three of four individually separated from noise. It is a reason to avoid the sentence "SADL improves four-task LeWM with p = 1.2e-9" without the clause "episode-level." A confirmatory study should pre-register a seed-level test with at least five or six seeds, report the seed-level p-value, and use the episode-level test only as a secondary precision measure. The original paper's ten-seed collapse experiment is a better model for that than the three-seed headline table.

The four task-level tests are also unadjusted. We label them exploratory and do not use them to support a claim that every task improves. Reacher is the clear counterexample: +10 points, p = 0.222. A Holm correction over the eight task tests would leave the three strong LeWM tasks significant and Reacher non-significant, but the correction would not change the macro conclusion. The macro is the primary outcome; the task table is descriptive.

### 6.6 Implications for SADL and for JEPA evaluation

For SADL, the evidence is model-dependent and worth following up. The strongest case is LeWM: a weak baseline, a large gain, consistent seed direction, and training-side improvement. The weakest case is INTACT in the released-code layout: a strong baseline, no gain, and a baseline that does not match the paper. The paper's headline should be cited as "SADL lifts weak four-task LeWM and INTACT baselines in the authors' setting", not as "SADL improves JEPA control in general." Our run adds a boundary condition: when the released-code baseline is already strong, the initial-training gain may not appear. The paper's reported configuration remains the missing test.

For JEPA evaluation, the replication suggests four reporting requirements. Report the baseline level, not only the treatment level. Report the number of training seeds and a seed-level uncertainty statement. Report the episode budget and the planners. Report the compute layout and the code path. These are not bureaucratic details: in our run they are the difference between a replicated LeWM result and an uninterpretable INTACT baseline. The original paper reports many of these; the broader literature often does not. A four-task, three-seed headline with 30 episodes per task is a useful pilot, but it is not a confirmatory test. The first four-task run in a new layout should be treated as a calibration step, not a verdict.

### 6.7 What would change our conclusion

A paper-configuration INTACT four-task run is the most direct test of the INTACT baseline mismatch: four GPUs, 1,024 clips, 5,695 updates, SIGReg 0.03, task-specific predictor and control modules, task-local capacity statistics, a six-block predictor and 300 evaluation episodes. If that baseline lands in the published 28-54% range and SADL lifts it, the INTACT null is a protocol effect. A step-budget ablation at fixed data exposure would isolate the fourfold update difference; a SIGReg 0.015 vs 0.03 arm would isolate the endpoint weight. A five- or six-seed LeWM run with 100 episodes per evaluation seed and a pre-registered seed-level test would turn the suggestive LeWM result into a confirmatory one. A version of the experiment with a CEM planner for INTACT, or with Guarded A, would test whether the null is a planner effect. A run with a different demand regularizer would test whether the LeWM result depends on the Gaussian target. A rescue experiment from a collapsed checkpoint would test the other half of the SADL claim. We would change our reading of INTACT if a paper-configuration baseline lands in the published 28-54% range and SADL lifts it; we would change our reading of LeWM if a multi-seed, 300-episode run failed to reproduce the direction. Until then, the honest statement is the one in the abstract.

## 7. Limitations

1. **The paper and the release are different protocols.** The paper reports a 1,024-clip batch, 5,695 updates, SIGReg 0.03, task-specific predictor and control modules, task-local capacity statistics and a six-block predictor. The release and our run use 256 clips, 22,782 updates, SIGReg 0.015, shared modules, global capacity statistics and a two-layer predictor. The release performs about four times as many optimizer updates at the same data exposure. This is the leading candidate for the strong INTACT baseline. We test the released configuration, not the paper's reported configuration.
2. **Three training seeds.** The seed-level sign-flip test cannot reach p < 0.05; LeWM reaches the floor of 0.25. The LeWM result is directionally consistent, not seed-level significant. The episode-level test is not a substitute.
3. **Thirty episodes per task.** The published protocol uses 300; ours uses 30. This increases the variance of every task estimate and weakens the Reacher test. The raw counts and Wilson intervals are reported; the macro effect is large, but the absolute values are less precise than the published numbers.
4. **One GPU per cell.** The paper reports four GPUs. The released code's default is also four GPUs. Our cells use one A40, so data-parallel batch composition and cross-GPU batch-norm synchronization differ. We cannot separate the one-GPU effect from the paper-release protocol differences.
5. **One architecture size and one epoch.** The models are 8,990,716 parameters and one epoch of the released code. We cannot say whether the pattern holds at larger scale or longer training. The paper's collapse-rate result uses ten seeds and a different diagnostic; we did not reproduce it.
6. **One benchmark and one demand regularizer.** The four-task set is the published headline benchmark; our SADL arm uses the released Gaussian SIGReg with weight 0.015, not the paper's reported 0.03. The published epoch-1 ranges span different demand regularizers; we do not know whether the LeWM result is specific to SIGReg or to the weight.
7. **Planner coverage.** We used Direct for INTACT and CEM for LeWM, the published planners. We did not run Guarded A, and we did not evaluate INTACT with CEM or LeWM with Direct. The planner is part of the treatment; the null could be planner-specific.
8. **Evaluation environment.** Cube and Reacher were evaluated with OSMesa because EGL hung. The renderer is software; the metric and planners are unchanged, but the environment is not the published one.
9. **No four-task TI-JEPA or toy evidence.** TI-JEPA has no official four-task cell; the toy is a separate project. Neither is evidence for or against the four-task claim.
10. **No causal mediation.** The capacity diagnostics are a final snapshot and are not manipulated. The headroom story is an interpretation, not an identified causal mechanism.
11. **No multiple-comparison correction for the task table.** The macro tests are primary; the task tests are exploratory. The Reacher result is not significant, and we do not claim it is.
12. **Private artifacts.** The replication repository is private at the time of writing. The paper reports hashes and counts; the author can share the full artifacts. The four-task weights are on a volume, not in a public repository.
13. **Scope.** This is a replication of the four-task initial-training claim under the released-code configuration, not of the full SADL paper or the paper's reported configuration. It says nothing about ImageNet-100, image classification, the rescue experiment, or the other regularizers.

The largest limitation is the paper-to-release protocol mismatch, which leaves the INTACT baseline mismatch unresolved. Without it, the INTACT arm would be a cleaner test; with it, the INTACT arm is a reproducibility warning. The second largest is the seed count. The third is the episode budget. These are all fixable, and the fixes are a paper-configuration run, more seeds and the full 300-episode protocol, not a new method.

## 8. Conclusion

We ran the joint four-task, one-epoch SADL experiment from scratch across twelve cells, with the released code, data, losses and planners. LeWM shows the predicted pattern under the released-code configuration: 54.17% to 72.22%, +18.06 points, all four task rates improved and three individually separated from noise at the episode level, with every seed positive. INTACT does not show the pattern in this configuration: the baseline is already 92.50%, SADL is 93.33%, and the difference is 0.83 points. The training-side capacity diagnostics improve for both models, so the bridge is active and the treatment is not inert. The difference between the model families is whether there is a weak baseline to repair and whether the planner can use the repaired representation.

The four-task initial-training claim is therefore supported directionally for LeWM at the episode level under the released-code configuration, and is not established for INTACT. The LeWM result is not seed-level significant: with three seeds, the two-sided sign-flip test reaches p = 0.25, the smallest attainable value. The claim is also not a general property of SADL that can be assumed without the baseline, the code configuration, the seed count and the episode budget. The released code and the paper differ on batch size, optimizer updates, SIGReg weight, module sharing and predictor depth; the fourfold update budget is the leading candidate for the strong INTACT baseline. The right next experiment is a paper-configuration INTACT four-task run (four GPUs, 1,024 clips, 5,695 updates, SIGReg 0.03, task-specific modules, 300 evaluation episodes), a step-budget ablation, and a five- or six-seed LeWM run with a pre-registered seed-level test. Until those exist, the field should cite the SADL headline with its model, configuration and setting attached.

## Declarations

**Author note.** Krummholz AI is a one-person company. "We" in this paper refers to the author and the company's compute; "I" marks the author's judgment and responsibility. I take responsibility for the claims and the remaining errors.

**Data and code availability.** The official SADL code and data are available from the SADL repository and Hugging Face release (Sun et al., 2026a). The replication protocol, matrix, scripts, eval JSONs, per-episode sidecars, logs, summary and weight hashes are archived in the replication repository and the associated artifact bundle. The four-task weights (12 files, 35 MB each) are stored on a network volume and are available from the author. The repository is private at the time of writing; a public release is planned with the arXiv version.

**Funding.** This work was funded by Krummholz AI. Hardware was rented from RunPod.

**Competing interests.** The author is the founder of Krummholz AI. The author has no financial interest in SADL, LeWM, INTACT or the SADL authors' institutions.

**Author contributions.** Hayven Jackson designed the replication, directed the experiment runs, checked the analysis and edited the manuscript.

**Use of AI assistance.** I used an AI coding and writing assistant for experiment orchestration, statistical computation, figure preparation and a first draft. I reviewed the analysis and take responsibility for all claims.

**Acknowledgments.** The author thanks the SADL, LeWM and INTACT authors for releasing code, data and checkpoints. [Acknowledgments placeholder.]

**Draft status.** This is a draft dated December 17, 2026. It has not been peer reviewed. Comments and corrections are welcome.

## References

Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. C., & Bellemare, M. G. (2021). Deep reinforcement learning at the edge of the statistical precipice. In Advances in Neural Information Processing Systems 34.

Assran, M., Duval, Q., Misra, I., Bojanowski, P., Vincent, P., Rabbat, M., LeCun, Y., & Ballas, N. (2023). Self-supervised learning from images with a joint-embedding predictive architecture. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 15619-15629.

Assran, M., Bardes, A., Fan, D., Garrido, Q., Howes, R., Komeili, M., Muckley, M., et al. (2025). V-JEPA 2: Self-supervised video models enable understanding, prediction and planning. arXiv:2506.09985.

Balestriero, R., & LeCun, Y. (2025). LeJEPA: Provable and scalable self-supervised learning without the heuristics. arXiv:2511.08544.

Bardes, A., Ponce, J., & LeCun, Y. (2022). VICReg: Variance-invariance-covariance regularization for self-supervised learning. In International Conference on Learning Representations (ICLR).

Bardes, A., Garrido, Q., Ponce, J., Chen, X., Rabbat, M., LeCun, Y., Assran, M., & Ballas, N. (2024). Revisiting feature prediction for learning visual representations from video. Transactions on Machine Learning Research, 2024. arXiv:2404.08471.

Chen, T., Kornblith, S., Norouzi, M., & Hinton, G. (2020). A simple framework for contrastive learning of visual representations. In International Conference on Machine Learning (ICML).

Colas, C., Sigaud, O., & Oudeyer, P.-Y. (2019). How many random seeds? Statistical power analysis in deep reinforcement learning experiments. arXiv:1806.08295.

Efron, B. (1979). Bootstrap methods: Another look at the jackknife. Annals of Statistics, 7(1), 1-26.

Epps, T. W., & Pulley, L. B. (1983). A test for normality based on the empirical characteristic function. Biometrika, 70(3), 723-726.

Gretton, A., Borgwardt, K. M., Rasch, M. J., SchÃ¶lkopf, B., & Smola, A. (2012). A kernel two-sample test. Journal of Machine Learning Research, 13, 723-773.

Grill, J.-B., Strub, F., AltchÃ©, F., Tallec, C., Richemond, P. H., Buchatskaya, E., Doersch, C., Avila Pires, B., Guo, Z., Gheshlaghi Azar, M., Piot, B., Kavukcuoglu, K., Munos, R., & Valko, M. (2020). Bootstrap your own latent: A new approach to self-supervised learning. In Advances in Neural Information Processing Systems 33.

Hardoon, D. R., Szedmak, S., & Shawe-Taylor, J. (2004). Canonical correlation analysis: An overview with application to learning methods. Neural Computation, 16(12), 2639-2664.

Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. Technometrics, 12(1), 55-67.

Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., & Meger, D. (2018). Deep reinforcement learning that matters. In Proceedings of the AAAI Conference on Artificial Intelligence.

Hotelling, H. (1936). Relations between two sets of variates. Biometrika, 28(3/4), 321-377.

Jackson, H. (2026a). Stage 2b: matched SADL continuation from historical INTACT and LeWM checkpoints. Krummholz AI technical report, unpublished.

Jackson, H. (2026b). Stage 3: from-scratch single-task INTACT/LeWM, toy tuning, and TI-JEPA exploratory. Krummholz AI technical report, unpublished.

LeCun, Y. (2022). A path towards autonomous machine intelligence. Version 0.9.2. OpenReview.

Maes, L., Le Lidec, Q., Scieur, D., LeCun, Y., & Balestriero, R. (2026). LeWorldModel: Stable end-to-end joint-embedding predictive architecture from pixels. In Advances in Neural Information Processing Systems 39 (NeurIPS), 2026. arXiv:2603.19312.

McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika, 12(2), 153-157.

Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. Proceedings of the National Academy of Sciences, 115(11), 2600-2606.

Open Science Collaboration. (2015). Estimating the reproducibility of psychological science. Science, 349(6251), aac4716.

Pineau, J., Vincent-Lamarre, P., Sinha, K., LariviÃ¨re, V., Beygelzimer, A., d'AlchÃ©-Buc, F., Fox, E., & Larochelle, H. (2021). Improving reproducibility in machine learning research: A report from the NeurIPS 2019 reproducibility program. Journal of Machine Learning Research, 22(164), 1-20.

Raff, E. (2019). A step toward quantifying independently reproducible machine learning research. In Advances in Neural Information Processing Systems 32 (NeurIPS), 5485-5495.

Simmons, J. P., Nelson, L. D., & Simonsohn, U. (2011). False-positive psychology: Undisclosed flexibility in data collection and analysis allows presenting anything as significant. Psychological Science, 22(11), 1359-1366.

Sun, J., Feng, Y., Liu, M., Xu, H., Ye, L., Han, Z., Bai, H., Zhang, Y., Zhao, H., & Zhang, G. (2026a). SADL: On the demand-supply geometry of representation collapse. arXiv:2611.21596.

Sun, J., Geng, Q., Du, J., Xu, H., Wang, Y., Liu, M., et al. (2026b). INTACT: Isomorphic intent-to-action learning for search-free world models. arXiv:2607.26056.

Tishby, N., Pereira, F. C., & Bialek, W. (1999). The information bottleneck method. In Proceedings of the 37th Annual Allerton Conference on Communication, Control and Computing.

Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association, 22(158), 209-212.

Zbontar, J., Jing, L., Misra, I., LeCun, Y., & Deny, S. (2021). Barlow Twins: Self-supervised learning via redundancy reduction. In International Conference on Machine Learning (ICML).

## Appendix A. Cells, data and artifacts

[[TABLE:Table A1. The twelve Stage 4 cells. Each cell trains one shared model on the four tasks for one released-code epoch (22,782 optimizer steps at a global batch of 256), then exports four task heads for evaluation. The only treatment difference is the bridge weight lambda_SADL.]]
| Cell | Model | Arm | Seed | lambda_SIG | lambda_SADL | Steps | Params |
| INTACT_4T_S3072_1G | INTACT | SADL | 3072 | 0.015 | 0.010 | 22,782 | 8,990,716 |
| INTACT_4T_S3072_1G_BASE | INTACT | baseline | 3072 | 0.015 | 0.000 | 22,782 | 8,990,716 |
| INTACT_4T_S3073_1G | INTACT | SADL | 3073 | 0.015 | 0.010 | 22,782 | 8,990,716 |
| INTACT_4T_S3073_1G_BASE | INTACT | baseline | 3073 | 0.015 | 0.000 | 22,782 | 8,990,716 |
| INTACT_4T_S3074_1G | INTACT | SADL | 3074 | 0.015 | 0.010 | 22,782 | 8,990,716 |
| INTACT_4T_S3074_1G_BASE | INTACT | baseline | 3074 | 0.015 | 0.000 | 22,782 | 8,990,716 |
| LEWM_4T_S3072_1G | LeWM | SADL | 3072 | 0.015 | 0.010 | 22,782 | 8,990,716 |
| LEWM_4T_S3072_1G_BASE | LeWM | baseline | 3072 | 0.015 | 0.000 | 22,782 | 8,990,716 |
| LEWM_4T_S3073_1G | LeWM | SADL | 3073 | 0.015 | 0.010 | 22,782 | 8,990,716 |
| LEWM_4T_S3073_1G_BASE | LeWM | baseline | 3073 | 0.015 | 0.000 | 22,782 | 8,990,716 |
| LEWM_4T_S3074_1G | LeWM | SADL | 3074 | 0.015 | 0.010 | 22,782 | 8,990,716 |
| LEWM_4T_S3074_1G_BASE | LeWM | baseline | 3074 | 0.015 | 0.000 | 22,782 | 8,990,716 |

[[TABLE:Table A2. Official four-task data and SHA-256 hashes. All hashes match the Hugging Face LFS metadata for DavidSunok/SADL at the time of download. Sizes are decimal GB.]]
| File | Size (GB) | SHA-256 |
| cube_single_expert.h5 | 101.94 | 0664d507c4ff12009010644c9ae950836f954e700c172ccf22e7423af1a55625 |
| pusht_expert_train.h5 | 46.30 | b6ebd9ac94bbe9e383f6e7a9cd92d74e9aa665ea57b758ed3717b0ee7df8d4fb |
| reacher.h5 | 98.91 | 85a7dddfa1801302abcb175a80a23bb69c78291dd977ce40d69aedcb9123da06 |
| tworoom.h5 | 12.78 | 129a36aa93ea0de488d2bcc876e396de9e3907bf66c6aae6394e542ef6a6d623 |

The twelve weight files have SHA-256 prefixes in `weights_sha256.txt`: 12 entries, one per cell. The 48 eval JSONs and 144 sidecars are in `artifacts/evals/`. The eval logs are in `artifacts/logs/`. The summary is `stage4_summary.json`. The training compute was 12 A40 cells, roughly 12-14 hours per cell, plus evaluation on one H100; the RunPod balance at completion was $41.91. The detailed cost and time logs are in the replica repository.

The one-GPU adaptation is visible in the run configuration: world_size=1, micro_batch=256, global_batch=256, accumulation=1, one A40 per cell. The released default is four GPUs with a per-GPU micro-batch of 64 and a global batch of 256. The paper's reported configuration is different: 1,024 clips and 5,695 updates per epoch, SIGReg 0.03, task-specific predictor and control modules, task-local capacity statistics and a six-block predictor. Table A3 records the paper, release and Stage 4 values. The portable execution path is selected automatically on the A40 because the FlashAttention-4 path is not available. The rest of the configuration, including SIGReg, CCM, the task losses, the optimizer and the schedule, follows the released defaults.

[[TABLE:Table A3. Protocol audit: the paper's reported four-task configuration, the released code at commit dc19e236, and the Stage 4 run. The release and the paper differ on several settings; Stage 4 follows the release, with one A40 and 30 evaluation episodes per task.]]
| Item | Paper | Release | Stage 4 |
| Joint batch | 1,024 clips (256 per task) | 256 clips (64 per task) | 256 clips (64 per task) |
| Optimizer updates per epoch | 5,695 | 22,782 | 22,782 |
| SIGReg weight | 0.03 | 0.015 | 0.015 |
| SADL weight | 0.01 | 0.01 | 0.01; baseline 0 |
| Predictor and actor | task-specific | shared | shared |
| Capacity statistics | task-local | global mixed batch | global mixed batch |
| Predictor depth | six blocks | two-layer core | two-layer core |
| Hardware | four GPUs | four GPUs default | one A40 per cell |
| Attention | Flash and MATH paths | Flash or portable | portable, no FlashAttention-4 |
| Evaluation episodes | 300 per task | 300 per task default | 30 per task |
| Evaluation rendering | EGL | EGL default | OSMesa for all 48 evals |

The 5,695 and 22,782 update counts correspond to about the same number of training windows (5,695 x 1,024 = 5,831,680 and 22,782 x 256 = 5,832,192, a difference of 512 windows or about 0.01%). The release performs about four times as many optimizer updates for the same data exposure. The two settings are therefore not matched on optimization steps, and the INTACT baseline difference should be read with that difference in mind. The paper's reported configuration remains the clean test of the published numbers; our run tests the released code as published.

## Appendix B. Statistical details and the cluster caveat

The episode-level exact McNemar tests are computed from the matched 360 episodes per model. For INTACT, b = 15 and c = 18; the two-sided exact p is 0.728. For LeWM, b = 26 and c = 91; the two-sided exact p is 1.21e-9. The per-task counts are in Table 2. The macro is the mean of the four task rates, which is equivalent to the mean of the 360 episode outcomes because the task cells are balanced (90 episodes per task). The per-seed macro is the mean of the four task rates for that seed. The seed-level sign-flip test uses the three paired macro differences; the observed LeWM mean is +18.06 and all three differences are positive, so 2 of 8 sign patterns are at least as extreme in absolute value (p = 0.25). The INTACT mean is +0.83 with two differences of opposite sign and one zero; the two-sided sign-flip p is 1.00.

The cluster bootstrap draws three seeds with replacement 20,000 times and records the mean of the paired differences. The 2.5th and 97.5th percentiles are 2.50 and 30.83 for LeWM and -5.83 and 8.33 for INTACT. The interval is not a substitute for a pre-registered seed-level test; with three clusters it can only be a sensitivity check. The Wilson intervals use z = 1.95996 and treat the 360 episodes as independent. They are reported because the raw counts are more useful than a single percentage. The four task-level tests are unadjusted and exploratory. No correction changes the macro conclusion: the LeWM macro test has p = 1.21e-9 and the INTACT macro test has p = 0.728 before any correction.

A reader might ask why the LeWM seed-level result is not reported as p = 0.25 in the abstract. It is. We state the episode-level p and the seed-level p separately. The episode-level p is a valid test of the conditional success probability given the three trained models, if the episodes are independent. The seed-level p is the test of replication across training runs. Both are useful; they answer different questions. The paper's claim is about training runs, so the seed-level test is the one that should be pre-registered in a confirmatory study. The present study reports both so that readers can weigh the evidence themselves.

## Appendix C. Per-seed, per-task values

[[TABLE:Table C1. INTACT per-seed, per-task success (%). Each cell is 10 episodes per evaluation seed, pooled over the three evaluation seeds (30 episodes).]]
| Seed | Arm | PushT | Cube | Reacher | TwoRoom | Macro |
| 3072 | Baseline | 86.67 | 100.00 | 86.67 | 100.00 | 93.33 |
| 3072 | SADL | 86.67 | 100.00 | 86.67 | 100.00 | 93.33 |
| 3073 | Baseline | 80.00 | 100.00 | 70.00 | 96.67 | 86.67 |
| 3073 | SADL | 93.33 | 100.00 | 86.67 | 100.00 | 95.00 |
| 3074 | Baseline | 90.00 | 100.00 | 100.00 | 100.00 | 97.50 |
| 3074 | SADL | 86.67 | 100.00 | 80.00 | 100.00 | 91.67 |

[[TABLE:Table C2. LeWM per-seed, per-task success (%). Each cell is 10 episodes per evaluation seed, pooled over the three evaluation seeds (30 episodes).]]
| Seed | Arm | PushT | Cube | Reacher | TwoRoom | Macro |
| 3072 | Baseline | 60.00 | 40.00 | 46.67 | 96.67 | 60.83 |
| 3072 | SADL | 56.67 | 56.67 | 40.00 | 100.00 | 63.33 |
| 3073 | Baseline | 70.00 | 46.67 | 33.33 | 53.33 | 50.83 |
| 3073 | SADL | 80.00 | 66.67 | 83.33 | 96.67 | 81.67 |
| 3074 | Baseline | 26.67 | 36.67 | 50.00 | 90.00 | 50.83 |
| 3074 | SADL | 90.00 | 66.67 | 36.67 | 93.33 | 71.67 |

The per-seed table shows the heterogeneity behind the averages. LeWM seed 3072 is nearly flat (+2.50), with PushT and Reacher slightly lower and Cube and TwoRoom higher. Seed 3073 is the strongest (+30.83), with every task higher. Seed 3074 has large gains in PushT and Cube, a loss in Reacher, and a small gain in TwoRoom. The Reacher task is the least consistent across seeds. INTACT seed 3072 is identical in both arms; seed 3073 favours SADL on PushT, Reacher and TwoRoom and ties on Cube; seed 3074 is identical on Cube and TwoRoom and loses on PushT and Reacher. This is not a pattern that supports a small positive INTACT effect.

## Appendix D. Reproduction checklist

1. Clone the SADL repository at dc19e23622091251d84ce31cf69b6f8c9e5c493c and install the requirements for the A40 path.
2. Download the four HDF5 files and verify the hashes in Table A2.
3. Build the Stage 4 matrix with the twelve cells in Table A1. The baseline cells set the bridge weight to 0; the SADL cells set it to 0.01.
4. Train each cell for one epoch (22,782 steps) with one A40, world_size=1, micro_batch=256, global_batch=256. The baseline and SADL cells must use the same seed and data order.
5. Evaluate each task with evaluate.py: Direct for INTACT, CEM for LeWM, seeds 0, 1 and 42, 10 episodes per seed. Use MUJOCO_GL=osmesa if EGL hangs on Cube or Reacher.
6. Aggregate the 48 JSONs and the 144 sidecars with the analysis script. Confirm the macro, the paired tests and the per-seed values in Tables 1-4 and C1-C2.
7. Check the 12 weight hashes and the data hashes. Report the baseline level, the seed count, the episode budget and the layout in any citation of the result.

The replication repository is private at the time of writing. The author will share the full artifact bundle with researchers who request it and plans a public release with the arXiv version.
