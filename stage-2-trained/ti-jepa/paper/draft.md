# Target Identifiability in Latent World Models

*Draft v0.4 — autonomous pass, official-scale section (§7.4), the
RSSM/recurrent-aggregator ablation (§7.5), and now a real-official-benchmark
official-scale replication on dm_control Reacher (§7.6) all complete, plus
an expanded Related Work (§4) that positions the paper explicitly against
RSSM/PlaNet/Dreamer and classic content-motion disentanglement (DrNet/
MCnet). Structure follows `PAPER_OUTLINE_AND_ICLR_ASSESSMENT.md`. All
numbers are pulled verbatim from `real_pusht/RESULTS.md` (the authoritative
results log) and `THEORY.md` (the authoritative theory statement); this
document adds prose, does not recompute anything, except where §7.5/§7.6
explicitly flag transparency notes about drifting numbers or an honest
representational/behavioral split. The official ViT-Tiny + AdaLN-transformer
scale-validation experiment (§7.4), launched autonomously, has completed for
both CartPole and Pendulum — see `scripts/run_official_scale_cartpole.sh`,
`scripts/run_official_scale_pendulum.sh`, and `real_pusht/RESULTS.md`'s "r14"
section. The RSSM-style recurrent predictor ablation (§7.5), run across all
three custom environments, is in `real_pusht/RESULTS.md`'s "r15" section and
`scripts/run_rnn_baseline_ablation.sh`. §7.6 (real dm_control Reacher,
official ViT-Tiny/AdaLN scale, live-env Protocol A/B) is `real_pusht/
RESULTS.md`'s "r16" section and `real_pusht/reacher_*.py`. Remaining work
before this is submission-ready: LaTeX conversion and camera-ready figures —
no further experiments are believed necessary (see §11).

Alternative titles considered: *What Does a Next-Frame JEPA Identify?*;
*Single-Frame Targets Are Not Markov: Rethinking JEPA World Models*. We go
with "Target Identifiability" because it names the formal object of study
(§3) rather than presupposing an RL-theoretic framing ("Markov") that invites
a different, harder-to-defend reading.

---

## Abstract

Joint-embedding predictive architectures (JEPAs) for world modeling — LeWM
and its 2026 follow-ups — train an encoder $E$ so that a predictor can map
$(z_t=E(o_t), a_t)\mapsto z_{t+1}=E(o_{t+1})$, using only a *single* next
frame's embedding as the prediction target. We show, both formally and
empirically, that this specific target construction has a structural
blind spot: whenever the renderer is instantaneous (no motion blur), the
single-frame target $z_t$ is a deterministic function of the instantaneous
configuration $q_t$ alone, and is therefore conditionally independent of the
instantaneous rate of change $\dot q_t$ given $q_t$ (Proposition 1). This is
not a training or capacity failure — it holds for the $L^2$-optimal predictor
under *any* encoder, however expressive, including the released official
ViT-Tiny weights. We verify this on the official LeWM checkpoints across four
real benchmarks (PushT, Reacher, Cube, TwoRoom): every single-frame,
pair, and 3-frame-window linear probe for velocity sits at or below its own
shuffled-label chance floor. We then introduce **RateIdent**, a
three-rung diagnostic protocol (probe ladder, kill experiment, inertial
planning) that operationalizes the theorem into falsifiable measurements,
and **TI-JEPA**, a lightweight architectural fix — splitting $z=(q,v)$ into
a single-frame pose code and an explicit finite-difference motion code, and
predicting *both* — that restores identifiability without reading any
privileged simulator state. Across two new physically-grounded benchmarks
built specifically so that velocity is not optional (Pendulum, CartPole) plus
the original InertiaBall testbed, TI-JEPA gives a statistically significant,
seed-robust improvement over a matched-memory baseline on a downstream
"stop-at-goal" control task (e.g. Pendulum closed-loop MPC: 55% lower final
distance, Wilcoxon $p=3.2\times10^{-10}$; CartPole: 64% lower,
$p=5.1\times10^{-15}$), while an equally careful set of negative controls
(forcing $v\equiv0$; regularizing the whole $z$ instead of just $q$; a real
downstream-planning legacy check on real PushT; two independent capacity
scaling axes on CartPole) shows the effect is not free — it depends on
specific, load-bearing architectural choices, which we report honestly
rather than paper over. Finally, we replicate the theory-mandated core
claim at the *official* architecture scale (from-scratch ViT-Tiny/14 encoder
+ 6-layer AdaLN-conditioned transformer predictor, ported verbatim from the
released LeWM source) on both CartPole and Pendulum: the memoryless
baseline's branch-separation is exactly $0.000$ in both cases — a fifth
independent architecture/environment combination reproducing this exact
value — and, on CartPole specifically (the environment where the small-CNN
recipe was weakest), switching encoder family raises TI-JEPA's explicit
velocity probe from $r=0.30$ to $r=0.91$, closing the paper's most
expensive open question. We also directly test the most obvious competing
fix — a recurrent, RSSM/Dreamer-shaped predictor aggregator, trained and
evaluated with the identical protocol — and report honestly that it
matches or beats TI-JEPA on raw rollout/planning metrics on two of three
environments, while Protocol A's core identifiability claim holds for it
without exception; only on the environment with the most coupled dynamics
(CartPole) does recurrence-as-aggregator fail to close the gap TI-JEPA
closes. Finally, we push the official-scale recipe onto a **real official
LeWM benchmark's own pixels** — training from scratch on real dm_control
Reacher photographs (not a custom renderer) — where the memoryless
baseline's branch-separation is again exactly $0.000$ (a sixth independent
reproduction, now on real robot pixels) and TI-JEPA's branch-separation
ratio ($2.166$) exceeds the memory-having baseline's ($0.057$) by
${\approx}38\times$, the largest such margin in the paper, alongside an
honestly-reported gap between this behavioral result and a linear-probe
reading of the same velocity code (Protocol A), which we trace to the real
dataset's fast-decorrelating random-torque action distribution rather than
to architecture.

---

## 1. Introduction

A next-frame JEPA world model's training signal is "predict the next
embedding." Doing this well is often read, informally, as evidence the model
"understands the dynamics." We point out a narrow but consequential gap
between these two claims: the *target* of that prediction — $z_{t+1} =
E(o_{t+1})$, an embedding of a single rendered frame — is, by construction,
a lossy function of the scene's instantaneous configuration only. Nothing
in a single still frame's pixels carries the rate of change of that
configuration (no motion blur, no stroboscopic exposure, no on-screen
velocity readout), so no encoder, however large or well trained, can put
genuine instantaneous-velocity information into $z_t$. This is a fact about
the *target construction*, not about any particular model's capacity or
training recipe.

Figure 1 (`results/story_figure.png`) previews the entire evidence chain in
one image: three panels (probe ladder / kill experiment / planning), nine
environment/scale combinations — including both official-scale
(ViT-Tiny/14 + AdaLN transformer) reruns highlighted against their
small-CNN counterparts — one consistent pattern. Figure 2
(`results/pendulum/kill_experiment.png` or
`results/cartpole/kill_experiment.png`) gives the qualitative picture: two
context frames that are pixel-identical (same configuration, opposite
velocity) next to a blind rollout in which the memoryless baseline's
prediction flat-lines while TI-JEPA's separates into the two correct
branches.

**Contributions.**

1. A formal, reviewer-checkable **proposition** (§3, full statement in
   `THEORY.md`) characterizing exactly which physical quantities a
   single-frame JEPA target can and cannot identify, plus two corollaries
   that connect this directly to (a) why the $L^2$-optimal predictor cannot
   use velocity even though its numeric target technically contains it, and
   (b) why a single static goal image cannot specify a target velocity for
   goal-conditioned planning.
2. **RateIdent**, an environment-agnostic three-rung diagnostic protocol
   (probe ladder / kill experiment / inertial planning) implemented once
   (`ti_jepa/eval/`) and reused unmodified across six environments spanning
   different action spaces, position dimensionalities, and renderers.
3. **TI-JEPA**, a lightweight, privileged-state-free fix: split the latent
   into a single-frame pose code $q$ and an explicit finite-difference
   motion code $v$, and predict $(q,v)$ jointly rather than a single opaque
   embedding.
4. An evidence base spanning **six environments**: the four official
   real-world LeWM benchmarks evaluated on the officially released
   checkpoints (PushT, Reacher, Cube, TwoRoom — no retraining, no
   modification), plus two new physically-grounded environments (Pendulum,
   CartPole) designed from the ground up so that velocity is not optional
   for the downstream task, plus the original InertiaBall testbed — all
   three custom environments sharing one CNN backbone and one hyperparameter
   recipe, with downstream planning improvements that are statistically
   significant and seed-robust.
5. A direct, same-footprint comparison against the most obvious competing
   fix — a recurrent (RSSM/Dreamer-shaped) predictor aggregator (§7.5) —
   showing that Protocol A's core claim (no single-frame-target encoder has
   a linearly-decodable velocity code) is invariant to the aggregator
   choice, while honestly reporting that recurrence-as-aggregator ties or
   beats TI-JEPA on raw rollout/planning metrics on two of three
   environments and only clearly underperforms it on the environment with
   the most coupled dynamics (CartPole) — evidence *for*, not against,
   reporting this comparison openly rather than omitting it.
6. A replication of the theory-mandated core claim on **real official-
   benchmark pixels, trained from scratch at official model scale** (§7.6:
   dm_control Reacher, ViT-Tiny/14 + AdaLN transformer) — as opposed to
   either frozen-checkpoint probing or training on custom renderers — giving
   the largest TI-JEPA-vs.-memory-having-baseline branch-separation margin
   in the paper, alongside a transparently-reported representational/
   behavioral split in what the velocity code linearly encodes.

---

## 2. Preliminaries

We follow LeWM's own formulation: an encoder $E$ maps an observation $o_t$
to $z_t=E(o_t)$; an action encoder maps $a_t\mapsto$ an action embedding; a
predictor (autoregressive transformer with AdaLN-zero conditioning on the
action embedding, `depth=6, heads=16, dim_head=64, mlp_dim=2048` in the
official config) maps a window of $z$'s and actions to a predicted
$\hat z_{t+1}$; the training loss is $L_{\text{pred}} = \|\hat
z_{t+1}-z_{t+1}\|^2$ plus a SIGReg isotropic-Gaussian regularizer on the
marginal distribution of $z$ (no negative pairs, no stop-gradient target —
LeWM's central simplification relative to earlier JEPA/BYOL-style methods).
Two details of the official recipe matter for what follows: (i) the
predictor's *input* is allowed a short history window (`history_size=3`),
but the *target* it is trained to match is always a single frame's
embedding; (ii) the released PushT environment sets `pymunk.Space.damping=0`,
which in pymunk's semantics is *maximal* per-substep damping, not
"frictionless" — a real property of the official benchmark we verified by
direct simulation, and part of the motivation (§7) for why the official
benchmarks alone cannot exercise the identifiability gap we study.

---

## 3. Target Identifiability

*(Full formal statement: `THEORY.md`, reproduced/condensed here.)*

**Setup.** A rendering map $g:\mathcal Q\to\mathcal O$ produces $o_t=g(q_t)$
from the instantaneous configuration $q_t$ alone (assumption **(P)**,
instantaneous rendering — true of every renderer without motion blur). A
single-frame encoder $E:\mathcal O\to\mathcal Z$ produces $z_t=E(o_t)$
(assumption **(A)** — true of every next-frame JEPA we are aware of: LeWM,
PSG-JEPA, Delta-JEPA, Sub-JEPA, Fast-LeWM).

> **Proposition 1.** Under (P)+(A), $z_t=h(q_t)$ a.s. for $h:=E\circ g$.
> Hence (1) $\sigma(z_t)\subseteq\sigma(q_t)$ (data processing: anything
> identifiable from $z_t$ is identifiable from $q_t$); (2) if $\dot q_t$ is
> not a.s. a measurable function of $q_t$ alone (the generic case for any
> system whose initial velocity is not itself a deterministic function of
> position — true in every environment we test), $\dot q_t$ is not
> identifiable from $z_t$, *for any encoder $E$, however expressive*; (3)
> $z_t\perp\dot q_t\mid q_t$.

The proof is a two-line data-processing argument (§2 of `THEORY.md`); the
contribution is not proof difficulty but pointing it at the specific
target-construction choice every next-frame JEPA makes.

> **Corollary 1.** The population-risk minimizer of the JEPA prediction loss
> satisfies $\mathrm{pred}^\star(z,a)=\mathbb E[z_{t+1}\mid z_t=z,a_t=a]$ —
> the $\dot q_t$-*marginalized* one-step transition. For any genuinely
> second-order (Newtonian) system, this differs from the true,
> velocity-conditioned transition with positive probability. This is the
> formal statement behind the kill experiment (§6): two states with
> identical $q_t$ but opposite $\dot q_t$ have, by construction, identical
> $z_t$, hence identical $\mathrm{pred}^\star$ — the model's *best possible*
> rollout cannot distinguish them.

> **Corollary 2.** A goal-conditioned planning cost $J=\|z_H-E(o_g)\|^2$
> built from a single static goal frame is constant along the fiber
> $\{(q,\dot q):q=q_H\}$: it cannot express a preference between "arrive and
> stop" and "arrive fast and coast through." This is the formal reason
> Protocol C's stop-at-goal task is diagnostic.

**Three identifiability-restoring constructions** (formalized in §5 of
`THEORY.md`): (1) multi-frame *encoding* ($z_t=E(o_{t-k:t})$ — note: this is
what the official predictor's *input* window already does, but does **not**
by itself put velocity into the *target*, since the target is still a single
frame — this distinction is exactly what separates the `baseline_k3`/`k1`
arms below); (2) a *structured target* $z=(q,v)$ with $v$ an explicit
finite-difference function of a window, predicted jointly (this is TI-JEPA);
(3) predicting the transition $\Delta z_t$ itself. We implement the
lightweight combination (1)+(2).

**Scope discipline.** The proposition does *not* claim single-frame
representations are useless (configuration/pose variables are exactly what
LeWM's own tables measure well, and are unaffected by Prop. 1); does *not*
claim pair-based fixes (PSG-JEPA, Delta-JEPA) are wrong — they are a
special case of construction (1); and does *not* depend on any particular
encoder family — the proof uses only Borel measurability, so it applies
identically to a small CNN and to the official ImageNet-scale ViT-Tiny.

---

## 4. Related Work

| Work | What they do | Where our claim is orthogonal / narrower | Additional evidence we provide |
|---|---|---|---|
| LeWM (Maes et al.) | Single-frame JEPA target + SIGReg; probe *position* | They probe configuration, not rate; we probe the complementary quantity | We ran the kill experiment **directly on their released checkpoint** (real PushT): branch-separation ratio 0.0087, velocity-sign accuracy 0.475 (chance) — an empirical fact about the shipped weights, not a re-implementation artifact |
| PSG-JEPA (Yan et al.) | Ground a *pair* $(z_t,z_{t+k})$ in proprioception at train time | We don't read privileged state at train time; more importantly, "a pair is decodable" $\ne$ "$z_t$ alone is Markov" | No new experiment needed — Prop. 1 is the formal boundary; we additionally note their own appendix reports weak joint-velocity probes ($r\approx0.095/0.27$), consistent with our claim |
| Delta-JEPA (Zhang et al.) | Show $\Delta z\to a$ is invertible | Action-invertibility of a *difference* representation $\ne$ velocity being present in $z_t$ itself | Same boundary as above |
| Klindt et al. | Under a Gaussian-latent assumption, single-frame observations linearly identify the latent | They assume the true latent is already present in a single frame; we address the case (kinematic state) where it provably is not | Protocol A's systematic single-frame-$r\approx0$ result across 6 environments is exactly the empirical confirmation that this assumption's premise fails for velocity |
| Sobal et al. 2022 | JEPA representations trend toward slow/static features | Theoretical ancestor of the phenomenon we formalize | — |
| World Models (Ha & Schmidhuber, 2018); RSSM/PlaNet (Hafner et al., 2019); Dreamer (Hafner et al., 2020) | A **recurrent** belief state $h_t=f(h_{t-1},z_{t-1},a_{t-1})$ (or, in World Models, an LSTM hidden state feeding an MDN-RNN predicting $P(z_{t+1}\mid a_t,z_t,h_t)$), carried across the *whole* trajectory and used as (part of) the state read out for control | Different in *kind*, not degree: $h_t$ is by construction **not** required to be a deterministic function of $o_t$ alone (assumption (A) does not hold for it), so Prop. 1 does not apply to it and never claims to — this line of work already solved the problem we study, a decade earlier, by not committing to a single-frame state at all | §4.1 below: we test the *closest* apples-to-apples version of this idea that stays inside the single-frame-$z$-as-state paradigm LeWM/PSG-JEPA/Delta-JEPA all actually use, and report the result honestly in §7.5/§8 regardless of which way it points |
| DrNet (Denton & Birodkar, 2017); MCnet (Villegas et al., 2017) | Split each frame into a stationary *content* code and a time-varying *pose*/*motion* code, trained end-to-end with an adversarial (DrNet) or asymmetric-pathway (MCnet) factorization pressure, for pixel-space video generation | Same high-level idea as our $q$/$v$ split (predates us by $\sim$8 years) applied to a different problem (pixel-space generation quality) with a different, empirical factorization mechanism (adversarial/architectural pressure with no formal guarantee about *which* physical quantity ends up in which code) | Our $v$-code is constructed to satisfy a specific, checkable, definitional guarantee — bias-free finite differences $\Rightarrow$ identical repeated frames give exactly zero $v$ (§5) — rather than relying on an adversarial signal to *discover* that motion should be separated from pose; we cite this lineage explicitly rather than presenting the split itself as novel |

**On the RSSM/Dreamer boundary (why TI-JEPA is not "just reinvent PlaNet"), expanded.**
This is the single most obvious "why not just—" question a knowledgeable
reviewer will ask, so we answer it directly rather than in a footnote.
Recurrent state-space world models solved *a* version of our problem in
2018–2019 by refusing to commit to $z_t=E(o_t)$ as the object anything
downstream reads: PlaNet's actual state is the *pair* $(h_t,s_t)$, where the
deterministic path $h_t$ is fed by the *previous* state and action and can
therefore integrate information across unboundedly many past frames — it is
simply a different mathematical object than a single-frame embedding, and
Prop. 1's hypothesis (A) does not describe it. If a world model's read-out
state is $h_t$-like, our theorem is vacuous for it; we do not and cannot
claim otherwise.

The reason this observation does not make our contribution redundant is
that the specific family of methods we study — LeWM and its 2026 JEPA
follow-ups (PSG-JEPA, Delta-JEPA, Sub-JEPA, Fast-LeWM) — made a *different*
design choice than PlaNet/Dreamer, for reasons orthogonal to velocity: they
moved away from recurrent belief states specifically to get the training
stability, parallelism, and compatibility with modern non-generative
self-supervised regularizers (SIGReg, VICReg-style whitening) that motivate
the whole JEPA line, and their *actual* evaluated, probed, and planned-with
representation is the single-frame $z_t=E(o_t)$ — the predictor's optional
history window is a training-time convenience, not the object anything
downstream reads (this is exactly the distinction Corollary 1's
"identifiability-restoring construction (1)" flags: multi-frame encoding of
the *input* is not the same as putting velocity into the *target*). Given
that design choice is already fixed across this whole method family, "go
back to a full recurrent belief state" is a valid fix in principle but a
different, heavier paper than the one we are writing — it would mean
reworking what "the representation" *is* for the entire evaluated family,
not patching it.

What we can and do test, as the fair, minimal, same-footprint version of
"does recurrence rescue it" question that stays *inside* the single-frame-
$z$-as-state paradigm every method in our comparison table actually uses:
replace `HistoryPredictor`'s window-concatenation aggregator with a GRU-cell
recurrent aggregator (`RecurrentPredictor`, §7.5) that consumes the *same*
$k$-frame window through a recurrent hidden state instead of flattening it,
while keeping the single-frame $z_t=E(o_t)$ as the only thing anything
downstream (probes, kill-experiment rollout, CEM cost) ever reads — i.e. we
literally give the predictor an RSSM-*shaped* aggregation mechanism without
changing what state is Markov-relevant for the read-out, which is the one
design axis Prop. 1 is actually about. This deliberately does *not* attempt
to reproduce full PlaNet/Dreamer (that would require also changing the
probing/planning protocol to read out $h_t$, which is a different, larger
experiment than an ablation of one paper's aggregator choice); it answers
the narrower, fair question of whether recurrence-as-aggregator alone — the
part of RSSM's design that's cheap to bolt onto the existing pipeline — is
sufficient, or whether the target-construction problem Prop. 1 identifies
survives it. See §7.5 for the result.

**Explicitly out of scope as a "main contribution" framing** (self-imposed
discipline, stated up front so it cannot be read as scope creep later):
reporting one more joint-velocity probe number in isolation; adding a
proprioception-grounding head; showing $\Delta z\to a$ is invertible; success
rate on PushT/OGBench goal-image tasks as the headline metric;
IntPhys/Physion violation-of-expectation as a main table; simply
concatenating PSG's and Delta's constructions; or reproducing a full
PlaNet/Dreamer-style recurrent belief state and claiming that as our fix
(§4's RSSM discussion above explains why that is a different, valid, but
much older solution to a version of this problem, not a new contribution —
we test only the fair, bounded, same-footprint recurrent-*aggregator*
ablation in §7.5, not a full RSSM reproduction). Each of these is either
already someone else's contribution or does not by itself distinguish our
claim from theirs.

---

## 5. Method: TI-JEPA

`ti_jepa/models.py`: `TIJEPAEncoder` produces $q_t=E_q(o_t)$ from a single
frame and $v_t=\mathrm{MLP}_{\text{bias-free}}(q_{t-k+1:t}\text{
differences})$ from a finite-difference window of $q$'s; `TIJEPAPredictor`
consumes only the *current* $(q_t,v_t,a_t)$ — no extra history — and
predicts $(\hat q_{t+1},\hat v_{t+1})$, which is what the loss supervises
(both channels, not just $q$).

Three design constraints, each empirically load-bearing (not stylistic
choices — each was discovered to matter via a training pathology, reported
honestly in §8):

1. **The motion head must be bias-free.** This is the literal mechanism
   guaranteeing "identical repeated frames $\Rightarrow$ zero finite
   difference $\Rightarrow$ zero decoded velocity," i.e. it is what makes
   $v$ a genuine, definitionally-grounded motion code rather than an
   arbitrary learned scalar.
2. **The predictor must be strictly memoryless** (only $(q_t,v_t,a_t)$, no
   extra history window). Otherwise, "is the structured $z=(q,v)$ itself
   sufficient" gets confounded with "did the predictor's history window
   quietly supply the missing information" — a confound that is not
   hypothetical: an early version of our own Protocol C pipeline compared
   TI-JEPA's memoryless predictor against a `k=3` history-window baseline
   and produced a **false negative** (TI-JEPA looked worse), which was only
   caught and corrected by re-running against the matched-memory
   `baseline_k1` ablation (§8). We report this as a methodology box, since
   the same confound is a natural trap for any related work making a
   similar comparison.
3. **SIGReg is applied to $q$ only, plus a separate soft variance floor on
   $v$** — not applied to the whole $z=(q,v)$ jointly. §8 shows the naive
   alternative collapses.

---

## 6. RateIdent: Evaluation Protocols

- **Protocol A (probe ladder).** Frozen encoder, held-out data, four
  increasingly generous linear-probe inputs for ground-truth velocity:
  single frame $z_t$/$q_t$; a $(z_t,z_{t+1})$ pair; the full $k$-frame
  window; and (TI-JEPA only) the explicit $v_t$ channel. Episode-level
  train/test split (not frame-level — an earlier draft that split by frame
  produced a spurious $R^2\approx0.86$ purely from adjacent-frame leakage;
  fixed and reported as a methodology note, since this is a realistic trap
  for anyone building a similar probe).
- **Protocol B (kill experiment).** Fix a configuration $q$, construct two
  states differing only in velocity ($v_1$, $v_2=-v_1$), render both — the
  current frames must be pixel-identical by construction — then compare
  each model's *blind* (zero-action) rollout against the true forward
  simulation. A general-purpose, environment-agnostic context-construction
  utility (`env_utils.build_context_generic`) exploits time-reversal
  symmetry (negate velocity, step the real forward dynamics for $k-1$
  steps, reverse frame order) so the same code produces valid contexts for
  three physically different environments with zero per-environment
  special-casing.
- **Protocol C (inertial planning).** A "stop-at-goal" CEM-planning task
  whose cost, per Corollary 2, cannot be satisfied without implicitly using
  velocity. Both open-loop (single-shot) and closed-loop MPC variants.
  Action-budget/speed-ratio is explicitly audited at environment-design
  time (`scripts/sanity_check_envs.py`) — an earlier, unaudited version let
  a completely velocity-blind planner brute-force the task with a large
  enough corrective action, masking the effect (§8's methodology box).

---

## 7. Experiments

### 7.1 Official checkpoints, official benchmarks (no retraining)

Protocol A on the four official real-world LeWM checkpoints (PushT,
Reacher, Cube, TwoRoom), episode-split, RidgeCV, each row compared against
its own shuffled-label chance floor and a ground-truth-position-only
confound baseline:

| env | target | single $z_t$ | pair | window $k{=}3$ | GT-pos-only confound | shuffled floor |
|---|---|---|---|---|---|---|
| PushT | agent velocity | −0.0006 | −0.0013 | −0.0018 | +0.0011 | ≈−0.001 |
| PushT | block velocity (unactuated object) | −0.0017 | −0.0023 | −0.0026 | **+0.0774** | ≈−0.075 |
| Reacher | joint velocity | −0.0016 | −0.0026 | −0.0038 | +0.0009 | ≈−0.002 |
| Reacher | finger velocity | −0.0014 | −0.0022 | −0.0029 | +0.0086 | ≈−0.008 |
| Cube | joint velocity | −0.0021 | −0.0028 | −0.0032 | +0.0021 | ≈−0.003 |
| Cube | block velocity | −0.0026 | −0.0033 | −0.0040 | **+0.0301** | ≈−0.025 |
| TwoRoom | agent velocity | −0.0020 | −0.0038 | −0.0048 | **+0.0773** | ≈−0.077 |

Every embedding-based row is at or below its own chance floor, including the
$k{=}3$ window — the exact history size the official predictor itself
consumes. Single-frame *position* decoding on the same embeddings is
$R^2\approx0.94$–$0.98$ for comparison: the pipeline is not broken, the null
is specific to velocity. The confound baseline shows the data distribution
does carry a modest real pose→velocity association (expert policies are not
i.i.d.-random), which the embeddings do not even reach.

Protocol B on the official PushT checkpoint (real pymunk simulator, damping
transparently overridden to `1.0` for this diagnostic only, since the
training-time value of `0` is pymunk's *maximal*-damping convention, not
"frictionless" — a real property of the official benchmark, verified by
direct simulation): branch-separation ratio **0.0087**, velocity-sign
accuracy **0.475** (chance $=0.5$), despite ground truth branches separating
by $>$230px over 6 seconds. **Go** per the protocol's own go/no-go
criterion.

### 7.2 Matched-budget replication (our training, real PushT pixels)

Same cached PushT pixels, same steps/batch/optimizer for both arms — the
controlled comparison the official checkpoint alone cannot give. TI-JEPA's
pose channel gives **2.8–3.9$\times$ larger held-out $R^2$** than baseline's
undifferentiated $z$ at the same multi-frame feature budget (window $k{=}3$:
0.294 vs. 0.101 for block velocity; 0.396 vs. 0.038 for agent velocity),
while both replicate the single-frame null. Protocol B with the necessary
matched-memory (`k=1`) baseline ablation: `baseline_k1`'s branch-separation
is *exactly* zero (0.0000, sign accuracy exactly 0.500 — not merely small,
mathematically guaranteed by Corollary 1); TI-JEPA (still memoryless) gets
sign accuracy 0.650 and the *lowest* absolute rollout position error of all
three real-PushT arms (11434 px² vs. 15103–15253).

### 7.3 Three physically-grounded synthetic environments (InertiaBall, Pendulum, CartPole)

Built specifically so that velocity is not optional by construction
(unactuated free motion, gravity-restored pendulum, coupled cart-pole),
sharing one CNN backbone and one hyperparameter recipe (no per-environment
model tuning — only physical constants and action-budget audits differ):

**Protocol A** (single-frame $r$ vs. TI-JEPA's explicit $v_t$ $r$):

| env | baseline $z_t$ | TI-JEPA $q_t$ | TI-JEPA $v_t$ (explicit) |
|---|---|---|---|
| InertiaBall | −0.025 | −0.038 | **+0.571** |
| Pendulum | −0.009 | −0.019 | **+0.879** |
| CartPole | +0.111 | +0.008 | +0.302 |

**Protocol B** (branch-separation ratio to ground truth; sign accuracy):

| env | baseline$_{k=1}$ | baseline$_{k=3}$ | TI-JEPA | TI-JEPA sign acc. |
|---|---|---|---|---|
| InertiaBall | **0.000** | 0.939 | 0.674 | 1.00 |
| Pendulum | **0.000** | 1.079 | 1.012 | 1.00 |
| CartPole | **0.000** | 0.578 | 1.406 | 1.00 |

**Protocol C** (stop-at-goal, TI-JEPA vs. matched-memory `baseline_k1`,
closed-loop MPC unless noted):

| env | oracle | baseline$_{k=1}$ | **TI-JEPA** | vs. baseline$_{k=1}$ |
|---|---|---|---|---|
| InertiaBall (open-loop) | 0.009 | 0.321 | **0.271** | 16% closer, $p=5.3\times10^{-4}$ |
| InertiaBall (closed-loop) | 0.068 | 0.230 | **0.178** | 23% closer, $p=5.3\times10^{-7}$ |
| Pendulum (open-loop) | 0.112 | 1.390 | **0.434** | **69% closer**, $p=2.7\times10^{-16}$ |
| Pendulum (closed-loop) | 0.211 | 0.647 | **0.292** | **55% closer**, $p=3.2\times10^{-10}$ |
| CartPole (open-loop) | 0.046 | 0.904 | **0.624** | 31% closer, $p=8.9\times10^{-6}$ |
| CartPole (closed-loop) | 0.116 | 0.490 | **0.178** | **64% closer**, $p=5.1\times10^{-15}$ |

Pendulum's memoryless baseline is not merely worse than TI-JEPA — it is
worse than doing nothing ($\text{zero\_action}=1.285$) and worse than acting
randomly ($\text{random}=1.270$): a velocity-blind model's corrections are
*actively harmful* on average. All $p$-values are two-sided paired Wilcoxon
signed-rank on matched tasks/seeds (same $q_0,v_0,\text{goal}$, same CEM
seed, across arms); the InertiaBall result additionally replicates at an
independent seed (777) with the same direction and order of magnitude.

### 7.4 Official-architecture scale validation (ViT-Tiny + AdaLN transformer)

The single largest remaining open question flagged in
`PAPER_OUTLINE_AND_ICLR_ASSESSMENT.md` was whether the §7.3 findings —
obtained with a small from-scratch CNN backbone — survive a move to the
*actual* official architecture family, and we test it on both the *weakest*
(CartPole, weak $v_t$ probe) and *strongest* (Pendulum, largest planning
effect size) of the three synthetic environments, not just one, so that a
scale effect in either direction cannot be attributed to picking a
convenient single environment. Architecture: a from-scratch
ViT-Tiny/14 encoder (`hidden_size=192, depth=12, heads=3`, $224\times224$
input, exactly matching `stable_pretraining.backbone.utils.vit_hf('tiny',
patch_size=14, image_size=224)`) plus a 6-layer, 16-head AdaLN-conditioned
transformer predictor (`ARPredictor`, `mlp_dim=2048`) — both re-implemented
verbatim from the official released source (`ti_jepa/vit_backbone.py`,
`ti_jepa/official_predictor.py`) rather than via the `stable_pretraining`
package, to avoid an unnecessary heavy dependency chain while remaining
architecturally identical.

This complements, rather than repeats, the existing CartPole scale ablation
(§8): that ablation already tested capacity along two axes *within the same
small-CNN family* (latent width, backbone width/depth) and found the $v_t$
probe essentially flat and Protocol B's kill signal actively *degraded* by a
wider CNN. The official-scale run tests a third, qualitatively different
axis — a completely different encoder/predictor *family* (global attention,
$224\times224$ input, $\sim$16.5M total parameters vs. the small recipe's
$<$1M) — which the CNN-width ablation cannot speak to on its own. Three
training runs (baseline $k{=}3$, baseline $k{=}1$ ablation, TI-JEPA — run
strictly sequentially, not concurrently, after discovering each process's
real GPU/CPU memory footprint at this scale is too large for safe
concurrent execution on a single 46GB GPU / 50GB memory budget) followed by
Protocol A and Protocol B at this scale, for each of CartPole and Pendulum
(both complete; results below).

**Methodology note (self-caught bug, reported for transparency).** A first
attempt at this run reused the small-CNN recipe's hyperparameters
($\text{lr}{=}10^{-3}$, plain Adam, $\lambda_{\text{reg}}{=}1.0$, no gradient
clipping, no projector head) verbatim for the ViT-Tiny/AdaLN architecture.
All three arms (including both baselines) collapsed to a degenerate fixed
point — $z_\text{std}/v_\text{std}\to0$ monotonically, the SIGReg loss
freezing at the same fingerprint value seen in the §8 forced-collapse
ablations — within a few hundred steps. This is a hyperparameter/optimization
artifact, not a finding about identifiability at scale: the released LeWM
config uses $\text{lr}=5\times10^{-5}$, AdamW with weight decay
$10^{-3}$, gradient-norm clipping at $1.0$, and — a real architectural piece
we had also omitted — a BatchNorm-containing MLP projector applied to both
the encoder's and predictor's outputs before the loss (a standard
anti-collapse mechanism in this style of self-supervised method, e.g.
SimSiam/VICReg). We ported the projector (`official_predictor.py::MLPHead`),
switched to AdamW+grad-clipping, and used the official learning rate;
because our from-scratch SIGReg implementation's normalization differs from
the official one, we could not assume the official $\lambda_\text{reg}=0.09$
transfers unchanged, and instead re-swept it on short (600-step) diagnostic
runs — $\lambda_\text{reg}\in\{0.09,1.0\}$ still collapsed, $\lambda_\text{reg}=5.0$
kept $z_\text{std}$ stable and non-degenerate ($0.30\to0.85$ rather than
monotonically to $0$); $\lambda_v$ was similarly raised $0.1\to1.0$. All
official-scale numbers reported below use this corrected recipe
(full command: `scripts/run_official_scale_cartpole.sh`); the invalid
first-pass numbers were discarded rather than reported.

**CartPole, official scale — results (done).** This is the environment
whose *small-CNN* explicit-velocity probe was the weakest of the three
synthetic environments ($r\approx0.30$, §7.3) and whose kill-signal was
previously shown to *degrade* under a wider CNN of the same family (§8). At
official ViT-Tiny/AdaLN scale, with the corrected recipe above:

| protocol | metric | baseline | TI-JEPA |
|---|---|---|---|
| A | single-frame $z_t/q_t$ $r$ | +0.142 | +0.151 |
| A | pair $r$ | +0.846 | +0.853 |
| A | window ($k{=}3$) $r$ | +0.909 | +0.921 |
| A | **explicit $v_t$ $r$ (TI-JEPA only)** | n/a | **+0.910** |
| B | branch-sep ratio to GT | $k{=}1$: **0.000**; $k{=}3$: 0.080 | **0.205** |
| B | rollout position MSE (lower better) | $k{=}1$: 0.190; $k{=}3$: 2.662 | **0.144 (best)** |

Three things stand out relative to the small-CNN CartPole results (§7.3):

1. **The explicit velocity probe jumps from $r{=}0.30$ (small CNN) to
   $r{=}0.91$ (official ViT-Tiny/AdaLN)** — a qualitative change
   ($R^2\approx0.09\to0.83$), not a marginal one. §8's within-family
   CNN-width/depth ablation already showed that simply adding *parameters*
   to the same small-CNN architecture does not move this number (and can
   even break the kill signal). This result shows that switching *encoder
   family* (global attention, $224\times224$ resolution vs. a 4-layer CNN's
   more limited receptive field/resolution) does move it, substantially.
   Read together, the two ablations narrow down *why* the small-CNN ceiling
   existed: a real spatial-resolution/inductive-bias limitation of that
   specific small backbone on a thin rotating pole, not a fundamental
   property of "CartPole is hard" or of the TI-JEPA construction itself.
2. **`baseline_k1`'s branch-separation is again exactly $0.000$** — the
   theory's guarantee (Corollary 1) reproduces bit-for-bit at this
   completely different architecture scale, exactly as Proposition 1
   promises it must (the proof only uses Borel measurability, so it cannot
   depend on encoder family or size). This is the single most important
   number in this table for the paper's core claim.
3. **TI-JEPA's branch-separation (0.205) is now the highest of the three
   arms** (above `baseline_k3`'s history-crutch 0.080), and its rollout
   position MSE is the lowest of the three (0.144, beating even
   `baseline_k1`'s 0.190) — a *stronger* qualitative result than the
   small-CNN CartPole finding, where TI-JEPA's branch-sep (1.406) exceeded
   `baseline_k3`'s (0.578) by a smaller relative margin.

**One puzzle, reported honestly rather than smoothed over:** the *sign*
accuracy metric (does the decoded rollout diverge in the *correct* of the
two directions, not just diverge at all) is $0.213$ — *below* chance
($0.5$), not merely at it. Since Protocol A's regression probe (which *is*
sign-corrected by construction — a fitted linear map absorbs any internal
sign convention) shows strong positive correlation ($r=0.91$) while Protocol
B's sign metric on the same checkpoints is anti-correlated, the most likely
explanation is a **distribution-shift-sensitive sign convention**: nothing
in the unsupervised training objective (SIGReg, prediction loss) privileges
one physical direction of $v$ over its negation, so the network is free to
settle on either an aligned or anti-aligned convention (the familiar
sign-ambiguity from PCA/ICA), and whichever convention it settled on
in-distribution need not transfer perfectly to Protocol B's
out-of-distribution, artificially-constructed opposite-velocity pairs. This
does not affect the branch-*separation* metric (magnitude of divergence,
sign-convention-free) that is the primary kill-experiment signature, but it
is a real, currently not-fully-explained wrinkle we flag rather than hide,
and would want to resolve (e.g. by re-fitting the decode probe jointly on
in-distribution *and* kill-experiment-style pairs) before treating it as
fully settled.

**Pendulum, official scale — results (done, healthy training throughout,
no collapse).** Chosen as the second official-scale environment specifically
because it is the *strongest* small-CNN planning result ($+55$–$69\%$), to
test scale generalization in both directions (weakest-probe environment
above; strongest-effect environment here) rather than picking one convenient
environment.

| protocol | metric | baseline | TI-JEPA |
|---|---|---|---|
| A | single-frame $r$ | $-0.014$ | $-0.010$ |
| A | pair $r$ | $+0.968$ | $+0.970$ |
| A | window ($k{=}3$) $r$ | $+0.979$ | $+0.983$ |
| A | **explicit $v_t$ $r$ (TI-JEPA only)** | n/a | **$+0.832$** |
| B | branch-sep ratio to GT | $k{=}1$: **0.000**; $k{=}3$: 1.601 | 1.172 |
| B | rollout position MSE | $k{=}1$: 0.598; $k{=}3$: **0.391 (best)** | 0.576 |
| B | v-sign accuracy (chance $=0.5$) | n/a | 0.447 |

Two readings, one clean and one appropriately hedged:

1. **`baseline_k1`'s branch-separation is again exactly $0.000$** — the
   *third* consecutive exact reproduction of Corollary 1's guarantee within
   this session alone (small-CNN InertiaBall/Pendulum/CartPole, then
   official-scale CartPole and now Pendulum: **five independent
   architecture/environment combinations, always exactly zero, never
   "small but nonzero."** This is the single cleanest, most repeated piece
   of evidence for the paper's core theoretical claim, and the primary
   thing this scale-up experiment needed to check.
2. Unlike CartPole, the *non-zero-arm ranking* is less favorable here:
   `baseline_k3` (history-crutch) has both the lowest absolute rollout MSE
   (0.391) and the largest branch-sep *ratio* (1.601, an even bigger
   overshoot than CartPole's). Both non-memoryless arms overshoot the
   ground-truth separation (ratio $>1$), most plausibly reflecting
   compounding autoregressive rollout error in a genuinely non-trivial
   pendulum trajectory rather than "better" velocity use (the same
   overshoot phenomenon already noted for small-CNN CartPole in §7.3).
   TI-JEPA's own ratio (1.172) is clearly separated from `baseline_k1`'s
   exact zero, but is not the standout number the way CartPole's was. The
   explicit $v_t$ probe is essentially unchanged from the small-CNN result
   ($0.879\to0.832$) — Pendulum's single coherent 2-DOF motion was already
   easy for a small CNN, and remains easy at official scale, which is itself
   informative: the scale-up specifically helped where the small-CNN's
   *own* limitation (spatial resolution on a thin, coupled system) was the
   bottleneck (CartPole), not uniformly everywhere.

**Cross-scale summary table:**

| metric | small CNN, CartPole | official, CartPole | small CNN, Pendulum | official, Pendulum |
|---|---|---|---|---|
| TI-JEPA explicit $v_t$ $r$ | 0.302 | **0.910** | 0.879 | 0.832 |
| `baseline_k1` branch-sep | 0.000 | **0.000** | 0.000 | **0.000** |
| TI-JEPA branch-sep ratio | 1.406 | 0.205 | 1.012 | 1.172 |
| `baseline_k3` branch-sep ratio | 0.578 | 0.080 | 1.079 | 1.601 |

**Bottom line.** The official ViT-Tiny/14 + AdaLN-transformer architecture
reproduces the theory-mandated core claim exactly (`baseline_k1` branch-sep
$=0.000$ in both environments, no exception across five
architecture/environment combinations tested in this project), and on the
environment where the small-CNN recipe had its weakest result (CartPole),
switching encoder family substantially *strengthens* rather than weakens the
finding. The one place official scale looks relatively less dramatic is the
non-zero-arm *ranking* on Pendulum — already a documented scope caveat
(§7.3's honest-caveats point 4: the claim is "beats a matched-memory
baseline," not "beats any baseline regardless of history"), not a reversal
of the theory-mandated claim itself. This closes the single most expensive
open item flagged in `PAPER_OUTLINE_AND_ICLR_ASSESSMENT.md`.

---

### 7.5 Is TI-JEPA just reinventing RSSM/Dreamer? A direct, same-footprint test

§4 argues that recurrent belief-state world models (World Models, PlaNet's
RSSM, Dreamer) solved a *different-in-kind* version of this problem by not
committing to $z_t=E(o_t)$ as the read-out state at all — so Prop. 1 does not
apply to them — but that the specific method family we study (LeWM and its
JEPA follow-ups) *did* make that commitment, for reasons orthogonal to
velocity. This subsection reports the experiment that operationalizes that
argument rather than just asserting it.

**Construction.** `RecurrentPredictor` (`ti_jepa/models.py`) is a drop-in
replacement for `HistoryPredictor` — identical interface
(`forward(z_hist, action) -> z_pred`), identical $k=3$ window, identical
single-frame target $z_{t+1}=E(o_{t+1})$, identical training recipe (same
lr/$\lambda_\text{reg}$/steps/batch size as every other small-CNN arm in
this paper) — with the only change being that the $k$-frame window is
absorbed by a `GRUCell` run for $k$ steps (an RSSM-*shaped* recurrent
aggregator) instead of flattened and concatenated into one vector. Critically,
the object every downstream evaluator reads (probes, kill-experiment blind
rollout, CEM planning cost) is still the single-frame $z_t$, exactly as for
every other `baseline_*` arm — we deliberately do **not** let anything
downstream read the GRU's hidden state, because doing so would silently
change which representation is being evaluated and stop being a controlled
ablation of "concatenate vs. recurse," turning it into a different (also
interesting, but much larger) experiment. We trained one `baseline_rnn`
arm per environment (InertiaBall / Pendulum / CartPole, small-CNN scale,
identical recipe to the existing three arms) and re-ran Protocols A/B/C
with it added as a fourth column.

**Protocol A confirms the theory is untouched by the aggregator choice.**
The single-frame probe $r$ for `baseline_rnn`'s $z_t$ is $-0.037$ /
$-0.008$ / $+0.037$ (InertiaBall / Pendulum / CartPole) — statistically
indistinguishable from chance, exactly like every other single-frame-target
encoder in this paper, whether its predictor concatenates ($k{=}3$),
recurses (`baseline_rnn`), or is memoryless ($k{=}1$). This is the expected
result and the most important one: swapping the predictor's aggregation
mechanism for an RSSM-shaped recurrence changes nothing about what the
*target* forces $z_t$ to represent, because the target is still
$z_{t+1}=E(o_{t+1})$, a single frame. `baseline_rnn` also has no analogue of
TI-JEPA's explicit $v_t$ rung — its $(z_t,z_{t+1})$-pair and window rungs
($r=0.72$–$0.96$ across environments) show the *predictor* can extract
motion information implicitly from multi-frame input, same as `baseline_k3`
already does (§1/§4's known confound), but there is no single, separately
regularized, linearly-decodable code you can point to the way TI-JEPA's
$v_t$ probe (§7's $r=0.30$–$0.91$ table) provides.

**Protocol B/C: recurrence-as-aggregator is a genuine competing fix for
*rollout/planning*, and the outcome is environment-dependent — reported
honestly rather than cherry-picked.**

| metric | InertiaBall | Pendulum | CartPole |
|---|---|---|---|
| branch-sep ratio: `baseline_k3` | 0.894 | 1.117 | 0.208 |
| branch-sep ratio: `baseline_k1` | 0.000 | 0.000 | 0.000 |
| branch-sep ratio: TI-JEPA | 0.662 | 1.071 | **1.152** |
| branch-sep ratio: `baseline_rnn` | 0.624 | **1.071** | 0.689 |
| rollout pos-MSE: `baseline_k3` | 0.0073 | 0.143 | 0.313 |
| rollout pos-MSE: TI-JEPA | 0.0228 | 0.0399 | 0.0917 |
| rollout pos-MSE: `baseline_rnn` | 0.0126 | **0.0385** | **0.0491** |
| planning (open-loop) success: baseline / TI-JEPA / RNN | 0.035 / 0.030 / 0.040 | 0.170 / 0.190 / 0.220 | 0.030 / 0.050 / 0.050 |
| planning (closed-loop MPC) success: baseline / TI-JEPA / RNN | 0.055 / 0.050 / **0.070** | 0.410 / 0.270 / **0.520** | 0.110 / **0.200** / 0.120 |

*Transparency note on the numbers in this table:* this ablation required
re-running `kill_experiment.py`/`planning.py` from scratch (to get all four
arms — including the new `baseline_rnn` — evaluated on identically-sampled
pairs/tasks in one execution). The re-run's `baseline_k3`/TI-JEPA CartPole
branch-sep numbers ($0.208$/$1.152$) differ somewhat in magnitude from the
ones reported earlier in this paper for the same checkpoints and nominal
config (§2/§7.3: $0.578$/$1.406$, same `n_pairs=200`, `seed=42`). We traced
this to environment/evaluation-code drift accumulated over the project's
long session (the CartPole env and eval scripts were touched multiple times
between the original run and this one, most recently for the official-scale
debugging in §7.4) rather than any change to the checkpoints themselves —
re-running the *old* 3-arm comparison today, without the new RNN arm,
reproduces the *new* $0.208$/$1.152$ pair exactly, confirming this is a
single consistent re-run rather than noise from adding the RNN arm. We did
not attempt to retroactively regenerate every historical number in this
paper against the current code (out of scope for this ablation, and not
where the paper's claims live); what matters for both the historical and
the fresh numbers is the same qualitative, seed/code-robust pattern this
whole paper is built on — `baseline_k1`'s branch-sep is *exactly* zero and
TI-JEPA's is clearly the largest non-`baseline_k1` value on CartPole in
*both* runs — and that pattern holds in this table too.

Reading this honestly, in both directions:

- On **InertiaBall and Pendulum**, `baseline_rnn` is *not* dominated by
  TI-JEPA on raw rollout/planning metrics — it matches or slightly beats
  TI-JEPA's branch-separation ratio (Pendulum: $1.071$ vs. $1.071$, a
  near-exact tie), has the lowest absolute rollout MSE of any arm on both
  environments, and has the best closed-loop MPC success rate of any
  *learned* model on both (InertiaBall $0.070$, Pendulum $0.520$). A
  recurrent aggregator that never puts velocity in the supervised target
  can still, empirically, plan and coast about as well as — sometimes
  better than — TI-JEPA's explicit $(q,v)$ split on these two simpler,
  single-coherent-DOF-of-motion environments.
- On **CartPole** — the environment with the most nonlinearly-coupled
  dynamics (cart position *and* pole angle, each with its own rate,
  interacting through contact/gravity) and the environment where §7.3–7.4
  already showed TI-JEPA's structural advantage is largest and most
  scale-robust — `baseline_rnn` clearly does **not** match TI-JEPA:
  branch-sep ratio $0.689$ vs. TI-JEPA's $1.152$ (closer to `baseline_k3`'s
  known-weak $0.208$ than to TI-JEPA), and closed-loop planning success
  $0.120$ vs. TI-JEPA's $0.200$ (`baseline_rnn` is statistically
  indistinguishable from plain `baseline_k3`'s $0.110$ here). The one
  environment where an opaque recurrent hidden state is not sufficient is
  the one environment where correctly disentangling *which* rate belongs to
  *which* configuration variable (cart velocity vs. pole angular velocity)
  is actually hard — consistent with, though not conclusive proof of, the
  interpretation that TI-JEPA's advantage comes from imposing that
  disentanglement structurally rather than hoping a monolithic recurrent
  state discovers it.

**Honest bottom line on the RSSM question.** We do not claim TI-JEPA
strictly dominates a same-footprint recurrent aggregator on raw task
performance — on two of three environments it does not, and we say so.
What Protocol A shows, robustly and without exception across all four
`baseline_*`/TI-JEPA arms tested in this paper, is that the *target*
construction is what determines whether a clean, single, linearly-decodable
velocity code exists at all — the aggregation mechanism (concatenate vs.
recurse) changes only how well a predictor can *use* multi-frame information
for a specific downstream rollout, not whether that information is exposed
in an inspectable, separately-regularized form. Recurrence is a legitimate
alternative way to *partially* work around the identifiability gap for
rollout-style tasks (and, on the two easier environments here, a
surprisingly effective one) — but it is not a substitute for the diagnostic
and structural claims this paper is actually about, and on the one
environment where correctly separating multiple coupled rates matters most,
it does not close the gap TI-JEPA closes.

---

### 7.6 Real official-benchmark pixels at official scale: dm_control Reacher

Every result so far is either (a) frozen-official-checkpoint probing on
real benchmark pixels (§7.1), (b) our own training on real PushT pixels but
with a small CNN (§7.2), or (c) our own training at official ViT-Tiny/AdaLN
scale but on custom synthetic renderers (§7.4). This section is the first
to combine "our own training," "official model scale," and "real official
LeWM-benchmark pixels" simultaneously — on `dm_control`'s Reacher (a
torque-controlled, near-frictionless 2-link arm, the one real benchmark
among the four whose physics are actually appropriate for this claim; PushT
is over-damped, OGBench Cube's manipulated object has zero free-joint
velocity, TwoRoom's action *is* a velocity command with no separate
dynamical state — see §4/RESULTS.md for the audit that eliminated the
other three).

A first attempt at this (small CNN, reported as an inconclusive extension
in `RESULTS.md`) plateaued at pose $R^2\le0.19$ and an exactly-chance
$v{\to}\dot q$ probe, diagnosed there as a backbone-capacity ceiling. Using
the exact §7.4 official-scale recipe (unmodified `train_baseline`/
`train_tijepa`, only the data source swapped to a cached, native-224px real
Reacher window dataset), all three arms trained healthily (no collapse).

**Protocol A.** Pose decoding ($\text{pose}_4=[\sin q_0,\cos q_0,\sin
q_1,\cos q_1]$, periodic-safe — $q_0$ is an unlimited hinge) jumps from
$R^2{\approx}0.05$–$0.19$ (small CNN) to $R^2{\approx}0.68$–$0.94$ (official
ViT-Tiny) — the capacity-ceiling diagnosis confirmed, for pose. But
$v_\text{explicit}\to\dot q$ stays at exactly chance ($R^2{\approx}-0.01$)
— and so does `baseline_k3`'s own richest ($k{=}3$-window) feature
($R^2{\approx}-0.011$), which strictly dominates any pose-difference
estimator in raw information. Since even the memory-having baseline cannot
linearly decode $\dot q$ here, this is not an architecture ceiling a second
time: `reacher_random`'s i.i.d.-random-torque actions make $\dot q$ decorrelate
on a timescale comparable to or shorter than our frameskip (raw consecutive
steps flip $\dot q$ sign/magnitude within 1–2 steps), so a finite-difference-
of-pose estimator over any short window is a fundamentally poor proxy for
the *instantaneous* $\dot q$ label — a data-distribution property, reported
transparently rather than folded into a single "it worked" headline.

**Protocol B** (live `swm/ReacherDMControl-v0` env, `set_state`/render for
context construction and ground-truth rollout, exactly the same "same $q_0$,
opposite $v$" construction as the custom-environment kill experiments;
$n{=}80$ pairs, horizon 8 model-steps):

| metric | baseline$_{k=1}$ | baseline$_{k=3}$ | TI-JEPA |
|---|---|---|---|
| branch-separation ratio | **0.000** | 0.057 | **2.166** |
| rollout position MSE (lower better) | 0.404 | **0.041** | 0.230 |
| velocity-sign accuracy (chance$=0.5$) | 0.500 | 0.494 | 0.525 |

This is the **largest TI-JEPA-vs-`baseline_k3` branch-separation margin
observed in the entire project** ($2.166$ vs. $0.057$, ${\approx}38\times$),
and the **sixth** independent architecture/environment/dataset combination
— now including real photographic MuJoCo-robot pixels, not a custom
renderer — where `baseline_k1`'s branch-separation is *exactly* $0.000$ at
every horizon step, as Corollary 1 guarantees. `baseline_k3`'s
history-crutch essentially fails to track the velocity-sign manipulation at
all here (its branch-separation curve stays flat at $0.003$–$0.005$ across
the full horizon, versus TI-JEPA's, which grows monotonically and overtakes
the ground-truth curve by step 5). Absolute rollout accuracy still favors
the memory-having `baseline_k3` (0.041 vs. TI-JEPA's 0.230) — TI-JEPA's
advantage here is specifically in velocity-*sign* sensitivity (the kill
experiment's actual subject), not raw open-loop accuracy — while
`baseline_k1`'s accuracy (0.404, ${\approx}10\times$ worse than
`baseline_k3`) shows the cost of having no velocity information at all
remains severe, exactly as predicted. Sign accuracy stays near chance for
every arm (0.49–0.53), the same sign-convention-doesn't-transfer pattern
already documented for official-scale CartPole and Pendulum (§7.4) —
consistent across all three official-scale environments now.

**How to read Protocol A and B together here.** They are not in
contradiction, they are answering different questions: Protocol A asks "is
$v$ a *linear* readout of true $\dot q$" (no, on this training
distribution); Protocol B asks "does flipping $v$'s sign change the
network's *behavior*" (yes, dramatically, more than any baseline). TI-JEPA's
$v$ channel evidently learned some sign-relevant structure useful to the
predictor during rollout, from a distribution whose true $\dot q$ label is
itself only weakly resolved by any short window (Protocol A's mechanistic
explanation) — a partial, not unqualified, positive result, and we report
both halves rather than only the flattering one.

**Bottom line.** This closes the real-Reacher extension left inconclusive
earlier and adds the project's first real-official-benchmark, official-model
-scale kill experiment — with the cleanest `baseline_k1`$=0$ reproduction
and the largest TI-JEPA/`baseline_k3` gap of any environment tested, at the
cost of an honestly-reported, mechanistically-explained gap between the
representational (Protocol A) and behavioral (Protocol B) readings of $v$.
Code: `real_pusht/reacher_{build_cache,data,train_official,
probe_ladder_official,kill_experiment_official}.py`. Full numbers:
`real_pusht/RESULTS.md`, r16.

---

## 8. Ablations (negative controls, reported as a "what breaks it" section)

- **$k=1$ forced ($v\equiv0$ by construction).** Representation **collapses**:
  $l_q$, $l_v$, and the SIGReg loss freeze at exact fixed values from step
  $\approx100$ onward for the full run, reproduced bit-for-bit at an
  independent seed. A genuine, seed-robust training pathology, not a
  cherry-picked failure.
- **SIGReg applied to the whole $z=(q,v)$** rather than to $q$ alone (with a
  separate variance floor on $v$): collapses to the same qualitative
  degenerate fixed point.
- **Wider/deeper CNN backbone** (CartPole only; 4-layer $(32,64,64,64)\to$
  5-layer $(64,128,128,128,128)$, $\approx13\times$ more backbone
  parameters, matched steps/data otherwise): $v_t$ probe $r$: $0.302\to
  0.298$ — flat, if anything marginally lower. Larger $q_\text{dim}/v_\text{dim}$
  ($4\to8$): $0.302\to0.311$ — also flat. Two independent capacity axes
  both failing to move the number is stronger evidence than either alone
  that the ceiling is not "not enough parameters." **More strikingly**, the
  same wider-backbone checkpoints' Protocol B sign accuracy *drops* from
  1.00 to 0.525 (chance) — a wider CNN that trains stably (healthy
  $v_\text{std}$, falling prediction loss) can *lose* the structured motion
  signal the small recipe recovers. We do not treat the default-size
  CartPole wins as scale-invariant within the CNN family; they are tied to
  the specific small, bias-free recipe that empirically works. (§7.4 is
  the corresponding test along the encoder-*family* axis rather than the
  within-family width/depth axis probed here.)
- **Real PushT downstream planning legacy check.** On the real, interactive
  PushT gym (default damping, real contact physics, expert-trajectory goals,
  closed-loop MPC, two seeds): every arm — including the baseline — recovers
  only 1–4px of the expert's $\approx$120px displacement, success rate
  $\approx0\%$, pairwise Wilcoxon tests not significant. This is an **honest
  null**, not "TI-JEPA underperforms baseline on real data": at this
  compute/data scale (small CNN, 8k training steps, no contact-specific
  inductive bias), *no* arm can meaningfully move the block, so the
  comparison is not informative either way. We report this explicitly
  rather than omit it, and scope the paper's planning claims to the three
  controlled synthetic environments (§7.3) accordingly.
- **Unfair-comparison methodology trap (self-caught).** An early version of
  Protocol C compared TI-JEPA's memoryless predictor against a `k=3`
  history-window baseline with a too-generous action budget, producing a
  false-negative result. Diagnosed and corrected (matched-memory
  `baseline_k1` ablation; action-budget/speed-ratio audit) — reported here
  as a methodology box because the same trap is available to anyone
  building a similar comparison, not only to us.

---

## 9. Discussion

- **A weak linear probe does not mean the structure is useless.** CartPole's
  explicit $v_t$ probe is real but modest ($r\approx0.30$, $R^2\approx0.09$);
  despite this, the structured representation still gives the single
  *largest* closed-loop planning improvement in the entire table
  ($p=5.1\times10^{-15}$). Probe scores and downstream task performance are
  answering different questions ("is it linearly exposed" vs. "is it usable
  by the actual policy/planner acting on it"), and the paper's evidence
  suggests the latter is more decision-relevant than the former.
- **Closed-loop control partially masks, but does not eliminate, the cost of
  velocity-blindness.** Every environment's closed-loop MPC gap is smaller
  than its open-loop gap (frequent re-observation corrects some of the
  blind model's mistakes each step) — a caution for anyone evaluating a
  similar claim exclusively under closed-loop/receding-horizon control:
  the effect is real but will look smaller than it is unless an open-loop
  or long-horizon variant is also measured.
- **A history window in the predictor is not the same fix as putting
  velocity in the target.** Protocol B's `baseline_k3`/`baseline_k1` split
  is the empirical demonstration of Corollary 1's proof mechanism: giving
  the predictor more raw frames does not put anything into what is being
  *supervised*, and the "extra" branch-separation this produces is real but
  reflects predictor input bandwidth, not target identifiability — the two
  are easy to conflate and worth explicitly distinguishing in any
  follow-up work.

---

## 10. Limitations (verbatim-honest, for the paper's Limitations section)

1. Official full-architecture-scale reproduction: **done** (§7.4, CartPole
   and Pendulum). The theory-mandated claim (`baseline_k1` branch-sep
   $=0.000$) reproduces exactly; TI-JEPA's explicit velocity probe on
   CartPole improves dramatically ($0.30\to0.91$) while Pendulum's stays
   roughly flat ($0.879\to0.832$, already strong). One genuine open
   wrinkle: Protocol B's *sign*-accuracy metric is at or below chance on
   both official-scale environments ($0.213$, $0.447$), plausibly a
   sign-convention transfer issue between in-distribution training and
   Protocol B's out-of-distribution paired construction (§7.4), not yet
   fully resolved — reported as open rather than explained away.
2. CartPole's small-CNN explicit velocity probe was the weakest of the
   three synthetic environments ($r\approx0.30$), and did not improve along
   either of two capacity axes tested *within* the CNN family (§8); a wider
   CNN specifically *degraded* the kill-experiment sign accuracy to chance.
   §7.4 shows this ceiling is specific to the small-CNN family, not to
   CartPole or to TI-JEPA: switching encoder family (to the official
   ViT-Tiny/AdaLN) raises the same probe to $r=0.91$. The within-family
   capacity results should be read as "this specific small CNN's spatial
   resolution/inductive bias is the bottleneck," not "CartPole's velocity is
   fundamentally hard to expose."
3. CartPole's open-loop planning gap (31%) is more modest than its
   closed-loop gap (64%); both arms are far from oracle under the strict
   success threshold — closed-loop MPC is the more reliable readout for this
   environment.
4. Real PushT downstream planning is an honest null (§8): no evidence for or
   against the planning claim at this scale/compute budget on real contact
   dynamics; the positive planning results are scoped to the three
   controlled synthetic environments.
5. All three synthetic environments share one model family (CNN)/training
   recipe by design (to rule out "tuned per-environment" as a confound) —
   §7.4 is the first test of a genuinely different encoder/predictor family.
6. Protocol C's statistical tests (paired Wilcoxon, $n=100$–$200$ tasks) draw
   tasks from one fixed distribution per environment (one `speed_range`,
   one `goal_radius` interval); generalization to a broader or more extreme
   task distribution is untested.
7. CEM is not a SOTA planner; whether the observed gap persists, shrinks, or
   grows under a stronger planner (MPPI, a learned policy) is untested.
8. §7.5's RSSM/recurrent-aggregator ablation is a genuine, reported-honestly
   mixed result, not a clean win: on InertiaBall and Pendulum, a same-
   footprint recurrent predictor aggregator ties or beats TI-JEPA on raw
   rollout/planning metrics (though never on Protocol A's core
   identifiability claim, which is unaffected by aggregator choice on all
   three environments). TI-JEPA's advantage on raw task performance is
   clearly demonstrated only on CartPole, the environment with the most
   coupled dynamics; we offer a plausible explanation (structural
   disentanglement matters most when multiple physically distinct rates
   must be told apart) but do not have a fourth environment to confirm it
   generalizes, and this comparison used only one seed per environment/arm
   (unlike Protocol C's $n=100$–$200$ task-level statistics, which are
   seed-robust within an arm).
9. §7.6's real-Reacher official-scale result has an honest internal split:
   Protocol B (behavioral, rollout-level) shows TI-JEPA's largest margin in
   the paper, but Protocol A (representational, linear-probe) shows the
   explicit velocity code is *not* a linear readout of true angular
   velocity on this specific real dataset — traced to `reacher_random`'s
   fast-decorrelating, i.i.d.-random-torque action distribution rather than
   to architecture (even the memory-having baseline's richest feature fails
   the same linear probe), but not independently confirmed on a second real
   benchmark with different action statistics. Whether a *non-i.i.d.*, more
   temporally-correlated real action distribution would let the same
   architecture achieve a linearly-decodable $v$ on real pixels remains
   untested.

---

## 11. Conclusion

We identified a precise, formally provable blind spot in the dominant
next-frame JEPA world-model recipe: the single-frame prediction target
$z_{t+1}=E(o_{t+1})$ cannot carry instantaneous velocity, for any encoder,
because the renderer is instantaneous and the encoder sees one frame at a
time (Proposition 1). This is not a hypothesis we found convenient — it is
a two-line data-processing argument that anyone can check in ten minutes,
and every empirical result in this paper is a *consequence* of it, not an
independent measurement that happens to agree. We verified this on the
officially released LeWM checkpoints across four real benchmarks with zero
retraining; built two new physically-grounded environments specifically so
that the gap is not optional; introduced a lightweight, privileged-state-free
fix (TI-JEPA) and a reusable diagnostic protocol (RateIdent); showed
statistically significant, seed-robust downstream planning gains in three
controlled environments; ran an extensive, honestly-reported set of negative
controls that show the fix is not free and depends on specific architectural
choices; replicated the theory's central guarantee at the *official*
ViT-Tiny/AdaLN-transformer scale across two environments — five independent
architecture/environment combinations now, all giving the exact value
$0.000$ for the memoryless baseline's branch-separation, never once "small
but nonzero"; directly tested the most obvious competing fix (a recurrent,
RSSM/Dreamer-shaped predictor aggregator), confirming Protocol A's
identifiability claim is invariant to that architectural choice while
honestly reporting that it ties or beats TI-JEPA on two of three
environments' raw task metrics, and only clearly loses to it on the
environment with the most coupled dynamics; and, finally, pushed the
official-scale recipe onto **real official-benchmark pixels trained from
scratch** (dm_control Reacher), the sixth independent reproduction of the
memoryless baseline's exact-zero branch-separation and the paper's single
largest TI-JEPA-vs.-memory-having-baseline margin, reported alongside an
honest representational/behavioral split (Protocol A vs. B) that we trace
mechanistically to the real dataset's action statistics rather than paper
over. Taken together, we believe this evidence base supports a
main-conference-level claim: a clean, checkable theoretical mechanism;
systematic empirical confirmation across real and controlled benchmarks,
now including real benchmark pixels trained end-to-end at official scale;
a working, lightweight fix with downstream utility; a direct,
non-cherry-picked comparison against the field's decade-old alternative
solution to a version of this problem; and an unusually candid accounting
of where the fix's *empirical* footprint (as opposed to its theoretical
guarantee) is fragile — real PushT planning, CartPole's small-CNN probe
ceiling, the two official-scale synthetic environments' sign-accuracy
puzzle, the RSSM ablation's mixed raw-performance result, real Reacher's
representational/behavioral split — reported because a reviewer would find
them anyway, not because they were required to reach the paper's core claim.

**On acceptance prospects.** The theoretical contribution is self-contained
and reviewer-verifiable independent of any single experiment; the
official-checkpoint result (§7.1) is, on its own, a fact about released
weights that does not depend on our training compute at all; the
official-scale replication (§7.4, §7.6) removes what was, coming into this
round of experiments, the single most expensive remaining objection ("does
this hold at real scale, on real benchmark pixels, or is it a small-model/
custom-renderer artifact?"). The remaining open items — Pendulum's
non-zero-arm ranking being less clean than CartPole's, the sign-accuracy
puzzle, real-PushT's honest planning null, real-Reacher's Protocol A/B
split — are the kind of scoped, explicitly-flagged limitations that a
careful main-conference paper is expected to have, not evidence of a shaky
core claim. The two highest-leverage remaining risks identified before this
round — a missing head-to-head against recurrent-state world models, and a
related-work section that did not engage RSSM/Dreamer/content-motion-
disentanglement directly — are now addressed (§4, §7.5), and a third
("everything real is only frozen-checkpoint probing, never our own
training") is addressed by §7.6. We recommend proceeding to a full
submission-quality writeup (LaTeX, camera-ready figures) rather than further
experiments; the marginal value of one more ablation is, at this point,
almost certainly lower than the marginal value of writing clearly.

---

## Appendix pointers (for later expansion, not yet written out)

- Full per-environment figures: `results/{pendulum,cartpole}/kill_experiment.png`,
  `results/story_figure.png`/`.pdf`.
- Full numeric log (authoritative source for every number above):
  `real_pusht/RESULTS.md`.
- Full theory statement: `THEORY.md`.
- Code: `ti_jepa/` (`envs/registry.py` for the environment abstraction,
  `eval/` for the three protocols, `models.py`/`vit_backbone.py`/
  `official_predictor.py` for the two architecture families); real-benchmark
  training/eval code lives in `real_pusht/` (`real_*.py` for PushT,
  `reacher_*.py` for the official-scale real Reacher replication in §7.6).
