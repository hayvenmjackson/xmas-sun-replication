# Verified literature review and mathematics for the SADL four-task replication

**Prepared for:** Hayven Jackson, Krummholz AI  
**Date:** 17 December 2026  
**Scope:** Stage 4 joint four-task replication of SADL on PushT, Cube, Reacher, and TwoRoom  
**Implementation audited:** `sadl-official/` at commit `dc19e23622091251d84ce31cf69b6f8c9e5c493c`  
**Stage 4 artifacts audited:** `stage-4-four-task/PROTOCOL.md`, `stage-4-four-task/RESULTS.md`, `stage-4-four-task/stage4_summary.json`, and `stage-4-four-task/make_stage4_matrix.py`

These notes contain a verified bibliography, the exact mathematics of the released SADL implementation, a related-work narrative, a statistical reanalysis of the Stage 4 evaluation, and a list of claims that the evidence can and cannot support.

## Source labels

I use four labels throughout:

- **[Paper]** refers to the SADL paper, arXiv:2611.21596v1, submitted 16 November 2026 [1].
- **[Release]** refers to the official code in `sadl-official/` at the commit above.
- **[Stage 4]** refers to the Stage 4 artifacts in `stage-4-four-task/`.
- **[Derived]** refers to calculations I performed directly from the released code or from the Stage 4 paired outcomes.

The distinction matters because the paper and the release do not agree on every protocol detail. The most important differences concern global batch size, optimizer steps per epoch, the SIGReg weight, and predictor/control sharing. Section 9 lists these differences with sources. Numerical comparisons to the paper's epoch-1 table should be read with those differences in mind.

---

## 1. Verified bibliography

All 25 entries below were checked against arXiv metadata, publisher DOI records, conference pages, or the cited web page. No entry is included on the basis of memory alone. I did not find a source that had to be omitted as unverifiable. Suggested BibTeX keys appear in brackets.

1. **[sun2026sadl]** Junhan Sun, Yigui Feng, Mingzhe Liu, Haoyan Xu, Lei Ye, Ziqi Han, Hanru Bai, Yanzhao Zhang, Hao Zhao, and Guofeng Zhang. "SADL: On the Demand-Supply Geometry of Representation Collapse." arXiv preprint arXiv:2611.21596, 2026. 49 pages. DOI: 10.48550/arXiv.2611.21596. https://arxiv.org/abs/2611.21596. Code: https://github.com/zju3dv/SADL.

2. **[maes2026leworldmodel]** Lucas Maes, Quentin Le Lidec, Damien Scieur, Yann LeCun, and Randall Balestriero. "LeWorldModel: Stable End-to-End Joint-Embedding Predictive Architecture from Pixels." Advances in Neural Information Processing Systems (NeurIPS), 2026; arXiv:2603.19312. DOI: 10.48550/arXiv.2603.19312. https://arxiv.org/abs/2603.19312.

3. **[sun2026intact]** Junhan Sun, Qizhao Geng, Jiawei Du, Haoyan Xu, Yuchen Wang, Mingzhe Liu, Qiaozhi Wang, Guangxin Yang, Zengxiang Huang, Haoyang Luo, Jianjie Chen, Haifeng Zhang, Zhengdong Hong, Jingjing Wang, Yuke Zhu, Yigui Feng, Zhexiong Wang, Fanrong Dong, Hao Zhao, and Guofeng Zhang. "INTACT: Isomorphic Intent-to-Action Learning for Search-Free World Models." arXiv preprint arXiv:2607.26056, 2026. DOI: 10.48550/arXiv.2607.26056. https://arxiv.org/abs/2607.26056.

4. **[assran2023ijepa]** Mahmoud Assran, Quentin Duval, Ishan Misra, Piotr Bojanowski, Pascal Vincent, Michael Rabbat, Yann LeCun, and Nicolas Ballas. "Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture." Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 2023, pp. 15619-15629. arXiv:2301.08243. https://arxiv.org/abs/2301.08243.

5. **[bardes2024vjepa]** Adrien Bardes, Quentin Garrido, Jean Ponce, Xinlei Chen, Michael Rabbat, Yann LeCun, Mahmoud Assran, and Nicolas Ballas. "Revisiting Feature Prediction for Learning Visual Representations from Video." Transactions on Machine Learning Research, 2024. arXiv:2404.08471. https://arxiv.org/abs/2404.08471.

6. **[assran2025vjepa2]** Mido Assran, Adrien Bardes, David Fan, Quentin Garrido, Russell Howes, Mojtaba Komeili, Matthew Muckley, et al. "V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning." arXiv preprint arXiv:2506.09985, 2025. DOI: 10.48550/arXiv.2506.09985. https://arxiv.org/abs/2506.09985.

7. **[lecun2022path]** Yann LeCun. "A Path Towards Autonomous Machine Intelligence." Version 0.9.2, position paper, OpenReview, 2022. https://openreview.net/forum?id=BZ5a1r-kVsf. PDF: https://openreview.net/pdf?id=BZ5a1r-kVsf.

8. **[lecun2021darkmatter]** Yann LeCun and Ishan Misra. "Self-supervised learning: The dark matter of intelligence." Meta AI Blog, 4 March 2021. https://ai.meta.com/blog/self-supervised-learning-the-dark-matter-of-intelligence/. Position essay.

9. **[bardes2022vicreg]** Adrien Bardes, Jean Ponce, and Yann LeCun. "VICReg: Variance-Invariance-Covariance Regularization for Self-Supervised Learning." International Conference on Learning Representations (ICLR), 2022. arXiv:2105.04906. https://arxiv.org/abs/2105.04906.

10. **[grill2020byol]** Jean-Bastien Grill, Florian Strub, Florent Altché, Corentin Tallec, Pierre H. Richemond, Elena Buchatskaya, Carl Doersch, Bernardo Avila Pires, Zhaohan Daniel Guo, Mohammad Gheshlaghi Azar, Bilal Piot, Koray Kavukcuoglu, Rémi Munos, and Michal Valko. "Bootstrap Your Own Latent: A New Approach to Self-Supervised Learning." Advances in Neural Information Processing Systems 33 (NeurIPS), 2020, pp. 21271-21284. arXiv:2006.07733. https://arxiv.org/abs/2006.07733.

11. **[chen2020simclr]** Ting Chen, Simon Kornblith, Mohammad Norouzi, and Geoffrey Hinton. "A Simple Framework for Contrastive Learning of Visual Representations." Proceedings of the 37th International Conference on Machine Learning (ICML), PMLR 119, 2020, pp. 1597-1607. arXiv:2002.05709. https://arxiv.org/abs/2002.05709.

12. **[zbontar2021barlow]** Jure Zbontar, Li Jing, Ishan Misra, Yann LeCun, and Stéphane Deny. "Barlow Twins: Self-Supervised Learning via Redundancy Reduction." Proceedings of the 38th International Conference on Machine Learning (ICML), PMLR 139, 2021, pp. 12310-12320. arXiv:2103.03230. https://arxiv.org/abs/2103.03230.

13. **[balestriero2025lejepa]** Randall Balestriero and Yann LeCun. "LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics." arXiv preprint arXiv:2511.08544, 2025. DOI: 10.48550/arXiv.2511.08544. https://arxiv.org/abs/2511.08544.

14. **[epps1983test]** T. W. Epps and Lawrence B. Pulley. "A test for normality based on the empirical characteristic function." Biometrika, 70(3):723-726, 1983. DOI: 10.1093/biomet/70.3.723.

15. **[gretton2012kernel]** Arthur Gretton, Karsten M. Borgwardt, Malte J. Rasch, Bernhard Schölkopf, and Alexander Smola. "A Kernel Two-Sample Test." Journal of Machine Learning Research, 13:723-773, 2012. https://jmlr.csail.mit.edu/papers/v13/gretton12a.html.

16. **[hotelling1936relations]** Harold Hotelling. "Relations Between Two Sets of Variates." Biometrika, 28(3/4):321-377, 1936. DOI: 10.1093/biomet/28.3-4.321.

17. **[hoerl1970ridge]** Arthur E. Hoerl and Robert W. Kennard. "Ridge Regression: Biased Estimation for Nonorthogonal Problems." Technometrics, 12(1):55-67, 1970. DOI: 10.1080/00401706.1970.10488634.

18. **[tishby1999information]** Naftali Tishby, Fernando C. Pereira, and William Bialek. "The information bottleneck method." Proceedings of the 37th Annual Allerton Conference on Communication, Control and Computing, 1999, pp. 368-377. arXiv:physics/0004057. https://arxiv.org/abs/physics/0004057.

19. **[mcnemar1947note]** Quinn McNemar. "Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages." Psychometrika, 12(2):153-157, 1947. DOI: 10.1007/BF02295996.

20. **[wilson1927probable]** Edwin B. Wilson. "Probable Inference, the Law of Succession, and Statistical Inference." Journal of the American Statistical Association, 22(158):209-212, 1927. DOI: 10.1080/01621459.1927.10502953.

21. **[osc2015estimating]** Open Science Collaboration. "Estimating the reproducibility of psychological science." Science, 349(6251):aac4716, 2015. DOI: 10.1126/science.aac4716.

22. **[nosek2018preregistration]** Brian A. Nosek, Charles R. Ebersole, Alexander Carl DeHaven, and David Thomas Mellor. "The preregistration revolution." Proceedings of the National Academy of Sciences, 115(11):2600-2606, 2018. DOI: 10.1073/pnas.1708274114.

23. **[simmons2011false]** Joseph P. Simmons, Leif D. Nelson, and Uri Simonsohn. "False-Positive Psychology: Undisclosed Flexibility in Data Collection and Analysis Allows Presenting Anything as Significant." Psychological Science, 22(11):1359-1366, 2011. DOI: 10.1177/0956797611417632.

24. **[pineau2021improving]** Joelle Pineau, Philippe Vincent-Lamarre, Koustuv Sinha, Vincent Larivière, Alina Beygelzimer, Florence d'Alché-Buc, Emily Fox, and Hugo Larochelle. "Improving Reproducibility in Machine Learning Research (A Report from the NeurIPS 2019 Reproducibility Program)." Journal of Machine Learning Research, 22(164):1-20, 2021. arXiv:2003.12206. https://jmlr.csail.mit.edu/papers/v22/20-303.html.

25. **[raff2019step]** Edward Raff. "A Step Toward Quantifying Independently Reproducible Machine Learning Research." Advances in Neural Information Processing Systems 32 (NeurIPS), 2019, pp. 5485-5495. arXiv:1909.06674. https://arxiv.org/abs/1909.06674.

### Bibliographic verification notes

- The SADL title, author order, arXiv identifier, and date were read from the arXiv abstract page and the PDF source. The title uses "Demand-Supply" with a hyphen. The code repository's README gives the same author list and BibTeX entry.
- LeWM is listed as a NeurIPS 2026 poster on the conference site. The arXiv record is v3, revised 3 June 2026. The NeurIPS proceedings metadata may not be final at the time of writing.
- INTACT is an arXiv preprint. The arXiv record gives no peer-reviewed venue. I therefore do not claim one.
- I-JEPA was verified on the CVF open-access page, including the page range 15619-15629. V-JEPA is published in TMLR, 2024. V-JEPA 2 is cited as an arXiv preprint because the arXiv record does not give a peer-reviewed venue.
- The arXiv author metadata for V-JEPA 2 splits "Mojtaba Komeili" into two separate author records. I list the name as one person and use "et al." for the remaining authors. This is a metadata formatting issue, not an unverified authorship claim.
- LeCun (2022) is a position paper, not a peer-reviewed journal article. LeCun and Misra (2021) is a blog position essay. Both are included because the task asks for LeCun's world-model/JEPA position papers; they should be cited as such.
- Epps and Pulley (1983), Hotelling (1936), Hoerl and Kennard (1970), McNemar (1947), Wilson (1927), the Open Science Collaboration (2015), Nosek et al. (2018), and Simmons et al. (2011) were checked against Crossref or publisher/indexing pages.
- Tishby, Pereira, and Bialek (1999) was checked against the arXiv record physics/0004057 and multiple Allerton citation records. The Allerton proceedings page range 368-377 is the standard citation.
- The Open Science Collaboration paper is a group-authored article. "Open Science Collaboration" is the canonical author for citation.
- Pineau et al. (2021) is JMLR 22(164):1-20. Some indexing services display "Vincent Lariviere" without accents; I use the accented forms "Vincent Larivière" and "Florence d'Alché-Buc" in the entry. The same applies to the accented names in BYOL, Barlow Twins, and Gretton et al.
- No source in this list is a placeholder, and no numerical claim is attributed to a source that was not inspected.

---

## 2. Notation, model, and task losses

### 2.1 Windows, encoder, projector, predictor

A training window contains \(T=8\) frames, sampled with frameskip 5, at \(224\times 224\) resolution. The encoder is a ViT-Tiny with patch size 14 and representation dimension \(d=192\). The history size is \(h=3\). Stage 4 uses one shared model for all four tasks and reports 8,990,716 parameters [Stage 4: `RESULTS.md`, line 48].

Write the batch of windows in batch-first form as

\[
X\in\mathbb{R}^{B\times T\times 3\times 224\times 224},\qquad
H = E_\theta(X)\in\mathbb{R}^{B\times T\times d},\qquad
Z = P_\phi(H)\in\mathbb{R}^{B\times T\times d}.
\]

Here \(H_{b,t}\) is the encoder CLS representation of frame \(t\) in window \(b\), and \(Z_{b,t}\) is the projected representation. The projector is a 192-2048-192 MLP with BatchNorm and GELU. The predictor is a shared action-conditioned Transformer core with a 192-2048-192 prediction projector. In the released shared model, the core has depth 2 and 4 heads [Release: `src/protocol.py`, lines 15-16; `src/model/shared_model.py`, lines 57-86, 144-159]. The paper's appendix table reports a six-block predictor; this is one of the paper-release differences discussed in Section 9.

Stage 4 uses one A40 per cell, `world_size=1`, `micro_batch=256`, and `global_batch=256` [Stage 4: `make_stage4_matrix.py`, lines 25-31]. The four-task sampler is balanced, so the 256-window global batch contains 64 windows per task. The released README states the same 64-per-task balance for the 4-GPU default [Release: `README.md`, lines 160-163]. For the regularizer, the global batch is the logical group. For CCM, all \(N=BT=2048\) frame-level samples in that group are pooled. For SIGReg, the empirical characteristic function is computed over the \(B=256\) windows at each frame separately.

Actions are padded to a shared maximum action dimension. Let \(A\in\mathbb{R}^{B\times T\times a_{\max}}\) be the padded action sequence and \(A^{\mathrm{prev}}\in\mathbb{R}^{B\times T\times a_{\max}}\) the padded previous-action sequence. The task's valid action dimension is \(d_a\), and a mask restricts the action loss to the first \(d_a\) coordinates. The action encoder maps the concatenation of current and previous actions to a shared embedding dimension.

### 2.2 Latent prediction loss

For each adjacent transition \(t\to t+1\), the predictor receives a causal history of at most \(h=3\) latent frames and the corresponding action embeddings. The released task loss implements the following equivalent of a sliding-window predictor [Release: `src/engine.py`, lines 136-163]:

```python
contexts = torch.cat([z[:, i:i+prefix] for i in starts])
actions = torch.cat([act[:, i:i+prefix] for i in starts])
raw = model.predictor(contexts, actions)
projected = model.pred_proj(raw.flatten(0, 1)).reshape_as(raw)
if model.predict_residual:
    projected = projected + contexts
windows = projected.split(len(z), 0)
prediction = torch.cat([windows[0]] + [p[:, -1:] for p in windows[1:]], 1)
pred = (prediction.float() - z[:, 1:].float()).square().mean((1, 2))
```

Here `prefix = min(history_size, T - 1) = 3`. The first window predicts the first three transitions in one call; each later window predicts one further transition from the most recent three frames. The result is a prediction \(\hat Z_{b,t}\) for each target \(t=1,\dots,T-1\). The per-window prediction loss is

\[
\mathcal{L}_{\mathrm{pred}}(b)
=
\frac{1}{(T-1)d}
\sum_{t=1}^{T-1}
\left\|\hat Z_{b,t}-Z_{b,t}\right\|_2^2,
\qquad
\mathcal{L}_{\mathrm{pred}}
=
\frac{1}{B}\sum_{b=1}^{B}\mathcal{L}_{\mathrm{pred}}(b).
\]

The target latents are **not detached**. The code computes `prediction - z[:, 1:]` with both terms carrying gradients. Thus the encoder receives a gradient through both the prediction branch and the target branch. This is important for interpreting the collapse mechanism: the prediction loss can reduce error by moving targets and predictions together. Section 4 explains how SADL adds a gradient that the prediction loss and the endpoint regularizer lack.

Writing \(M=B(T-1)d\), the term-specific derivatives of the prediction loss are

\[
\frac{\partial\mathcal{L}_{\mathrm{pred}}}{\partial \hat Z_{b,t}}
=
\frac{2}{M}\left(\hat Z_{b,t}-Z_{b,t}\right),
\qquad
\frac{\partial\mathcal{L}_{\mathrm{pred}}}{\partial Z_{b,t}}
=
-\frac{2}{M}\left(\hat Z_{b,t}-Z_{b,t}\right)
+
\text{context-Jacobian terms}.
\]

The second expression is the direct target-slot gradient. The additional context-Jacobian terms arise because the same latents also serve as predictor inputs; they are the usual backpropagation through the predictor. The absence of a stop-gradient on the target is the key point: the direct target-slot term is present.

The prediction projector has no residual connection in the released 4-task config (`predict_residual: false`), so \(\hat Z\) is the projected predictor output. The action encoder, predictor core, and prediction projector are shared across tasks.

### 2.3 INTACT action and goal losses

INTACT adds two action objectives on top of latent prediction [Paper: Appendix C.1; Release: `src/model/config/train/intact_goal.yaml`, lines 40-51; `src/model/train.py`, lines 84-119; `src/engine.py`, lines 164-178]. For a window with latents \(Z_{b,0},\dots,Z_{b,T-1}\), define two intents for every \(t=0,\dots,T-2\):

\[
m^{\mathrm{loc}}_{b,t}=Z_{b,t+1}-Z_{b,t},
\qquad
m^{\mathrm{goal}}_{b,t}=\operatorname{sg}(Z_{b,T-1})-Z_{b,t}.
\]

The local intent is the observed successor displacement. The goal intent is the displacement from the current latent to the terminal latent, with the terminal latent stop-gradiented. The code constructs them as follows [Release: `src/model/train.py`, lines 100-118]:

```python
current = embeddings[:, local_start:-1]
successor = embeddings[:, local_start + 1:]
local = successor - current
deployment_current = embeddings[:, goal_start:-1]
goal = embeddings[:, -1:].detach().expand_as(deployment_current)
displacement = goal - deployment_current
if intent_mode == "waypoint":
    ...
else:
    deployment = displacement
```

The released config uses `intent_mode: goal_displacement`, so no division by the number of remaining steps is applied. The selected `SharedActor` uses four-slot features \([z,m,z\odot m,q]\), where \(q\) is an action query produced by the shared core, and an MLP head with layer normalization and GELU [Release: `src/model/shared_model.py`, lines 105-125]. The same shared actor maps \((Z_{b,t},m_{b,t},A^{\mathrm{prev}}_{b,t})\) to a diagonal Gaussian action distribution with mean \(\mu_{b,t}\) and log standard deviation \(s_{b,t}\):

\[
(\mu_{b,t}, s_{b,t}) = f_\theta\!\left(Z_{b,t}, m_{b,t}, e(A^{\mathrm{prev}}_{b,t})\right),
\qquad
s_{b,t}\in[-5,2].
\]

Actions are normalized with the task's action mean and standard deviation before they enter the network and the loss; the official export stores these statistics in `action_stats.json`. The NLL is therefore computed in normalized action coordinates. The actor's action dimension is masked to the task's valid coordinates.

The Gaussian negative log-likelihood for a target action \(a\in\mathbb{R}^{d_a}\) is

\[
\ell_{\mathrm{NLL}}(a;\mu,s)
=
\frac{1}{d_a}\sum_{j=1}^{d_a}
\frac{1}{2}
\left[
(a_j-\mu_j)^2 e^{-2s_j}
+
2s_j
\right].
\]

The code implements the per-element form and masks invalid action dimensions [Release: `src/engine.py`, lines 169-176; `src/model/jepa.py`, lines 199-205]:

```python
nll = .5 * ((target - mean).square() * torch.exp(-2 * log_std) + 2 * log_std)
nll = ((nll * mask[:, None]).sum(-1) / dimensions[:, None]).mean(1)
mae = (((target - mean).abs() * mask[:, None]).sum(-1) / dimensions[:, None]).mean(1)
local_nll, goal_nll = nll.chunk(2)
```

For one action coordinate, with \(s=\log\sigma\), the derivatives of the NLL are

\[
\frac{\partial \ell}{\partial \mu}
=
(\mu-a)e^{-2s},
\qquad
\frac{\partial \ell}{\partial s}
=
1-(a-\mu)^2e^{-2s}.
\]

The first derivative is the standard Gaussian score; the second compares the squared standardized residual to one. Because the actor clamps \(s\) to \([-5,2]\), the derivative with respect to the pre-clamp log-standard-deviation output is zero outside the clamp. The code averages these per-coordinate terms over valid action dimensions and over time. The local and goal terms differ only in the intent supplied to the actor; the gradients through the actor parameters are shared.

The local and goal NLLs are computed by passing the two intents through the same actor, concatenated along the batch dimension. The two per-window losses are averaged over the \(T-1\) transitions and valid action coordinates. The INTACT action loss is

\[
\mathcal{L}_{\mathrm{action}}
=
\lambda_{\mathrm{loc}}\mathcal{L}_{\mathrm{loc}}
+
\lambda_{\mathrm{goal}}\mathcal{L}_{\mathrm{goal}},
\qquad
\lambda_{\mathrm{loc}}=0.1,\quad
\lambda_{\mathrm{goal}}=0.05.
\]

The forward-prediction weight is \(\lambda_{\mathrm{fwd}}=1.0\). The total INTACT task loss is

\[
\mathcal{L}_{\mathrm{task}}^{\mathrm{INTACT}}
=
\lambda_{\mathrm{fwd}}\mathcal{L}_{\mathrm{pred}}
+
\lambda_{\mathrm{loc}}\mathcal{L}_{\mathrm{loc}}
+
\lambda_{\mathrm{goal}}\mathcal{L}_{\mathrm{goal}}.
\]

For LeWM, the released training path zeroes both action weights [Release: `src/train_mixed.py`, lines 85-89]:

```python
if c['objective'] == 'lewm':
    # LeWM objective: latent prediction only (SIGReg/SADL unchanged); no intent/actor loss.
    cfg.loss.intent.local_weight = 0.0
    cfg.loss.intent.goal_weight = 0.0
```

Thus

\[
\mathcal{L}_{\mathrm{task}}^{\mathrm{LeWM}}
=
\lambda_{\mathrm{fwd}}\mathcal{L}_{\mathrm{pred}},
\qquad
\lambda_{\mathrm{fwd}}=1.0.
\]

The actor and action encoder are still instantiated in the shared model, and the code still executes the actor forward pass in `task_loss`, but the two action terms contribute zero loss. LeWM uses Pure-CEM planning; INTACT uses Direct control through the actor.

The asymmetry between the two intents is deliberate in the code: the local intent includes gradients through both \(Z_{b,t}\) and \(Z_{b,t+1}\), while the goal intent includes gradients through the current latent \(Z_{b,t}\) but not through the terminal latent \(Z_{b,T-1}\). The target actions themselves are data and carry no gradient.

### 2.4 Total objective and optimizer

The endpoint regularizer is SIGReg on \(Z\), denoted \(D(Z)\). The SADL bridge is a function of \(H\) and \(\operatorname{sg}(Z)\), denoted \(S(H,\operatorname{sg}(Z))\). The full objective is

\[
\mathcal{L}
=
\mathcal{L}_{\mathrm{task}}
+
\lambda_D D(Z)
+
\lambda_S S(H,\operatorname{sg}(Z)).
\]

For a baseline cell, \(\lambda_S=0\) and the objective reduces to the task loss plus the Demand Regularizer. Stage 4 uses \(\lambda_D=0.015\) and \(\lambda_S\in\{0,0.01\}\) [Stage 4: `make_stage4_matrix.py`, lines 34-39]. The paper's control configuration reports \(\lambda_D=0.03\) for SIGReg and \(\lambda_S=0.01\) [Paper: Appendix B.5]. This difference is discussed in Section 9.

The released trainer uses AdamW with learning rate \(5\times 10^{-4}\), weight decay \(10^{-3}\), gradient clipping at global norm 1.0, and a cosine schedule with 1% linear warmup [Release: `src/protocol.py`, lines 7-16; `src/train_mixed.py`, lines 254-255]. With bias-corrected first and second moments, the update is

\[
m_t=\beta_1 m_{t-1}+(1-\beta_1)g_t,
\qquad
v_t=\beta_2 v_{t-1}+(1-\beta_2)g_t^2,
\]

\[
\hat m_t=\frac{m_t}{1-\beta_1^t},
\qquad
\hat v_t=\frac{v_t}{1-\beta_2^t},
\qquad
\theta_t=\theta_{t-1}-\eta_t\left(
\frac{\hat m_t}{\sqrt{\hat v_t}+\epsilon_0}
+
\lambda_{\mathrm{wd}}\theta_{t-1}
\right),
\]

with PyTorch AdamW defaults \(\beta_1=0.9\), \(\beta_2=0.999\), and \(\epsilon_0=10^{-8}\). The trainer uses `fused=True` [Release: `src/train_mixed.py`, lines 254-255] and BF16 autocast for the forward and backward passes, with FP32 weights and optimizer state [Release: `docs/TRAINING.md`, line 56; Stage 4: `PROTOCOL.md`, line 38].

Let \(S\) be the number of optimizer steps and \(W=\max(1,\lfloor 0.01S\rfloor)\) the warmup length. The learning rate at step \(s\), for \(s=0,\dots,S-1\), is

\[
\eta_s=
\begin{cases}
\eta_0\dfrac{s}{W}, & s<W,\\[6pt]
\eta_0\dfrac{1}{2}\left(1+\cos\left(\pi\dfrac{s-W}{S-W}\right)\right), & s\ge W,
\end{cases}
\qquad
\eta_0=5\times10^{-4}.
\]

For Stage 4, \(S=22{,}782\), so \(W=227\). The first update has learning rate 0, step 227 has the full \(5\times10^{-4}\), and the last scheduled step has learning rate about \(2.43\times10^{-12}\). The released code computes the learning rate before each optimizer step and applies global-norm clipping before `optimizer.step()` [Release: `src/train_mixed.py`, lines 304-331].

The paper's four-task configuration reports 5,695 optimizer updates per epoch, whereas the release and Stage 4 report 22,782. The next sections use Stage 4's step count unless the paper's setup is explicitly under discussion.

---

## 3. SIGReg as implemented

### 3.1 The empirical characteristic function and the Epps-Pulley statistic

For a real random variable \(X\), the characteristic function is

\[
\varphi_X(s)=\mathbb{E}\left[e^{isX}\right],
\]

and its empirical counterpart for samples \(x_1,\dots,x_N\) is

\[
\widehat{\varphi}_N(s)=\frac{1}{N}\sum_{n=1}^N e^{isx_n}
=
C_N(s)+iS_N(s),
\qquad
C_N(s)=\frac{1}{N}\sum_{n=1}^N\cos(sx_n),
\quad
S_N(s)=\frac{1}{N}\sum_{n=1}^N\sin(sx_n).
\]

The standard normal target has characteristic function \(\varphi_0(s)=e^{-s^2/2}\). The Epps-Pulley family compares the empirical characteristic function with this target in a weighted \(L_2\) norm [14]:

\[
T_N
=
N\int_{-\infty}^{\infty}
\left|\widehat{\varphi}_N(s)-\varphi_0(s)\right|^2 w(s)\,ds.
\]

LeJEPA uses this test as the univariate goodness-of-fit statistic inside SIGReg [13]. For a finite set of random unit directions \(\mathcal{A}=\{v_1,\dots,v_K\}\subset\mathbb{S}^{d-1}\), SIGReg is

\[
\operatorname{SIGReg}_{T}(\mathcal{A},\{Z_b\}_{b=1}^B)
=
\frac{1}{K}\sum_{j=1}^K
T\!\left(\{v_j^\top Z_b\}_{b=1}^B\right).
\]

LeJEPA averages over directions rather than maximizing over them, because a maximum would produce sparse gradients. Matching all one-dimensional projections is motivated by the Cramer-Wold principle: a distribution on \(\mathbb{R}^d\) is determined by its one-dimensional projections. The finite-\(K\) version is a sketch of that principle.

### 3.2 The released random projections and quadrature

The SADL release uses a specific implementation of this idea [Release: `src/model/module.py`, lines 15-43; `src/engine.py`, lines 60-63]. The regularizer is instantiated as `SIGReg(knots=17, num_proj=1024)`. The input is `projected_latents`, which has shape \((T,B,d)\). At each frame \(t\), the empirical characteristic function is computed over the \(B\) windows, not over all \(BT\) samples.

The code is:

```python
class SIGReg(nn.Module):
    """Sketch Isotropic Gaussian Regularizer."""

    def __init__(self, knots: int = 17, num_proj: int = 1024) -> None:
        super().__init__()
        self.num_proj = num_proj
        t = torch.linspace(0, 3, knots, dtype=torch.float32)
        dt = 3 / (knots - 1)
        weights = torch.full((knots,), 2 * dt, dtype=torch.float32)
        weights[[0, -1]] = dt
        window = torch.exp(-t.square() / 2)
        self.register_buffer("t", t)
        self.register_buffer("phi", window)
        self.register_buffer("weights", weights * window)

    def forward(self, proj: torch.Tensor) -> torch.Tensor:
        # Compute the statistic in fp32 so bf16 training remains numerically valid.
        proj32 = proj.float()
        directions = torch.randn(
            proj32.size(-1), self.num_proj, device=proj.device, dtype=torch.float32
        )
        directions = directions / directions.norm(p=2, dim=0).clamp_min(1e-8)
        x_t = (proj32 @ directions).unsqueeze(-1) * self.t
        error = (
            (x_t.cos().mean(-3) - self.phi).square()
            + x_t.sin().mean(-3).square()
        )
        statistic = (error @ self.weights) * proj32.size(-2)
        return statistic.mean().to(dtype=proj.dtype)
```

The code uses \(K=1024\) unit directions drawn from an isotropic Gaussian and normalized to unit Euclidean norm. The grid is

\[
s_k = k\Delta,\qquad k=0,\dots,16,\qquad \Delta=\frac{3}{16}=0.1875.
\]

The target characteristic function and the Gaussian window are both \(e^{-s^2/2}\). The quadrature weights are the trapezoid weights on \([0,3]\), doubled because the integrand is even, and multiplied by the Gaussian window. Explicitly, define

\[
\omega_k=
\begin{cases}
\Delta e^{-s_k^2/2}, & k=0,16,\\
2\Delta e^{-s_k^2/2}, & k=1,\dots,15.
\end{cases}
\]

These weights implement \(2\) times the trapezoidal approximation of \(\int_0^3(\cdot)e^{-s^2/2}\,ds\), which is the trapezoidal approximation of \(\int_{-3}^{3}(\cdot)e^{-s^2/2}\,ds\).

For frame \(t\), direction \(v_j\), and grid point \(s_k\), let

\[
u_{t,b,j}=v_j^\top Z_{t,b},
\]

\[
\widehat{\varphi}_{t,j}(s)
=
\frac{1}{B}\sum_{b=1}^B e^{isu_{t,b,j}}
=
C_{t,j}(s)+iS_{t,j}(s),
\]

and

\[
g_{t,j}(s)
=
\left|\widehat{\varphi}_{t,j}(s)-e^{-s^2/2}\right|^2
=
\left(C_{t,j}(s)-e^{-s^2/2}\right)^2
+
S_{t,j}(s)^2.
\]

Then the exact released statistic is

\[
D_{\mathrm{code}}(Z)
=
\frac{B}{TK}
\sum_{t=1}^{T}
\sum_{j=1}^{K}
\sum_{k=0}^{16}
\omega_k\,g_{t,j}(s_k).
\]

The factor \(B\) comes from `proj32.size(-2)`; the average over \(T\) and \(K\) comes from `statistic.mean()`. This is a finite-sample, finite-direction, finite-quadrature approximation to

\[
B\int_{-3}^{3}
\left|\widehat{\varphi}_{t,j}(s)-e^{-s^2/2}\right|^2
e^{-s^2/2}\,ds.
\]

The truncation at \(s=3\) and the use of 17 knots are implementation choices. The Gaussian window at the endpoint is \(e^{-4.5}\approx 0.0111\), so the omitted tail is small but not zero. The LeJEPA illustrative listing uses the wider interval \([-5,5]\) and 256 slices; SADL uses \(K=1024\) and the half-interval \([0,3]\) with symmetry doubling [13, Release: `src/model/module.py`, lines 21-28].

SIGReg is applied to the raw projected latents. It does not standardize each coordinate before comparing the empirical characteristic function to the standard normal target. In the released configuration, it therefore encourages zero mean and unit variance in the projected representation, as well as Gaussian shape and decorrelation.

### 3.3 The zero-input reference \(D_0\)

CCM needs the output regularizer evaluated at the all-zero endpoint. The code caches this value from a shape-matched zero input, with the RNG forked so that the reference evaluation does not disturb training randomness [Release: `src/model/collapse_study/regularizers.py`, lines 561-594]. For SIGReg this reference has a closed form.

At \(Z=0\), every projection is zero, so \(C_{t,j}(s)=1\) and \(S_{t,j}(s)=0\). Therefore

\[
g_0(s)=\left(1-e^{-s^2/2}\right)^2.
\]

The direction and frame averages are irrelevant because \(g_0\) is the same for every direction and frame. Hence

\[
D_0
=
B\sum_{k=0}^{16}\omega_k
\left(1-e^{-s_k^2/2}\right)^2.
\]

For the Stage 4 per-frame batch size \(B=256\) and the released quadrature, this gives

\[
D_0 = 102.924180411306\ldots
\]

[Derived from the weights and target in the released `SIGReg`]. For other per-frame batch sizes, \(D_0\) scales linearly with \(B\). For example, \(D_0=25.7310\ldots\) for \(B=64\). The cache is invalidated when the logical group shape changes.

The recorded Stage 4 SIGReg values are on the order of \(1.0\), far below this \(D_0\). Thus the demand readout \(1-D(Z)/D_0\) is close to one in the recorded diagnostics, and \(D_0\) is not a near-boundary value in this run. The value is large because the Epps-Pulley statistic scales with sample count \(B\) and its error is integrated over the frequency grid.

### 3.4 Gradient of the Epps-Pulley integrand

The statistic is differentiable with respect to the projections. For one frame, direction, and frequency \(s\),

\[
g(s)=\left(C(s)-\varphi_0(s)\right)^2+S(s)^2.
\]

For one sample \(b\), with \(u_b=v^\top z_b\),

\[
\frac{\partial C(s)}{\partial u_b}
=
-\frac{s}{B}\sin(su_b),
\qquad
\frac{\partial S(s)}{\partial u_b}
=
\frac{s}{B}\cos(su_b).
\]

Therefore

\[
\frac{\partial g(s)}{\partial u_b}
=
\frac{2s}{B}
\left[
S(s)\cos(su_b)
-
\left(C(s)-\varphi_0(s)\right)\sin(su_b)
\right].
\]

With the quadrature weights and direction vectors held fixed in a forward pass,

\[
\frac{\partial D_{\mathrm{code}}}{\partial Z_{t,b}}
=
\frac{B}{TK}
\sum_{j=1}^{K}
\sum_{k=0}^{16}
\omega_k
\frac{\partial g_{t,j}(s_k)}{\partial u_{t,b,j}}
\,v_j.
\]

The target \(\varphi_0\), the weights, and the random directions are constants for the backward pass. The directions are resampled each step. In the released training engine, the RNG is forked and seeded with `seed + 1_000_000 + step` before the regularizer call, so directions are shared across logical groups and ranks at a given step while the underlying data and dropout streams remain independent [Release: `src/engine.py`, lines 191-198]. This reduces variance from differing directions across ranks, but it does not turn the finite-\(K\) estimate into the exact full-direction average.

LeJEPA proves boundedness and bounded curvature for the Epps-Pulley statistic in the one-dimensional projected problem [13]. The boundedness of the cosine and sine terms is visible in the expression above. The finite-sample estimate has an \(O(1/N)\) bias from the empirical characteristic function, which LeJEPA discusses [13]. Here \(N=B=256\) for SIGReg, not \(N=BT=2048\).

The exact integral of the Epps-Pulley statistic over the full real line can be written as a kernel maximum mean discrepancy with a Gaussian kernel [13, 15]. The released code uses a 17-point quadrature and random projections, so it is a finite approximation to that integral. The connection is conceptual and diagnostic; the code does not compute an exact MMD.

---

## 4. CanonicalCapacityMatching as implemented

### 4.1 The selected mode and sample alignment

The released engine instantiates CCM in the `reference_excitation_free_energy` mode [Release: `src/engine.py`, lines 58-63]:

```python
self.regularizer = CanonicalCapacityMatching(
    SIGReg(knots=17, num_proj=1024),
    output_weight=contract['sigreg_weight'], bridge_weight=contract['sadl_weight'],
    ridge=1e-3, snr=9.0, mode='reference_excitation_free_energy', demand_alpha=0.5)
```

Thus the output regularizer is SIGReg, the output weight is \(\lambda_D\), the bridge weight is \(\lambda_S\), the ridge coefficient is \(\rho=10^{-3}\), the finite-SNR parameter is \(\gamma=9\), and the demand interpolation is \(\alpha=1/2\). The class has many ablation modes; only this mode is used by the released training path and Stage 4.

CCM receives `h_cls` with shape \((B,T,d_H)\) and `projected_latents` with shape \((T,B,d_Z)\). The helper transposes the projected latents back to batch-first order and flattens matching \((b,t)\) pairs [Release: `src/model/collapse_study/regularizers.py`, lines 160-176]:

```python
z_batch_first = projected_latents.transpose(0, 1)
return (
    h_cls.reshape(-1, h_cls.size(-1)).float(),
    z_batch_first.reshape(-1, z_batch_first.size(-1)).float(),
)
```

For Stage 4, \(N=BT=256\times 8=2048\), \(d_H=d_Z=192\). The covariance calculations use the population denominator \(N\), not \(N-1\):

\[
\mu_U=\frac{1}{N}\sum_{n=1}^N U_n,
\qquad
\bar U_n=U_n-\mu_U,
\qquad
\Sigma_U=\frac{1}{N}\bar U^\top\bar U.
\]

The uncentered mean energy per coordinate is

\[
e_U=\max\left\{\frac{\|U\|_F^2}{Nd_U},\,\epsilon\right\},
\qquad
\epsilon=10^{-6}.
\]

A shared component lowers the fraction of energy in centered sample variation:

\[
f_U=\frac{\operatorname{tr}(\Sigma_U)}{d_U e_U}.
\]

### 4.2 Excitation capacity

The excitation score measures whether \(U\) has sample variation across many directions. The release implements

\[
F_{\mathrm{exc}}(U)
=
\operatorname{clip}\!\left(
\frac{
\log\det\left(I_d+\gamma\Sigma_U/e_U\right)
}{
d\log(1+\gamma)
},
0,1
\right),
\]

when \(N>d\), which holds for both \(H\) and \(Z\) in Stage 4 [Release: `src/model/collapse_study/regularizers.py`, lines 362-407]. The paper writes the denominator as \(m_U\log(1+\gamma d_U/m_U)\) with \(m_U=\min(d_U,N-1)\); for \(N>d_U\), \(m_U=d_U\), so the two forms agree. In Stage 4, \(N=2048\) and \(d_U=192\).

The code normalizes by the uncentered energy \(e_U\), not by \(\operatorname{tr}(\Sigma_U)\). This is what makes the score sensitive to a large batch mean: if a shared component consumes most of the feature energy, \(e_U\) is large relative to \(\Sigma_U\), and \(F_{\mathrm{exc}}\) falls. The score is zero when the centered covariance is zero and one when the centered covariance is as isotropic as the rank permits. For a rank-\(r\) representation with equal nonzero eigenvalues, the score is bounded by a function of \(f_U\).

The returned diagnostics include `input_centered_energy_fraction`, which is exactly \(f_U\). In Stage 4's recorded training diagnostics, the capacity gap and canonical capacity are reported, but \(F_{\mathrm{exc}}\) itself is not included in `stage4_summary.json`.

The release also contains a `_marginal_capacity_fraction` helper that normalizes covariance by its mean diagonal variance instead of by uncentered energy. It is used for the `output_capacity` diagnostic and for other CCM modes. In `reference_excitation_free_energy`, the demand excitation term is **not** this marginal capacity; it is `output_excitation_capacity`, computed by `_relative_excitation_capacity_fraction` [Release: `regularizers.py`, lines 705-713, 774-779]. This distinction matters when reading the diagnostics: `output_capacity` and `output_excitation_capacity` are different scores.

### 4.3 Transmission capacity: regularized canonical correlations

The transmission score measures how much of the sample variation in \(H\) is linearly associated with \(Z\). It is a regularized canonical correlation construction [16]. Define the cross-covariance

\[
\Sigma_{HZ}=\frac{1}{N}\bar H^\top\bar Z.
\]

The code uses relative ridge scales

\[
\tau_H=\max\left\{\frac{\operatorname{tr}(\Sigma_H)}{d_H},\,\epsilon\right\},
\qquad
\tau_Z=\max\left\{\frac{\operatorname{tr}(\Sigma_Z)}{d_Z},\,\epsilon\right\},
\]

and regularized covariances

\[
A_H=\Sigma_H+\rho\tau_H I_{d_H},
\qquad
A_Z=\Sigma_Z+\rho\tau_Z I_{d_Z}.
\]

The whitened cross-covariance is

\[
K=A_H^{-1/2}\Sigma_{HZ}A_Z^{-1/2}.
\]

The code computes this without explicitly forming an inverse square root. It computes lower Cholesky factors \(A_H=L_HL_H^\top\) and \(A_Z=L_ZL_Z^\top\), then

\[
K=L_H^{-1}\Sigma_{HZ}L_Z^{-\top},
\]

using triangular solves [Release: `regularizers.py`, lines 218-229]. The singular values \(s_1\ge\cdots\ge s_r\) of \(K\) are the regularized canonical correlations. Equivalently, the squared singular values \(s_i^2\) are the generalized eigenvalues of the pencil

\[
\Sigma_{HZ}A_Z^{-1}\Sigma_{ZH}v=s^2A_Hv,
\]

or, equivalently, the ordinary eigenvalues of \(A_H^{-1}\Sigma_{HZ}A_Z^{-1}\Sigma_{ZH}\). The code computes the Gram matrix \(KK^\top\) or \(K^\top K\), whichever is smaller, and uses its eigenvalues [Release: `regularizers.py`, lines 230-243]. This is a canonical ridge construction, not a separate ridge regression solve. The code forms no regression coefficient matrix; it measures the whitened cross-covariance spectrum.

The transmission score is

\[
C(H,Z)
=
\operatorname{clip}\!\left(
\frac{
\log\det\left(I+\gamma KK^\top\right)
}{
r\log(1+\gamma)
},
0,1
\right),
\qquad
r=\min(d_H,d_Z).
\]

The paper writes \(F_{\mathrm{tr}}=\log\det(I+\gamma K^\top K)/(m\log(1+\gamma))\) with \(m=\min(d_H,d_Z,N-1)\). In Stage 4, \(N=2048>192\), so \(r=m=192\). The code's \(K\) is the Cholesky form of the paper's \(A_H^{-1/2}\Sigma_{HZ}A_Z^{-1/2}\); the nonzero spectra agree.

Three details matter for exact interpretation:

1. **Ridge scale is differentiable.** `scale_h` and `scale_z` are computed from the covariance diagonals, and the code does not detach `scale_h`. The paper notes that retaining the gradient of \(\tau_H\) avoids a false radial gradient that would reward inflating the norm of \(H\) when transmission is the active bottleneck [1, Appendix A.3].
2. **The channel score is not mutual information.** The class docstring explicitly says: "This second-order score is not the mutual information of the learned channel" [Release: `regularizers.py`, lines 198-200]. The normalization counts all coordinate modes, not only the active rank. A rank-\(r\) lossless channel approaches \(r/d\) as the ridge vanishes; a full-rank lossless channel approaches one only as the ridge vanishes.
3. **There is no data-processing theorem.** The `excitation_mincut_free_energy` docstring warns that "excitation eigenvalues and canonical correlation powers have different normalizations" and calls the construction "a data-processing-inspired proxy constraint, not a data-processing theorem" [Release: `regularizers.py`, lines 476-478]. The same caution applies to the selected mode: it is a geometric matching score, not a Shannon capacity bound.

The code computes the channel capacity using \(H\) with gradients and \(Z\) detached [Release: `regularizers.py`, lines 623-629]. Thus \(C(H,\operatorname{sg}(Z))\) can send gradients into the encoder through both \(\Sigma_H\) and \(\Sigma_{HZ}\), but not into the projector through the target side.

### 4.4 Demand capacity

The demand capacity is built from two endpoint quantities: how well the Demand Regularizer is satisfied, and how much sample variation the endpoint currently carries. The code computes the output loss

\[
D(Z)=\operatorname{SIGReg}(Z)
\]

with gradients, then evaluates the zero-input reference \(D_0\) and constructs detached quantities [Release: `regularizers.py`, lines 630-648, 774-779]:

```python
output_energy_scale = self._collapse_reference(projected_latents)
output_health = torch.exp(-output_loss.float() / output_energy_scale).detach().clamp(0.0, 1.0)
output_free_energy = (output_loss.float() / output_energy_scale).detach()
...
external_demand = (1.0 - output_free_energy).clamp(0.0, 1.0)
attainable_demand = output_excitation_capacity
target_health = (
    external_demand.pow(1.0 - self.demand_alpha)
    * attainable_demand.pow(self.demand_alpha)
)
```

In notation:

\[
q_{\mathrm{reg}}
=
\operatorname{clip}\!\left(1-\frac{D(Z)}{D_0},0,1\right),
\qquad
q_{\mathrm{exc}}
=
F_{\mathrm{exc}}(\operatorname{sg}Z),
\]

\[
q
=
q_{\mathrm{reg}}^{1-\alpha}q_{\mathrm{exc}}^{\alpha},
\qquad
\alpha=\frac{1}{2}.
\]

The code's `external_demand` is \(q_{\mathrm{reg}}\), `attainable_demand` is \(q_{\mathrm{exc}}\), and `target_health` is \(q\). Both \(q_{\mathrm{reg}}\) and \(q_{\mathrm{exc}}\) are detached. The graph of \(q\) is therefore a constant during the backward pass at the current step. The output term \(D(Z)\) is not detached and still sends its own gradient into \(Z\).

Because \(D_0\) is the value at \(Z=0\) and not necessarily the maximum of \(D\), the clamp means \(q_{\mathrm{reg}}=0\) whenever \(D(Z)\ge D_0\). At the all-zero endpoint, \(D(Z)=D_0\) and \(q_{\mathrm{reg}}=0\). If an endpoint has a larger regularizer energy than the zero endpoint, the code also sets \(q_{\mathrm{reg}}=0\). In Stage 4, recorded \(D(Z)\) values are about 1.0 against \(D_0\approx 102.9\), so this upper-boundary clamp is not active. The `output_health` exponential is logged but is not used to build \(q\) in this mode; the selected branch uses the linear `external_demand`.

The demand is a geometric mean. It is high only when both the endpoint regularizer is satisfied and the endpoint carries sample variation. This is the paper's \(q=\sqrt{q_{\mathrm{reg}}q_{\mathrm{exc}}}\) with \(\alpha=1/2\). The interpolation exponent is a fixed design choice; the code supports a general `demand_alpha` in \([0,1]\), and all reported SADL control experiments use \(0.5\).

### 4.5 Supply capacity and the one-sided bridge

The supply capacity is the weaker of the two upstream terms:

\[
k_{\mathrm{exc}}=F_{\mathrm{exc}}(H),
\qquad
k_{\mathrm{tr}}=C(H,\operatorname{sg}Z),
\qquad
k=\min\{k_{\mathrm{exc}},k_{\mathrm{tr}}\}.
\]

The code computes `input_capacity` from \(H\), computes `capacity` from \(H\) and detached \(Z\), and takes the minimum [Release: `regularizers.py`, lines 664-675, 714-717]:

```python
path_capacity = input_capacity * capacity
...
mincut_capacity = torch.minimum(input_capacity, capacity)
...
bridge_supply = mincut_capacity
```

The selected mode uses the min-cut, not the serial path product. The serial path `path_capacity` is retained for diagnostics and for other modes. The min-cut means that both the encoder's excitation and its transmission must meet demand; the weaker one is the active bottleneck.

The bridge gap is

\[
\Delta
=
\left[
\log(q+\epsilon)-\log(k+\epsilon)
\right]_+
=
\left[
\log\frac{q+\epsilon}{k+\epsilon}
\right]_+,
\]

and the Supply Regularizer is

\[
S(H,\operatorname{sg}Z)=\Delta^2.
\]

The code is [Release: `regularizers.py`, lines 780-788, 836-843]:

```python
path_demand_free_energy = -torch.log(target_health + self.eps)
bridge_supply = (
    input_capacity
    if self.mode == "reference_excitation_only_free_energy"
    else mincut_capacity
)
capacity_gap = F.relu(
    -torch.log(bridge_supply + self.eps) - path_demand_free_energy
)
...
bridge_loss = capacity_gap.square()
...
weighted_bridge = self.bridge_weight * bridge_loss
loss = weighted_output + weighted_bridge
```

The bridge is exactly zero when \(k\ge q\). It is also zero at complete output collapse, because \(q_{\mathrm{reg}}=0\) gives \(q=0\) and \(\Delta=0\) (with the \(\epsilon\) floor making the ratio at most one). The term is one-sided: if supply exceeds demand, there is no penalty. The `bridge_active` diagnostic is

\[
\mathrm{bridge\_active}=\mathbf{1}\{\Delta>0\}.
\]

The paper reports that across 25,396 audited capacity records, excitation was the bottleneck in every case [1, Appendix C.1]. If that pattern holds in Stage 4, the min-cut reduces to \(k=k_{\mathrm{exc}}\) and the bridge is effectively an excitation bridge. The Stage 4 summary does not record the two supply branches separately, so I cannot verify that pattern from the summary alone.

The bridge weight is \(\lambda_S=0.01\) in the SADL cells and \(0\) in the baseline cells. However, the code still computes and logs `bridge_active` and `capacity_gap` when \(\lambda_S=0\), because those diagnostics are part of the regularizer's return value. Stage 4 reports `bridge_active: 1.0` for both baseline and SADL cells [Stage 4: `stage4_summary.json`]. In the baseline cells, this means only that the diagnostic gap was positive; it does not mean that a bridge gradient was applied. The baseline's `capacity_gap` is a diagnostic, not a treatment effect.

### 4.6 Gradients, stop-gradients, and the min-cut

The regularized objective at a training step is

\[
\mathcal{L}
=
\mathcal{L}_{\mathrm{task}}
+
\lambda_D D(Z)
+
\lambda_S S(H,\operatorname{sg}Z).
\]

Because \(q\), \(D_0\), and \(Z\) are detached in the bridge term, the bridge contributes no gradient to the projector and no gradient to \(q\). Its gradient is carried by \(k\) into \(H\):

\[
\frac{\partial \mathcal{L}}{\partial H}
=
\lambda_D\frac{\partial D(Z)}{\partial H}
+
\lambda_S\,\mathbf{1}\{\Delta>0\}
\left(
-\frac{2\Delta}{k+\epsilon}
\right)
\frac{\partial k}{\partial H}.
\]

The negative sign in front of \(2\Delta/(k+\epsilon)\), combined with gradient descent, increases \(k\) when supply is short. The active branch of the min-cut determines \(\partial k/\partial H\):

\[
\frac{\partial k}{\partial H}
=
\begin{cases}
\partial F_{\mathrm{exc}}(H)/\partial H, & k_{\mathrm{exc}}<k_{\mathrm{tr}},\\
\partial C(H,\operatorname{sg}Z)/\partial H, & k_{\mathrm{tr}}<k_{\mathrm{exc}},\\
\text{a subgradient}, & k_{\mathrm{exc}}=k_{\mathrm{tr}}.
\end{cases}
\]

If \(\Delta=0\), the ReLU subgradient is zero and the bridge is inactive. The bridge cannot lower \(q\); it can only raise \(k\). The Demand Regularizer \(D(Z)\), on the other hand, continues to send its gradient into \(Z\) and through the projector into \(H\). Future steps can change \(q\) as \(D(Z)\) and endpoint excitation change, but that dependence is not differentiated through the bridge at the current step.

The excitation gradient has a useful closed form. Let \(A=I_d+\gamma\Sigma_U/e_U\), let \(M=A^{-1}\), and let \(e_U\) be unfloored. For \(N>d\),

\[
\nabla_U F_{\mathrm{exc}}(U)
=
\frac{1}{d\log(1+\gamma)}
\left[
\frac{2\gamma}{Ne_U}\bar U M
-
\frac{2\left(d-\operatorname{tr}M\right)}{Ne_U d}U
\right].
\]

I verified this expression against central finite differences of the released \(F_{\mathrm{exc}}\) formula on a random \(12\times 5\) matrix; the maximum absolute error was below \(10^{-9}\). The two terms cancel in the inner product with \(U\):

\[
\left\langle \nabla_U F_{\mathrm{exc}}(U),U\right\rangle=0,
\]

which is the expected consequence of scale invariance when the energy floor is inactive. The first term contains \(M=A^{-1}\), so it weights directions with small regularized eigenvalues more heavily. This is the sense in which the excitation gradient acts like a spectral equalization term. The second term is the radial contribution induced by the uncentered energy normalization; it is required for the exact scale-invariant gradient even though the net radial component vanishes. Both \(F_{\mathrm{exc}}\) and \(C\) are clipped to \([0,1]\); the gradient is zero when the pre-clip value saturates. The recorded Stage 4 canonical capacities (0.385 to 0.650) are interior, so the clip is not binding on those values.

The transmission gradient \(\partial C/\partial H\) is obtained by automatic differentiation through the covariance, Cholesky, triangular solves, Gram matrix, and `slogdet`. The code does not detach the \(H\)-side ridge scale. The \(Z\)-side covariance and cross-covariance enter \(K\) through detached \(Z\), so the bridge can change the current \(H\) to improve alignment with the fixed target \(Z\), but it cannot move \(Z\) to meet \(H\).

A practical consequence is that the bridge is a **supply-side** constraint on the encoder. It does not add a new loss on \(Z\) and it does not introduce a new trainable module. The only new hyperparameter is \(\lambda_S\), with \(\alpha=1/2\), \(\rho=10^{-3}\), and \(\gamma=9\) fixed in the released control configuration.

### 4.7 Relation to CCA, ridge regression, and the information bottleneck

Hotelling's canonical correlation analysis [16] provides the linear-algebraic core. Hoerl and Kennard's ridge regression [17] provides the regularization idea. SADL uses a **canonical ridge** construction: the covariances are ridged before whitening, the generalized eigenvalues are the squared regularized canonical correlations, and the log-determinant sums a concave function of those eigenvalues. This is why the code can use Cholesky whitening and a Gram matrix instead of an explicit generalized eigenvalue solver.

The word "capacity" in SADL should not be read as Shannon mutual information. The code's own docstring says the score is not the mutual information of the learned channel, and the CCM class documentation repeatedly calls it a proxy. The information bottleneck literature [18] is a conceptual ancestor for the idea of trading compression against preserved information, but SADL does not optimize an IB Lagrangian, does not estimate a bottleneck variable, and does not compute a variational bound. Its excitation and transmission scores are finite-SNR normalized log-determinants of second-order statistics. The paper's claims about collapse and control are empirical claims about this geometric bridge, not consequences of an information-theoretic theorem.

The bridge's one-sided design also differs from generic intermediate-layer regularizers. A generic regularizer would add a fixed penalty to \(H\). SADL conditions the penalty on a target read from the detached endpoint and the active Demand Regularizer. This is the mechanism the paper calls demand-supply matching, and the mechanism that the baseline diagnostic's `capacity_gap` is intended to track.

---

## 5. How the losses combine and where the gradients go

The released 4-task trainer combines the task loss and the regularizer at the level of the shared model [Release: `src/engine.py`, lines 257-267]:

```python
h, z = model.visual(batch['pixels'], batch['position'])
task_loss, values = model.task_loss(z, batch, count)
result, all_h, all_z = model.regularization(h, z, step, batch['position'])
loss = task_loss + result['loss'] / world_size()
...
loss.backward()
```

For Stage 4, `world_size=1`, so the division has no effect. The regularizer result is the sum of the Demand Regularizer and the Supply Regularizer:

\[
\mathrm{result['loss']}
=
\lambda_D D(Z)
+
\lambda_S S(H,\operatorname{sg}Z).
\]

The task loss is the sum of the prediction loss and, for INTACT, the two action NLL terms. The complete Stage 4 objective is therefore

\[
\mathcal{L}
=
\lambda_{\mathrm{fwd}}\mathcal{L}_{\mathrm{pred}}
+
\mathbf{1}_{\mathrm{INTACT}}
\left(
\lambda_{\mathrm{loc}}\mathcal{L}_{\mathrm{loc}}
+
\lambda_{\mathrm{goal}}\mathcal{L}_{\mathrm{goal}}
\right)
+
\lambda_D D(Z)
+
\lambda_S S(H,\operatorname{sg}Z).
\]

For Stage 4, \(\lambda_{\mathrm{fwd}}=1.0\), \(\lambda_{\mathrm{loc}}=0.1\), \(\lambda_{\mathrm{goal}}=0.05\), \(\lambda_D=0.015\), \(\lambda_S\in\{0,0.01\}\), \(B=256\), \(T=8\), \(d=192\), \(N=2048\), \(K=1024\), \(\alpha=0.5\), \(\gamma=9\), \(\rho=10^{-3}\), and \(\epsilon=10^{-6}\).

A useful summary of gradient recipients is:

| Loss term | Gradient to \(H\) | Gradient to projector parameters | Gradient to predictor or actor | Stop-gradient or target detail |
|---|---|---|---|---|
| \(\mathcal{L}_{\mathrm{pred}}\) | Yes, through \(\hat Z\) and through target \(Z\) | Yes, through both paths | Yes, predictor | Target latents are live |
| \(\mathcal{L}_{\mathrm{loc}}\) | Yes, through current \(Z_t\) and successor \(Z_{t+1}\) | Yes | Yes, actor | Local intent is live |
| \(\mathcal{L}_{\mathrm{goal}}\) | Yes, through current \(Z_t\); no gradient through \(Z_{T-1}\) | Yes, through current \(Z_t\) | Yes, actor | Terminal latent is detached |
| \(\lambda_D D(Z)\) | Yes, through \(Z\) | Yes | No | SIGReg is applied per frame over \(B\) samples |
| \(\lambda_S S(H,\operatorname{sg}Z)\) | Yes, only through \(H\) | No | No | \(q\), \(D_0\), and the \(Z\) in the bridge are detached |

This table is the clearest way to see how SADL differs from the endpoint regularizer. The task loss and SIGReg can act on \(H\) through the projector, but the bridge adds a direct \(H\)-side gradient. The bridge cannot lower demand and cannot move the target \(Z\); it can only improve the supply side \(k\). The Demand Regularizer remains responsible for shaping the endpoint.

The released `train.py` contains an older `intact_forward` path with `joint_regularizer`, `paired_intent_action_loss`, and gradient-routing helpers. Stage 4, including the LeWM cells, uses `src/train_mixed.py` and `src/engine.py`, not that older single-baseline path. This matters when auditing code: the two paths define similar losses, but the exact training and logging code that produced Stage 4 is in `engine.py`.

---

## 6. Related work

### 6.1 Predictive representations and the collapse problem

Joint-Embedding Predictive Architectures learn by predicting the representation of a target from the representation of a context, rather than by reconstructing pixels. LeCun's position papers frame predictive world models and self-supervised learning as central routes toward machine intelligence [7, 8]. I-JEPA applies the predictive-representation idea to images with masked context and an exponential-moving-average target encoder [4]. V-JEPA extends feature prediction to video [5], and V-JEPA 2 scales the approach and adds action-conditioned post-training for planning [6]. The appeal is that the model can discard pixel-level detail while retaining task-relevant structure. The corresponding fragility is that a latent predictor can minimize its loss by making all representations similar. If the target and prediction collapse together, prediction error becomes small while the representation loses the distinctions needed for control.

The main JEPA world models considered in this paper differ in how they use the learned representation. LeWM trains a compact world model from raw pixels with a next-embedding prediction loss and a Gaussian distribution regularizer, and it plans with model-predictive control over candidate action sequences [2]. INTACT starts from a LeWM-style JEPA and adds a shared intent-to-action operator. It trains that operator on two intents: the observed local transition and a goal-directed displacement. In Direct mode, the operator maps a visual goal to an action plan without search [3]. The two models therefore exercise different parts of the system: LeWM relies on the predictor for CEM search, while INTACT relies on the actor for search-free control. A replication that observes different outcomes for the two models is not, by itself, evidence of an inconsistent effect. It may reflect different objectives, planners, and starting baselines.

### 6.2 How earlier methods handle collapse

Contrastive methods such as SimCLR use negative examples to push different images apart [11]. BYOL avoids explicit negatives through an online network, a target network, and a predictor [10]. VICReg adds explicit variance, invariance, and covariance terms so that embeddings do not collapse dimensionally [9]. Barlow Twins drives a cross-correlation matrix toward the identity, reducing redundancy across embedding coordinates [12]. These methods establish the central trade-off: a loss that only asks representations to agree can be satisfied by collapse, so some additional constraint on variance, covariance, or prediction asymmetry is needed.

SADL's diagnosis is different in emphasis. It argues that a constraint on the projected endpoint \(Z\) need not constrain the encoder representation \(H\) [1]. A BatchNorm projector subtracts the batch mean. A component shared by all inputs lies in the null space of the projector Jacobian, so the Demand Regularizer and the task loss, both evaluated at \(Z\), can have no gradient along that shared component. The endpoint can appear well constrained while the encoder loses sample variation. The paper reports this pattern from initialization, with sample variation carrying about 0.01% of the energy of \(H\) at initialization and the shared component remaining dominant after one epoch of endpoint-only training [1].

This diagnosis motivates SADL's one-sided bridge. The method keeps the chosen Demand Regularizer and task loss unchanged, reads a demand capacity from the detached endpoint, measures supply capacity at the encoder, and penalizes the encoder only when supply is insufficient [1]. It introduces no auxiliary networks or trainable parameters, and the released control configuration adds one weight, \(\lambda_S=0.01\), on top of the Demand Regularizer weight. The bridge is a complement to existing endpoint regularizers, not a replacement for them. This is why SADL can be combined with SIGReg, VISReg, or QQWorld in the paper's experiments.

The paper's main empirical claims are stronger than a single four-task comparison. Over ten random seeds, it reports a reduction in collapse rate from 50% to 0%; at epoch 1, encoder effective rank 3.4 to 6.4 times that of the baseline and latent prediction error 1/20 to 1/303 of the baseline; robustness as the SADL weight varies over orders of magnitude; joint four-task INTACT success above 95% under several Demand Regularizers; and consistent accuracy and stability gains on four image datasets [1]. These are claims about the full SADL program, not only about the two four-task cells in Stage 4. Stage 4 tests the joint four-task INTACT and LeWM SIGReg cells under a different layout and evaluation budget; it does not test the ten-seed collapse diagnostic, the image-classification claims, or the other Demand Regularizers.

### 6.3 SIGReg, characteristic functions, and the geometric lineage of CCM

SIGReg is LeJEPA's sketched isotropic Gaussian regularizer [13]. It projects embeddings onto random unit directions and applies a univariate goodness-of-fit test to each projection. The recommended test is the Epps-Pulley test, which measures a weighted \(L_2\) distance between the empirical characteristic function and the standard normal characteristic function [14]. The use of random projections is a computational sketch of the Cramer-Wold principle. LeJEPA proves boundedness and bounded curvature for the projected Epps-Pulley statistic and reports linear memory and time in the batch size [13]. When the Epps-Pulley integral is evaluated exactly, the slice objective is a kernel maximum mean discrepancy with a Gaussian kernel [13, 15]; the released code uses a finite quadrature, so the implemented quantity is a finite approximation.

CCM uses a different geometric toolkit. Its transmission term is a regularized canonical correlation between \(H\) and \(Z\) [16], with covariance ridge terms in the spirit of ridge regression [17]. Its excitation term is a normalized log-determinant of the covariance spectrum. The information bottleneck literature [18] provides a conceptual language for asking how much relevant information survives a bottleneck, but SADL does not optimize an information-bottleneck objective. The released code explicitly describes its capacity scores as second-order proxies, not mutual information or a data-processing theorem. This distinction is important for the paper: the bridge is a geometric supply constraint, and its empirical success or failure should be argued from the experiments, not from an information-theoretic guarantee.

The paper's control experiments use SIGReg as the Demand Regularizer, with VISReg and QQWorld as generalization checks. The SIGReg row is the relevant like-for-like comparison for Stage 4. The paper reports that excitation was the bottleneck in every audited capacity record, so the min-cut often coincides with the excitation term in practice [1, Appendix C.1]. A useful diagnostic for a follow-up run would be to log \(k_{\mathrm{exc}}\) and \(k_{\mathrm{tr}}\) separately to confirm whether that pattern also holds under the Stage 4 layout.

### 6.4 Why a four-task replication matters

The headline epoch-1 claim in the SADL paper is a joint four-task result. The published SIGReg cells are 28.2% to 95.6% for INTACT and 37.2% to 63.0% for LeWM in the paper's joint table, with broader ranges across Demand Regularizers [1]. These numbers come from a shared encoder trained on PushT, Cube, Reacher, and TwoRoom. The four-task setting is harder and more heterogeneous than single-task PushT: the shared encoder must represent four dynamics and action spaces, and the paper's baseline is correspondingly weaker in the joint setting.

An earlier from-scratch single-task PushT stage in this project did not find a SADL gain: INTACT moved from 91.43% to 92.38% and LeWM from 86.19% to 84.29% over seven seeds, with exact McNemar p-values of 0.754 and 0.644 [Stage 3: `stage-3-fromscratch/RESULTS.md`, lines 38-43]. That null does not adjudicate the headline claim, because the published claim concerns joint four-task training and because the single-task baselines were already high. The Stage 2b continuation from historical checkpoints likewise tested a different question: whether SADL helps an already strong checkpoint during short additional training [Stage 2b: `stage-2b-intact-lewm/RESULTS.md`]. It is not a from-scratch test of the initial-training claim. The toy regularization sweep is explicitly a separate research project [Project note: `TOY_SEPARATE_PROJECT.md`] and should not be pooled into either claim.

A four-task replication therefore matters for three reasons. First, it targets the exact regime in which the paper reports its largest gains. Second, it tests whether the claim survives a different hardware layout, a different optimizer-step budget, and a much smaller evaluation budget. Third, it separates the two models: INTACT and LeWM have different action objectives and planners, so a model-dependent result is a substantive finding rather than a nuisance. Stage 4 was designed for this purpose, with a protocol written before any Stage 4 resource was created [Stage 4: `PROTOCOL.md`, lines 1-6]. Its result is a qualified replication for LeWM and a ceiling result for INTACT, as detailed below.

### 6.5 Replication, negative results, and methodological context

Replication is not a binary success or failure. The methodological literature distinguishes exact numerical reproduction, conceptual replication under changed conditions, and extension to new settings. Large-scale replication projects in psychology found that many published effects did not reproduce at their original strength [21]. In machine learning, reproducibility work has emphasized that code availability alone is insufficient: independent reproduction depends on data splits, compute budgets, hyperparameters, evaluation protocols, and clear reporting [24, 25]. Pre-registration and pre-specified analysis plans reduce the room for undisclosed researcher degrees of freedom [22, 23]. The concern is not that every deviation is fatal. The concern is that post hoc selection of seeds, checkpoints, tasks, or metrics can make an unsupported result look significant.

These considerations shape how I read Stage 4. The protocol fixed the primary outcome (macro control success), the paired comparison, the seeds, and the evaluation budget before the run. All 12 cells were run to completion, including the two INTACT arms and the baseline arms. The evaluation includes every cell, not only the favorable ones. The negative INTACT result is reported alongside the positive LeWM result. The limitations are explicit: three training seeds, 30 evaluation episodes per task, one GPU per cell, and no 100-episode extension. A non-significant paired test at a high baseline is not evidence of equivalence, and a significant paired test at the episode level is not a population-level guarantee across seeds.

The paper-release discrepancies in Section 9 are themselves a reproducibility finding. The code release is a necessary object of study, but a paper's headline numbers may come from a different configuration than the release defaults. Reporting the release commit, the actual batch and step counts, and the weight values used is therefore part of the replication, not a distraction from it. The most useful next step is a direct comparison at the paper's reported configuration, not a re-labeling of the current result as a full replication.

---

## 7. Stage 4 results and statistical reanalysis

### 7.1 What was run

Stage 4 completed 12 cells: INTACT and LeWM, baseline and SADL, and training seeds 3072, 3073, and 3074. The baseline and SADL cells are matched by model, seed, data split, and evaluation episodes, and differ only in `sadl_weight` (0 for baseline, 0.01 for SADL). Each cell was trained from scratch for one epoch on the joint four-task mixture. One epoch was 22,782 optimizer steps at global batch 256, with 64 windows per task and 8 frames per window. The released model path and the portable `sadl_fast` fallback on A40 were used. All 12 cells completed; 48 task evaluations were run, one per cell and task. Each task evaluation used evaluation seeds 0, 1, and 42 with 10 episodes per seed, for 30 episodes per task and 360 paired episodes per model. INTACT used Direct control and LeWM used CEM. The four-task data were the official HDF5 files; Stage 4 reports 243 GiB on disk and SHA-256 matches to the Hugging Face LFS metadata. All 48 evaluations used `MUJOCO_GL=osmesa` because EGL hung on Cube/Reacher after `libegl1` was installed. These details are from `RESULTS.md` and `PROTOCOL.md` [Stage 4: `RESULTS.md`, lines 3-6, 43-56; `PROTOCOL.md`, lines 149-206].

The like-for-like published SIGReg cells and the Stage 4 cells are:

| Model | Published baseline, SIGReg | Published SADL, SIGReg | Stage 4 baseline | Stage 4 SADL |
|---|---:|---:|---:|---:|
| INTACT | 28.2 ± 6.4 | 95.6 ± 0.2 | 92.50 | 93.33 |
| LeWM | 37.2 ± 8.3 | 63.0 ± 1.3 | 54.17 | 72.22 |

Published values are the joint four-task epoch-1 SIGReg rows in the SADL paper [1, Table 2]. Across eight Demand Regularizers, the README's published ranges are 28.2 to 54.4 for INTACT baseline, 95.4 to 95.6 for INTACT SADL, 23.8 to 47.7 for LeWM baseline, and 62.8 to 75.3 for LeWM SADL. The INTACT SADL endpoint, 93.33, is below the published 95.4 to 95.6 range; the LeWM SADL endpoint, 72.22, is within the published 62.8 to 75.3 range. The paper's reported configuration differs from the released defaults in several respects; Section 9 separates those differences from Stage 4's own evaluation-budget and hardware deviations. The comparison above is therefore descriptive, not a formal test of replication of the published numbers.

### 7.2 Primary results

For each model, the two arms are paired at the episode level: baseline and SADL checkpoints are evaluated on the same task, training seed, evaluation seed, and episode index. The table reports the pooled success count out of 360, the success rate, a descriptive 95% Wilson interval, the difference in percentage points, the counts of baseline-only and SADL-only successes, and the two-sided exact McNemar p-value.

| Model | Baseline successes | SADL successes | Difference (pp) | Baseline-only / SADL-only | Exact McNemar p |
|---|---:|---:|---:|---:|---:|
| INTACT | 333/360 = 92.50% (89.31 to 94.79) | 336/360 = 93.33% (90.27 to 95.48) | +0.83 | 15 / 18 | 0.728 |
| LeWM | 195/360 = 54.17% (49.00 to 59.24) | 260/360 = 72.22% (67.38 to 76.60) | +18.06 | 26 / 91 | 1.21 × 10^{-9} |

The Wilson intervals are descriptive intervals under an independent-episode working model. They are not cluster-adjusted for training seeds. The paired McNemar test is the appropriate test for the matched binary outcomes; the Wilson intervals are included to show the absolute-rate uncertainty, not as a substitute for the paired test.

Per-task results use 90 paired episodes per model and task (three training seeds times 30 episodes). The per-task tests are unadjusted and exploratory.

| Model | Task | Baseline % (95% Wilson) | SADL % (95% Wilson) | Difference (pp) | Baseline-only / SADL-only | Exact McNemar p |
|---|---|---:|---:|---:|---:|---:|
| INTACT | PushT | 85.56 (76.84 to 91.36) | 88.89 (80.74 to 93.85) | +3.33 | 5 / 8 | 0.581 |
| INTACT | Cube | 100.00 (95.91 to 100.00) | 100.00 (95.91 to 100.00) | 0.00 | 0 / 0 | 1.000 |
| INTACT | Reacher | 85.56 (76.84 to 91.36) | 84.44 (75.57 to 90.50) | -1.11 | 10 / 9 | 1.000 |
| INTACT | TwoRoom | 98.89 (93.97 to 99.80) | 100.00 (95.91 to 100.00) | +1.11 | 0 / 1 | 1.000 |
| LeWM | PushT | 52.22 (42.02 to 62.24) | 75.56 (65.75 to 83.27) | +23.33 | 8 / 29 | 0.000753 |
| LeWM | Cube | 41.11 (31.51 to 51.44) | 63.33 (53.02 to 72.55) | +22.22 | 1 / 21 | 1.10 × 10^{-5} |
| LeWM | Reacher | 43.33 (33.58 to 53.64) | 53.33 (43.10 to 63.29) | +10.00 | 17 / 26 | 0.222 |
| LeWM | TwoRoom | 80.00 (70.59 to 86.96) | 96.67 (90.65 to 98.86) | +16.67 | 0 / 15 | 6.10 × 10^{-5} |

The macro is the unweighted mean of the four task success rates. Because each task contributes exactly 90 episodes, the macro is also the pooled episode rate in this balanced design. For LeWM, all four task differences are positive; only Reacher is not individually significant at the unadjusted 0.05 level (p = 0.222). For INTACT, the largest per-task movement is +3.33 pp on PushT, and no per-task comparison is significant. The primary tests are the two macro tests; the per-task p-values should not be used to claim task-specific effects without a multiplicity adjustment and a pre-specified task-level hypothesis.

Per-training-seed macro results show the heterogeneity that the pooled test hides:

| Training seed | INTACT baseline | INTACT SADL | Difference (pp) | LeWM baseline | LeWM SADL | Difference (pp) |
|---:|---:|---:|---:|---:|---:|---:|
| 3072 | 93.33 | 93.33 | 0.00 | 60.83 | 63.33 | +2.50 |
| 3073 | 86.67 | 95.00 | +8.33 | 50.83 | 81.67 | +30.83 |
| 3074 | 97.50 | 91.67 | -5.83 | 50.83 | 71.67 | +20.83 |

For INTACT, one seed is unchanged, one improves, and one worsens; the positive mean is not a uniform seed-level gain. For LeWM, all three seeds improve, but the gain ranges from +2.50 pp to +30.83 pp. With only three training seeds, the seed-level variance is poorly estimated. This is a reason to avoid population-level claims from the pooled p-values.

The recorded training diagnostics are consistent with the bridge being binding, but they are not planning outcomes:

| Model | Arm | SIGReg \(D(Z)\) | Canonical capacity \(C\) | Capacity gap | `bridge_active` |
|---|---|---:|---:|---:|---:|
| INTACT | Baseline | 1.1015 | 0.4910 | 0.8692 | 1.0 |
| INTACT | SADL | 1.0429 | 0.6495 | 0.1432 | 1.0 |
| LeWM | Baseline | 1.2659 | 0.3850 | 0.8912 | 1.0 |
| LeWM | SADL | 1.0722 | 0.6053 | 0.1664 | 1.0 |

These are the values in `stage4_summary.json` under `training_diagnostics`. The summary takes the last logged metrics from each cell and averages them over the three seeds. The SADL arms have smaller recorded capacity gaps and larger canonical capacities than their matched baselines. The same table also shows `bridge_active = 1.0` for the baseline arms. That field is computed from the diagnostic gap regardless of \(\lambda_S\); in the baseline cells the bridge weight is zero, so the diagnostic does not imply a bridge gradient. The table should not be used as a causal mediation analysis. It says that the training objective was not behaving as if the bridge were identically inactive, and that the SADL arms ended with different diagnostic values of the capacity terms. It does not by itself explain the planning difference.

### 7.3 Exact McNemar test

The paired comparison follows McNemar's test for correlated proportions [19]. Let the paired outcomes for episode \(i\) be \(Y_i^{\mathrm{base}}\in\{0,1\}\) and \(Y_i^{\mathrm{SADL}}\in\{0,1\}\). Define

\[
b=\sum_i \mathbf{1}\{Y_i^{\mathrm{base}}=1,\ Y_i^{\mathrm{SADL}}=0\},
\qquad
c=\sum_i \mathbf{1}\{Y_i^{\mathrm{base}}=0,\ Y_i^{\mathrm{SADL}}=1\}.
\]

The concordant pairs are ignored. Under the null hypothesis of equal marginal success probabilities, the conditional distribution of \(b\) given \(b+c\) is \(\mathrm{Binomial}(b+c,1/2)\). The two-sided exact McNemar p-value is

\[
p_{\mathrm{exact}}
=
\min\left\{
1,\,
2\sum_{k=0}^{\min(b,c)}
\binom{b+c}{k}2^{-(b+c)}
\right\},
\]

with \(p=1\) when \(b+c=0\).

For INTACT, \(b=15\) and \(c=18\), so \(b+c=33\) and \(p=0.7283324809\). For LeWM, \(b=26\) and \(c=91\), so \(b+c=117\) and \(p=1.2129874896\times10^{-9}\). These match the values in `stage4_summary.json`. The direction of the effect is the direction of \(c-b\): SADL has more SADL-only than baseline-only episodes when \(c>b\).

The exact test is conditional on the total number of discordant pairs. It does not use the concordant pairs, and it does not estimate the size of the effect. The effect is better described by the difference in marginal rates and by the counts \(b\) and \(c\). The exact test also treats the 360 paired episodes as independent Bernoulli pairs. Episodes from the same training seed and checkpoint are not independent. The INTACT paper makes the same point for its own pooled exact McNemar analyses, describing the pooled test as descriptive when episodes come from the same checkpoint [3]. For Stage 4, the p-values should therefore be read as conditional, episode-level summaries, not as tests of a population of training seeds.

### 7.4 Wilson intervals

For a binomial count \(k\) out of \(n\), let \(\hat p=k/n\) and \(z=1.95996398454\) for a 95% interval. The Wilson score interval [20] is

\[
\frac{
\hat p+\dfrac{z^2}{2n}
\pm
z\sqrt{\dfrac{\hat p(1-\hat p)}{n}+\dfrac{z^2}{4n^2}}
}{
1+\dfrac{z^2}{n}
}.
\]

I computed the intervals in the result tables with this formula. For the macro rates, the intervals are:

- INTACT baseline 333/360: 0.8931 to 0.9479.
- INTACT SADL 336/360: 0.9027 to 0.9548.
- LeWM baseline 195/360: 0.4900 to 0.5924.
- LeWM SADL 260/360: 0.6738 to 0.7660.

The intervals assume independent episodes and constant success probability within an arm. Both assumptions are approximations: episodes are clustered by training seed and evaluation seed. The intervals are useful for showing that the INTACT baseline is far above the published low baseline even under sampling error, and that the LeWM intervals for baseline and SADL are well separated. They are not a substitute for the paired test and they are not cluster-robust intervals.

### 7.5 Correct statistical phrasing

The following sentences are recommended, with the qualifications attached:

> On 360 matched evaluation episodes from three training seeds, LeWM macro control success increased from 54.17% without SADL to 72.22% with SADL, a difference of 18.06 percentage points. There were 26 baseline-only successes and 91 SADL-only successes; a two-sided exact McNemar test on the paired episodes gives p = 1.21 × 10^{-9}. This is consistent with the published LeWM gain, although the Stage 4 baseline is higher than the published baseline range and the protocol differs in batch size, optimizer steps, and SIGReg weight.

> For INTACT, macro control success was 92.50% without SADL and 93.33% with SADL, a difference of 0.83 percentage points. There were 15 baseline-only successes and 18 SADL-only successes; the exact McNemar p-value is 0.728. The INTACT baseline was at ceiling in this layout, so this result does not estimate SADL's effect on a collapsing INTACT encoder.

> The exact McNemar tests treat the 360 matched episodes as paired binary observations. Because episodes from the same checkpoint are not independent, these p-values are conditional, episode-level summaries rather than tests of population-level seed effects. The results are based on n = 3 training seeds and 30 episodes per task; per-task tests are unadjusted and exploratory.

> The non-significant INTACT result is not an equivalence result. The high baseline leaves little room for improvement, and the Wilson interval for the baseline rate is 89.3% to 94.8%, so the ceiling is not an artifact of the 30-episode budget.

> The LeWM result is a qualified replication rather than an exact numerical match: the direction and the SADL endpoint are consistent with the published claim, but the baseline is higher than the published range and the protocol is not the paper's reported configuration.

### 7.6 The INTACT baseline mismatch

The like-for-like published INTACT+SIGReg baseline is 28.2% in the paper's joint table. Stage 4's baseline is 92.50%. The gap is far larger than the 30-episode sampling error, and it is not explained by the evaluation budget. The following candidate explanations are documented differences between the paper and the released code, or between the paper and Stage 4:

1. **Optimizer-step budget.** The paper reports 5,695 updates per four-task epoch and a 1,024-clip joint batch [1, Table 1 caption and Appendix C.1]. The release and Stage 4 use a 256-clip global batch and 22,782 updates. The two settings expose the model to roughly the same number of windows, but the 256-clip setting performs about four times as many optimizer updates. More updates at the same nominal data exposure is a plausible route to a much stronger INTACT baseline.
2. **SIGReg weight.** The paper's control configuration reports \(\lambda_D=0.03\) for SIGReg. The release and Stage 4 use 0.015. The endpoint regularization strength is therefore different.
3. **Shared versus task-specific modules.** The paper's Appendix C.1 says joint experiments retain task-specific prediction and control modules. The released `SharedJEPA` and Stage 4 use one shared predictor and one shared actor across tasks. The released README also describes the shared modules. This is a paper-release difference that should be resolved with the authors.
4. **Capacity-statistics scope.** The paper's Appendix C.1 says capacity statistics are computed from each task's local batch before gradient aggregation. The release and Stage 4 pool the global batch before the regularizer is applied.
5. **Layout and attention backend.** The paper's four-task runs use four GPUs and Flash/MATH attention paths. Stage 4 uses one A40 per cell and the portable `sadl_fast` fallback, with no FlashAttention-4.
6. **Predictor depth.** The paper's training table lists a six-block predictor. The released shared model and Stage 4 use a two-layer shared Transformer core. The paper's table may describe a different configuration; this should be confirmed.

These are hypotheses, not established causes. The largest single documented difference is the fourfold optimizer-step budget. A direct follow-up at the paper's reported 5,695-step, 1,024-clip, 0.03-weight configuration would test that hypothesis. Until such a run exists, the INTACT baseline mismatch should be reported as unresolved. The Stage 4 result is best described as a ceiling result under the released-code configuration, not as a refutation of the paper's INTACT claim.

The LeWM baseline is also higher than the paper's published range (54.17% against 23.8% to 47.7% across Demand Regularizers, and 37.2% in the like-for-like SIGReg row). The same step-budget explanation is plausible. The LeWM SADL endpoint, 72.22%, lies within the published SADL range and above the like-for-like 63.0% SIGReg value. The direction of the LeWM result is therefore robust to the layout, but its baseline level is not an exact match.

---

## 8. What we can and cannot claim

### 8.1 Claims supported by Stage 4

- **A large LeWM gain under the released-code four-task configuration.** With one A40 per cell, global batch 256, one epoch, and 30 episodes per task, LeWM macro success increased from 54.17% to 72.22% under SADL (+18.06 pp; 26 baseline-only versus 91 SADL-only episodes; two-sided exact McNemar p = 1.21 × 10^{-9}). All four task-level differences were positive; Reacher was the only task not individually significant (p = 0.222, unadjusted).
- **A qualified replication of the published LeWM claim.** The direction and the SADL endpoint are consistent with the paper's reported LeWM gain, and the SADL endpoint lies in the published epoch-1 range. This is support for the external validity of the LeWM claim in a different layout. It is not an exact numerical replication, because the baseline is above the published range and the protocol differs.
- **No detectable INTACT gain in the Stage 4 layout.** INTACT macro success moved from 92.50% to 93.33% (+0.83 pp; 15 baseline-only versus 18 SADL-only; p = 0.728). The baseline was already at ceiling, so the experiment had little room to detect an improvement. This result does not show that SADL harms INTACT, and it does not adjudicate SADL's effect on a collapsing INTACT encoder.
- **The bridge was binding in the recorded training diagnostics.** The SADL arms ended with smaller recorded capacity gaps than their matched baselines, and the `bridge_active` diagnostic was 1.0 in the final logged metrics for all arms. The SADL arms also had different canonical capacities and SIGReg values. These are training-side diagnostics, not planning outcomes.
- **A reproducible and auditable release-code replication.** The 12 cells, 48 evaluations, data manifest, and weight hashes are recorded. The released code path is identified by commit, and the protocol was written before Stage 4 resources were created. The reported deviations are explicit.
- **A documented paper-release mismatch on protocol details.** The paper and release differ on batch size, optimizer steps, SIGReg weight, predictor/control sharing, capacity-statistics scope, and predictor depth. These differences are relevant to any numerical comparison with the published epoch-1 table. Reporting them is part of the replication.

### 8.2 Claims not supported by Stage 4

- **"SADL replicated" without a model and layout qualifier.** The result is model-dependent: strong support for LeWM in this layout, no INTACT gain at ceiling. The README's own rule is to avoid an unqualified replication claim.
- **"SADL fails for INTACT" or "SADL is ineffective."** The INTACT baseline is 92.50%, leaving at most 7.5 points of headroom on a 30-episode evaluation. A non-significant result in that regime is not a refutation.
- **A full numerical replication of the published epoch-1 values.** The published like-for-like INTACT baseline is 28.2%; Stage 4's is 92.50%. The LeWM baseline is also higher than published. The protocol differs on several documented axes. The study is a released-code replication, not an exact reproduction of the paper's Appendix C configuration.
- **A population-level or seed-level claim.** The evaluation has n = 3 training seeds and 30 episodes per task. The exact McNemar p-values are conditional on 360 paired episodes and treat episodes as independent; episodes from the same checkpoint are clustered. The per-seed table shows why seed-level generalization needs more seeds.
- **A task-specific LeWM Reacher effect.** The Reacher difference is +10.00 pp with p = 0.222. The primary LeWM test is the macro; the per-task tests are unadjusted.
- **A causal mechanism for the LeWM planning gain.** The diagnostics show that the bridge was binding and that the capacity gap was smaller in the SADL arms. They do not establish that the capacity change caused the planning improvement. No effective-rank or fixed-probe analysis is reported for Stage 4.
- **An equivalence result for INTACT.** Failure to reject the null at p = 0.728 is not evidence that the true difference is zero. The baseline ceiling and the small number of seeds limit what can be excluded.
- **A collapse-rate claim for Stage 4.** Stage 4 did not report the paper's fixed-probe collapse classification, effective rank, or sample cosine statistics. The claim that SADL reduced collapse from 50% to 0% is the paper's claim, not a Stage 4 measurement.
- **A pooled claim across stages.** Stage 2b is a historical-checkpoint continuation; Stage 3a is single-task PushT; the toy sweep is a separate project. None should be pooled with the Stage 4 four-task primary. If the paper reports them, they should be labeled as separate evidence with different questions.
- **A claim that the 100-episode extension was run.** The Stage 4 results use 30 episodes per task. The pre-specified extension to 100 episodes per task for ambiguous or near-null outcomes was not executed. The INTACT ceiling conclusion rests on 30 episodes per task.

### 8.3 Recommended overall framing

The Stage 4 protocol set explicit decision rules before the run. It called for strong replication when the baseline was in or near the published range and SADL was much higher with a large paired gap. It also said that if SADL did not improve and baselines were already high (above 80%), the epoch-1 initial-training claim did not replicate under the layout, and the report should give the deviation without calling SADL dead [Stage 4: `PROTOCOL.md`, lines 119-127]. The INTACT arm meets the high-baseline condition. The LeWM baseline is above the published range, so under the protocol's own strict rule the LeWM result is qualified support rather than a strict strong replication. Both qualifications should be stated.

The most defensible framing is a **model-dependent, released-code replication of the joint four-task SADL claim**. LeWM shows a large, statistically clear gain in the Stage 4 layout, consistent with the published claim and with a published-range SADL endpoint. INTACT does not show a gain because its baseline is already at ceiling in this layout. The INTACT result is a ceiling result, not a refutation. The protocol differences between the paper and release, especially the fourfold optimizer-step difference and the SIGReg weight, mean that the study should not be described as an exact numerical reproduction of the paper's table. The paper-release mismatch is itself evidence for the value of independent, artifact-level replication.

A concise abstract-style summary would be:

> We replicate the joint four-task SADL experiments on PushT, Cube, Reacher, and TwoRoom using the official released code. In our single-GPU, one-epoch evaluation, SADL improves LeWM macro control success from 54.17% to 72.22% (+18.06 pp; paired exact McNemar p = 1.21 × 10^{-9}) but shows no detectable INTACT gain, whose baseline is already 92.50% (SADL 93.33%, +0.83 pp, p = 0.728). The LeWM result supports the published gain; the INTACT result is a ceiling effect in our layout. Both arms use the released-code default batch and SIGReg weight, which differ from the paper's reported configuration; we document these differences and do not claim an exact numerical replication.

This wording is direct about the model dependence, the ceiling, the statistical test, and the protocol mismatch. It does not overstate either a failure or a full replication.

---

## 9. Protocol audit: paper, release, and Stage 4

The paper and the release are not identical on several settings. The following table collects the differences that matter for interpreting the epoch-1 comparison. "Paper" means the SADL paper's reported configuration [1, Appendix B.5 and Appendix C.1]. "Release" means the official code at the audited commit. "Stage 4" means the actual cells run.

| Item | Paper | Release | Stage 4 |
|---|---|---|---|
| Joint batch | 1,024 clips (256 per task) | 256 clips (64 per task) | 256 clips (64 per task) |
| Optimizer steps per epoch | 5,695 | 22,782 | 22,782 |
| SIGReg weight \(\lambda_D\) | 0.03 | 0.015 | 0.015 |
| SADL weight \(\lambda_S\) | 0.01 | 0.01 | 0.01; baseline 0 |
| Predictor and control modules | task-specific, per Appendix C.1 | one shared predictor and actor across tasks | one shared predictor and actor |
| Capacity-statistics scope | task-local per Appendix C.1 | global mixed batch | global mixed batch |
| Predictor depth | six blocks per training table | two-layer shared Transformer core | two-layer shared Transformer core |
| Hardware | four GPUs | four GPUs by default | one A40 per cell |
| Attention backend | Flash and MATH paths | Flash or portable fallback | portable `sadl_fast`, no FlashAttention-4 |
| Evaluation episodes | 300 per task | 300 per task by default | 30 per task |
| Evaluation rendering | default EGL path | default EGL path | OSMesa for all 48 evaluations |

Sources: [Paper] Section 4.1 (300 episodes per task), Appendix B.5 (SIGReg weight and SADL parameters), Appendix C.1 (batch, four-GPU layout, task-specific modules, task-local capacity statistics, predictor depth, attention backend), and Table 1 caption (5,695 updates); [Release] `src/protocol.py` lines 7-16 (batch, layout, SIGReg weight, `core_depth=2`), `docs/TRAINING.md` line 33 (22,782 steps), `README.md` lines 160-170 (global batch and shared modules), `src/model/shared_model.py` lines 57-86, 105-125, and 144-159 (shared predictor and actor), `src/engine.py` lines 200-227 (global regularizer grouping); [Stage 4] `PROTOCOL.md` lines 36-52, `RESULTS.md` lines 43-55, and `make_stage4_matrix.py` lines 25-39.

The paper's primary protocol uses 300 evaluation episodes per task; the README does not state the episode budget of the epoch-1 chart. I use 300 as the published comparison and flag this uncertainty in Appendix A.3.

The 5,695 and 22,782 step counts are consistent with the two batch sizes. The total number of windows per pass is approximately the same: \(5{,}695\times1{,}024=5{,}831{,}680\) and \(22{,}782\times256=5{,}832{,}192\), a difference of 512 windows (about 0.01%). The important difference is therefore the number of optimizer updates, not the number of training windows. A 256-clip global batch gives about four times as many updates per data pass as a 1,024-clip batch. This is the most likely single explanation for the stronger INTACT baseline in Stage 4, though it is not a confirmed cause.

The paper's 300-episode evaluation, the four-GPU layout, and the paper's reported 0.03 SIGReg weight are not the Stage 4 protocol. Stage 4 followed the released code defaults for batch and weight, and deviated on hardware and evaluation budget. Both statements matter: relative to the release, Stage 4 changed the layout from four GPUs to one A40 and reduced the evaluation budget; relative to the paper, the release itself already differs on batch, steps, weight, predictor sharing, and capacity scope. The result should be described as a replication of the released code under Stage 4's declared layout, not as an exact reproduction of the paper's reported configuration.

The appropriate follow-up is a direct paper-configuration run: four GPUs, 1,024 clips, 5,695 updates, SIGReg 0.03, SADL 0.01, 300 evaluation episodes per task, same seeds 3072 to 3074. That run would separate the published configuration from the release defaults and test whether the INTACT baseline returns to the published low range. A smaller follow-up could keep one A40 but change only the step budget and SIGReg weight, though the batch/step confounding would remain.

---

## 10. Open questions and recommended follow-ups

1. **Paper-configuration INTACT 4T.** Run the paper's reported configuration (four GPUs, 1,024 clips, 5,695 updates, SIGReg 0.03, SADL 0.01) with the same seeds and 300 episodes per task. This is the cleanest test of whether the INTACT baseline mismatch is a protocol effect.
2. **Step-budget ablation.** At fixed data exposure, vary the global batch and optimizer-step count, and vary SIGReg 0.015 versus 0.03. The fourfold step difference and the endpoint weight are the two largest candidate explanations for the INTACT ceiling.
3. **Full evaluation budget.** Run the pre-specified 100 episodes per task extension for the INTACT and LeWM arms, or the published 300 episodes per task, or at least a 100-episode extension for any near-null arm. This would tighten the INTACT confidence interval and the per-task estimates.
4. **Capacity-branch diagnostics.** Log \(k_{\mathrm{exc}}\) and \(k_{\mathrm{tr}}\) separately, together with \(q_{\mathrm{reg}}\), \(q_{\mathrm{exc}}\), and \(D_0\), to check whether excitation is again the bottleneck and whether the bridge is active for the same steps in both arms.
5. **Representation diagnostics.** Repeat the paper's fixed-probe measurements (sample-variation fraction, effective rank, mean sample cosine, prediction loss) on the Stage 4 checkpoints. This would test the proposed mechanism and support or qualify the "ceiling" interpretation.
6. **More training seeds.** The published four-task primary seeds are only 3072 to 3074. Additional seeds would let the report separate seed-level variance from episode-level sampling error.
7. **Task-specific versus shared predictor.** Resolve the paper-release difference on shared versus task-specific prediction and control modules. If the paper's numbers came from task-specific modules, the INTACT baseline difference has an architectural candidate explanation.
8. **Alternative architectures and objectives.** The model-dependent Stage 4 result calls for testing whether the LeWM gain survives other predictors, other action interfaces, and other initialization regimes. The paper's broader claim across Demand Regularizers and image tasks is not tested here.

---

## Appendix A. Source map and calculation checks

### A.1 Local sources used

- SADL paper: arXiv:2611.21596v1, especially Sections 3.2 to 3.4, Tables 1 and 2, Appendix B.5, and Appendix C.1.
- Release code:
  - `src/model/module.py` lines 15-43: `SIGReg`.
  - `src/model/collapse_study/regularizers.py` lines 160-243, 362-407, 436-501, 561-594, 623-648, 705-723, 759-788, 836-843: sample alignment, excitation, canonical capacity, zero-input reference, selected CCM branch, and bridge loss.
  - `src/engine.py` lines 58-63, 136-198, 200-227, 245-267, 304-331: regularizer construction, task loss, RNG-seeded regularizer call, loss combination, and optimizer step.
  - `src/model/config/train/intact_goal.yaml` lines 40-51: forward, local, goal, and SIGReg weights.
  - `src/protocol.py` lines 7-16, 59-65: defaults, `core_depth=2`, and cosine schedule.
  - `src/model/shared_model.py` lines 57-86, 105-125, and 144-159: shared predictor and actor, and the `SharedJEPA` assembly.
  - `src/train_mixed.py` lines 85-89, 254-255, 304-331: LeWM action-weight zeroing, AdamW, and training loop.
  - `README.md` lines 160-170 and `docs/TRAINING.md` line 33: batch, shared modules, and 22,782 steps.
- Stage 4:
  - `stage-4-four-task/PROTOCOL.md` lines 1-6, 36-52, 149-206.
  - `stage-4-four-task/RESULTS.md` lines 3-6, 10-37, 43-56.
  - `stage-4-four-task/stage4_summary.json` for all paired counts, p-values, per-seed macros, and training diagnostics.
  - `stage-4-four-task/make_stage4_matrix.py` lines 1-8, 25-39.
- Surrounding stages:
  - `stage-3-fromscratch/RESULTS.md` lines 21-43 for the single-task null.
  - `stage-2b-intact-lewm/RESULTS.md` for the historical-checkpoint continuation.
  - `TOY_SEPARATE_PROJECT.md` for the scope boundary.

No existing project file was edited. The only file created is this `paper/notes_lit_math.md`.

### A.2 Arithmetic checks

- Stage 4 optimizer steps: 22,782. Warmup: \(W=\max(1,\lfloor 22{,}782\times0.01\rfloor)=227\).
- Stage 4 per-frame batch for SIGReg: \(B=256\). CCM sample count: \(N=BT=256\times8=2048\).
- SIGReg \(D_0\) for \(B=256\): 102.924180411306. For \(B=64\): 25.731045102827. These are direct evaluations using the released weights, \(2\Delta e^{-s_k^2/2}\) at the interior knots and \(\Delta e^{-s_k^2/2}\) at the two endpoints of the half-grid.
- INTACT macro: \((77+90+77+89)/360=333/360=0.925\). SADL macro: \((80+90+76+90)/360=336/360=0.933333\).
- LeWM baseline: \((47+37+39+72)/360=195/360=0.541667\). SADL: \((68+57+48+87)/360=260/360=0.722222\).
- INTACT exact McNemar: \(b=15\), \(c=18\), \(b+c=33\), two-sided p = 0.7283324809.
- LeWM exact McNemar: \(b=26\), \(c=91\), \(b+c=117\), two-sided p = 1.2129874896 × 10^{-9}.
- Wilson 95% intervals for the macro counts: 333/360 = 89.31% to 94.79%; 336/360 = 90.27% to 95.48%; 195/360 = 49.00% to 59.24%; 260/360 = 67.38% to 76.60%.

### A.3 What was not verified

- I did not have the paper's original training logs or the exact commit used for the published epoch-1 table. The paper-release differences in Section 9 are therefore documented from the paper text and the release, not resolved by a run.
- I did not re-run SADL or reproduce the training. All Stage 4 numbers come from the recorded Stage 4 artifacts; all code math comes from reading the released source.
- The Stage 4 summary does not include the separate \(k_{\mathrm{exc}}\) and \(k_{\mathrm{tr}}\) values, effective rank, sample cosine, or collapse classification. Statements about those quantities are therefore reported as paper claims or left open.
- The paper's exact episode budget for the epoch-1 chart is not stated in the README; the paper's primary protocol says 300 episodes per task. I use that as the published comparison and flag it as a protocol difference.
- The paper-release discrepancy on shared versus task-specific modules, capacity scope, and predictor depth should be confirmed with the SADL authors. The released code is clear; the mapping of the published table to a specific code commit is not.

---

*End of notes.*

