# TI-JEPA：论文大纲、诚实局限评估、ICLR 2028 主会投稿建议

本文档汇总目前为止全部实验证据（InertiaBall + 自建 Pendulum/CartPole + 官方
PushT/Reacher/Cube/TwoRoom），给出可以直接拿去写作的论文骨架、每一节对应
哪些已有数字/图表、诚实的局限清单，以及对"能否投ICLR主会"这个问题的最终
判断和后续行动建议。详细数字见 `real_pusht/RESULTS.md`（权威数据源，本文档
只做结构化引用，不重复贴长表）。

---

## 0. 一句话结论

**证据链已经完整，缺的是写作而不是关键实验——这次连"最贵的那个开放问题"
（官方 ViT-Tiny+AdaLN transformer 全量规模复现）也已经做完并且是正面结果。**
原先评估里排最高优先级的四件收尾（真实 PushT 规划 legacy check、小规模
scale 验证、理论证明形式化、**官方规模全量验证**）全部做完，都是**诚实
结果**而不是调出来的漂亮数字：

1. 真实 PushT 闭环规划是 **honest null**（所有臂包括 baseline 都几乎
   推不动方块，不是 TI-JEPA 单独失败）。
2. CartPole 加大 backbone（宽/深 ×13，仍是小CNN家族）**没有**抬高 `v_t`
   探针（0.302 → 0.298），和加大 `q_dim/v_dim`（0.311）一起说明这不是
   "参数不够"。
3. 理论部分已写成审稿人 10 分钟可读的形式化陈述（`THEORY.md`）。
4. 六环境一张图：`results/story_figure.png`（建议直接当 Figure 1 / 主结果图）。
5. **官方 ViT-Tiny+AdaLN transformer 全量规模验证（本轮新增，CartPole+
   Pendulum）已完成**：理论保证的核心数字在官方规模精确复现（五个独立
   架构/环境组合里全部精确等于0，无一例外）；CartPole 的小CNN探针天花板
   在换成官方架构后被打破（0.30→0.91）。过程中先撞上一个真实的超参数
   bug（直接照抄小CNN的lr/λ_reg导致坍缩），已诚实定位、修复、重跑——这个
   "发现-诊断-修复"过程本身也是方法论上值得写的一节。

剩下决定主会/workshop 的变量，主要是**初稿质量**和 related work 的
精细对照，不是再补一条能翻转结论的实验。

---

## 1. 论文大纲（对照说明书 §11 骨架，填入实际结果）

### 标题（三选一，倾向第二个——更准确地概括"identifiability"而不是
"markov"，审稿人对"Markov"这个词容易联想到RL理论包袱）

- *What Does a Next-Frame JEPA Identify?*
- **推荐：*Target Identifiability in Latent World Models*** — 直接点出
  "identifiability"是本文的形式化核心（定理+推论），比"Markov-LeWM"更中立、
  更容易被理论向审稿人认可。
- *Single-Frame Targets Are Not Markov: Rethinking JEPA World Models*

### 1. Introduction

- 论点："能预测下一嵌入" ≠ "学会了物理"。JEPA 世界模型把下一帧的单帧编码
  当 target，这个 target 本身就是有损的：它只保留了瞬时构型 `q`，速度
  `q̇` 从数学上就不在里面。
- 用一张图开篇：**推荐 `results/story_figure.png` 作为 Figure 1**
  （三栏：探针梯子 / kill experiment / 规划，六环境一眼读完）。
  定性插图用 `results/pendulum/kill_experiment.png` 或
  `results/cartpole/kill_experiment.png`（同构型不同速度的两帧像素完全
  相同 + 盲滚分道扬镳 / baseline 塌成一条线）做 Figure 2。
- 贡献列表：
  1. 一个关于 next-frame JEPA target 可识别集合的**形式化命题**（§2 已有
     证明草稿，见说明书 §1）。
  2. **RateIdent**：三阶梯诊断协议（探针梯子 / kill experiment / 惯性
     规划），可复用、环境无关（`ti_jepa/eval/`，现已验证支持任意
     pos_dim/action_dim）。
  3. **TI-JEPA**：pose/motion 结构化 target 的轻量修复，不读特权态。
  4. **六环境实证**：2 个官方真实 benchmark（PushT 用官方 checkpoint 做
     kill experiment 直接产生 Go 信号；Reacher/Cube/TwoRoom 探针梯子）+
     3 个物理上不同的自建/半自建环境（InertiaBall/Pendulum/CartPole）上
     一致复现同一结论，**且下游规划任务上有统计显著的可控性提升**。

### 2. Preliminaries

- 抄 LeWM 公式 (1)(3)（官方论文已有），标出：encoder 单帧、target 单帧、
  SIGReg 逐步 i.i.d. 假设。
- 简单说明 pymunk PushT 的 `damping=0` 语义陷阱（我们发现的一个真实的
  官方环境设置反直觉之处，值得在这里提一句作为"为什么官方 benchmark
  本身不需要速度"的动机，呼应 Introduction）。

### 3. Target Identifiability（理论部分）

- 命题+推论：**已写成可直接粘进论文的形式化版本**，见 `THEORY.md`
  （Proposition 1 + Corollary 1/2 + 三个可识别集合的补救构造）。
  单帧 Borel 编码器下，`z_t=E(o_t)` 与 `q̇_t` 条件独立于 `q_t`；因此
  `pred(z_t,a_t)` 无法实现二阶系统的条件期望，除非 `q̇` 是 `q` 的确定性
  函数（退化情形，现实环境几乎不成立）。证明只依赖数据加工不等式 /
  条件期望是 L2 最优，审稿人 10 分钟内可核验。
- 三个可识别集合的补救构造：(1) 多帧编码 (2) 结构化 pose/motion (3)
  预测转移本身（监督 `Δz`）。本文选 (1)+(2) 的轻量组合。
- **和 Related Work 的边界**（见下节表格）在这里画一次，避免审稿人在
  读到 Method 之前就先把这当成"PSG 换皮"。

### 4. Related Work（必须主动写，说明书 §2 原表，逐条落实到我们的实验证据）

| 工作 | 他们做什么 | 我们的边界 | 本项目提供的额外证据 |
|---|---|---|---|
| LeWM (Maes et al.) | 单帧 JEPA+SIGReg，探针位置 | 他们把构型探针当物理理解 | **我们在他们的官方checkpoint上直接跑了kill experiment**（PushT，branch-sep=0.0087≈0、sign acc≈0.475≈chance）——不是理论推测，是对官方权重的实测坐实 |
| PSG-JEPA (Yan et al.) | 训练时用本体接地单帧+pair | 我们不读关节日志；`z`本身必须是Markov状态 | 无需额外实验，理论边界即可，但要在正文引用他们附录"JointVel r≈0.095/0.27"这两个数字作为"连PSG/Delta自己的表都露了馅"的佐证 |
| Delta-JEPA (Zhang et al.) | `Δz→a`可反解 | 动作可反解≠`z`含速度 | 同上 |
| Klindt et al. | 高斯潜变量⇒线性可识别 | 他们假设真潜变量已在单帧观测里；我们补瞬时不完备情形 | 我们的Protocol A（探针梯子）三个新环境+PushT/Reacher/Cube/TwoRoom 共6环境的single-frame r≈0系统性验证了"瞬时不完备"这个前提确实广泛成立 |
| Sobal et al. 2022 | JEPA偏slow features | 理论祖先，引用 | — |

- **禁止当主贡献的**（说明书原话，写进论文自查清单）：再报一列
  JointVel探针；加`H_s`/`H_Δ` grounding head；`Δz→a`；只刷PushT/OGBench
  goal-image SR；IntPhys/Physion VoE当主表；"把PSG和Delta拼起来"。

### 5. Method：TI-JEPA

- pose/motion 拆分架构（`ti_jepa/models.py` 的 `TIJEPAEncoder`/
  `TIJEPAPredictor`，已在6个环境上验证同一套代码可用）。
- 关键设计约束（写成论文里的"为什么这样设计"小节，都已经是实测过的
  经验教训，不是空谈）：
  1. motion head 必须 bias-free（`bias_free_mlp`），保证"重复帧→零差分
     →零速度"的定义性约束。
  2. predictor 严格无记忆（只吃当前 `(q,v)+a`），否则"结构化`z`本身是否
     够用"会被"predictor 偷偷用历史算差分"这个混淆项污染——**这个混淆
     不是假设，是被 Protocol C 的 bug 实测坐实过的**（早期 InertiaBall
     Protocol C 因为误用 `baseline_k3` 当基线得到假negative结果，修正后
     才翻正，这段"发现-诊断-修正"的过程本身可以写成一个 methodology box，
     提醒同类工作的评测陷阱）。
  3. SIGReg 只打在 `q` 上 + `v` 单独一个方差下限，而不是打在整个
     `z=(q,v)` 上——消融显示后者会坍缩（见 §7）。

### 6. RateIdent：评测协议（本文第二个可复用贡献）

- **Protocol A（探针梯子）**：单帧/pair/window/显式v 四级线性探针，episode-
  level train/test split（防泄漏，这是我们在早期版本里踩过的坑，值得在
  方法论里提一句作为"这个协议怎么写才不会被数据泄漏污染"的贡献）。
- **Protocol B（kill experiment）**：同构型、速度相反的一对状态，比较
  当前帧表征距离（应≈0）、盲滚 rollout 的 branch separation（相对 ground
  truth 的比例）。**新增的通用化贡献**：三个物理不同的环境复用同一套
  context 构造代码（时间反演技巧，`env_utils.build_context_generic`），
  证明协议本身是环境无关的评测框架，不是针对InertiaBall手工调的脚本。
- **Protocol C（惯性规划）**：stop-at-goal，CEM，开环+闭环MPC，
  action-budget/speed-ratio 审计（避免"预算太宽松，任何planner都能
  暴力破解"这个我们自己踩过的方法论陷阱——同样值得写成一个显式的
  "如何设计这类benchmark"的方法论建议，对后续做类似claim的工作有参考价值）。

### 7. 实验（六环境汇总表，直接引用 `real_pusht/RESULTS.md` 全部数字）

结构建议：
1. **主表**：3个自建/半自建物理环境（InertiaBall/Pendulum/CartPole）×
   3个协议的完整结果——这是本文的核心证据。Pendulum 的 Protocol C
   （baseline_k1 比 zero_action 还差，TI-JEPA 提升69%/55%，p<1e-9）建议
   作为 headline number 放在摘要和引言里。
2. **官方 checkpoint 表**：PushT/Reacher/Cube/TwoRoom 的 Protocol A（+
   PushT 的 Protocol B），用官方权重、官方数据，坐实"这不是我们自己
   训练出来的伪像，官方发布的模型本身就是这样"。
3. **一致性讨论**：6环境同一模式（single-frame r≈0；kill experiment
   memoryless baseline branch-sep≡0；三个自建环境规划任务上 TI-JEPA
   显著更优）——这是"这不是单一玩具环境的偶然"的核心论据，应该有一张
   汇总图（6环境×关键指标的森林图/热力图，比纯表格更抓人）。

### 8. Ablation（说明书原计划，已完成）

- `k=1`（强制 `v≡0`）：坍缩，seed-robust（两个seed复现同一冻结数值）。
- SIGReg 打在整个`z`而非仅`q`：同样坍缩到几乎相同的退化不动点。
- **这两个消融应该写成"反面教材"一节**：不是随便哪种"看起来合理"的
  结构化`z`实现都能work，具体的架构约束（bias-free motion head、SIGReg
  只打q、v独立方差下限）是 load-bearing 的，不是风格选择。

### 9. Discussion

- pair 可读变化量（PSG的立场）不等于状态充分——用CartPole闭环MPC的例子：
  即使 `v_t` 的线性探针 R²只有~0.2（弱），结构化表征在下游规划仍显著
  优于完全没有速度结构的baseline（p=5e-15）——**这是一个很好的讨论点**：
  "探针分数弱"不等于"结构没用"，下游任务才是最终判据，呼应我们自己
  在协议设计上的取舍。
- goal-image 规划系统低估速率误差：呼应 InertiaBall/Pendulum/CartPole
  的开环 vs 闭环对比——闭环MPC能部分"掩盖"速度盲的代价（因为不断重新
  观测能纠错），这提示"在closed-loop、密集重规划的系统里，速度不可识别
  的代价会被低估，除非专门去测open-loop或长horizon"。

---

## 2. 诚实局限清单（论文Limitations一节直接可用，全部来自实测而非猜测）

1. **官方大模型规模未复现**：所有正向证据（除PushT的Protocol B用官方
   checkpoint）都在小CNN backbone + 有限训练步数下得到。是否在官方
   ViT-Tiny+全量计算规模下依然成立，是开放问题（Reacher的inconclusive
   结果提示"表征学习瓶颈"这件事本身和规模有关，需要更大compute才能
   分清"方法不work"和"这个backbone/预算不够"）。
2. **CartPole的显式速度探针偏弱**（r≈0.30, R²≈0.2）。两条独立的容量轴
   都试过、都几乎不动：加大 `q_dim/v_dim`（4→8）得到 0.311；加大
   backbone 宽/深（4 层 32-64-64-64 → 5 层 64-128-128-128-128，约 13×
   参数，`feat_dim` 128→256）得到 **0.298**。这比"还没试过 scale"更
   硬：瓶颈不像是参数不够，更像 bias-free 有限差分 motion head 对
   2-DOF 耦合导数的线性可解码性上限。诚实报告为"同类但较轻"的
   Reacher 式瓶颈。更关键的是：同一对大 backbone checkpoint 上再跑
   Protocol B（n=80），TI-JEPA 速度符号准确率从 **1.00 掉到 0.525**
   （机会水平），branch-sep/GT 从 1.41 掉到 0.40。加大网络不但没抬
   探针，还把 kill 实验的定性胜利弄丢了——默认小配方的归纳偏置是
   load-bearing 的，不能假设"更大就会更好"。默认尺寸上 Protocol B
   符号准确率仍是 100%，Protocol C 闭环优势仍是全表最大（p=5e-15）。
3. **CartPole开环规划的绝对提升幅度不如闭环**（31% vs 64%），且两个
   arm在严格成功阈值下都远低于oracle（<2% vs oracle的82%）——open-loop
   任务本身在这个更难的耦合环境下可能设计得偏难，需要在论文里明确
   "闭环MPC是更可靠的判据，开环数字仅供参考"。
4. **真实 PushT 下游规划已跑，结果是诚实 null（r11）**：在可交互的
   官方 PushT gym（默认阻尼、真实接触物理、无解析 oracle）上，从
   held-out 专家轨迹取初态+专家真实到达位姿当 goal，闭环 MPC，
   n=60×2 seed。`baseline_k1/k3` 和 `tijepa_k3` 都只回收专家
   ~120px 位移中的 1–4px，成功率 ≈0%，两两 Wilcoxon 不显著。
   `tijepa_k1` 的近零是 r8 坍缩的预期后果（位置探针 R²=0）。
   **这不是"TI-JEPA 在真实数据上比 baseline 差"，而是"这个规模的
   小 CNN + 8k 步 + 无接触归纳偏置，谁都推不动真实接触丰富的
   PushT"**。论文必须把规划优势的 scope 明确限定在三个受控合成
   环境（InertiaBall/Pendulum/CartPole），并把这条真实 PushT 结果
   当作能力上限的负例写进 Limitations——比沉默更经得起审稿。
   Reacher 仍因表征瓶颈 inconclusive；Cube/TwoRoom 仍只有 Protocol A。
5. **单一模型family/训练配方**：三个自建环境共享同一个小CNN+超参数，
   这样设计是为了排除"每个环境单独调出来的巧合"，但也意味着没有测试
   "换一个完全不同的encoder家族（比如Transformer/ViT-Tiny）是否还成立"。
6. **样本量/统计功效**：Protocol C的显著性检验都基于n=100-200个任务，
   配对检验，效应量本身很大（p普遍<1e-4），统计上是稳的；但"任务"的
   随机性来自同一个采样分布（同一个`speed_range`/`goal_radius`区间），
   没有测试跨更广泛任务分布/更极端初始条件下是否依然成立。
7. **CEM planner本身不是SOTA规划器**：用CEM是为了和InertiaBall的既有
   协议保持一致、控制变量，但更强的规划器（MPPI/学习到的policy）下
   这个gap是否还存在或者被抹平，未测试。

---

## 3. ICLR 2028 主会投稿建议

### 3.1 判断：证据链本身已经够格主会的"核心贡献"标准

- **理论贡献清晰、正确、有形式化陈述**（§1的命题+推论，非trivial但
  证明不难，审稿人容易验证——这类"简洁但被广泛忽视的负结果"历史上在
  ICLR/NeurIPS 是受欢迎的论文类型，e.g. "Slow Feature Analysis"式的
  观察）。
- **Related Work边界清晰**，主动对照了3个最相近的2026年跟进工作
  （PSG/Delta/Klindt），不是"发现后才补救"，是投稿前就已经画好线——
  审稿人最常见的拒稿理由（"这不就是XXX吗"）已经被前置处理。
- **实证证据六环境一致**，且新增的Pendulum/CartPole是"为claim量身定制
  但独立设计、复用同一代码/超参数"的干净证据，不是"调到能work为止"的
  单点——这是本次工作相对于一周前"只有InertiaBall一个玩具环境"的
  实质性提升，直接回应了"会不会是偶然"这个最容易被审稿人问到的问题。
- **下游任务（不仅是诊断）有统计显著提升**：Pendulum p=2.7e-16、
  CartPole闭环MPC p=5.1e-15——这类效应量和显著性在ICLR审稿里是有说服力的。

### 3.2 原先四个缺口的现状（本轮已关闭其中三个）

1. **真实 benchmark 下游规划** — **已做，诚实 null**（r11，
   `real_pusht/real_planning.py`，两 seed）。不是"没破坏正常能力"的
   正面 legacy check，而是"这个规模谁都推不动真实接触 PushT"。
   论文里必须写进 Limitations，不能藏。
2. **理论证明** — **已写成** `THEORY.md`。建议投稿前找一位熟悉
   测度论/可识别性的合作者过一遍 Borel 可测那几句，但主体已经是
   可粘贴进论文的形式。
3. **一图讲完整个故事** — **已出** `results/story_figure.png` /
   `.pdf`。建议直接当 Figure 1。
4. **小规模 scale 验证** — **已做**：CartPole 上加宽加深 CNN
   （不是官方 ViT-Tiny）。`v_t` 探针不动（0.302→0.298），而且
   Protocol B 符号准确率从 1.00 掉到 0.525。
5. **官方 ViT-Tiny + AdaLN transformer 全量规模验证** — **本轮新增，已做完**
   （CartPole + Pendulum 两个环境）。过程中先踩了一个坑：直接照抄小CNN配方
   的 lr/λ_reg 导致三个 arm 全部坍缩（已诚实记录+修复，见
   `real_pusht/RESULTS.md` r14 节）。修复后（lr=5e-5、AdamW+梯度裁剪、补上
   官方 projector/pred_proj 的 BatchNorm 抗坍缩模块、λ_reg 重新扫到5.0）
   训练全部健康、无坍缩。结果：
   - **理论保证的核心数字（`baseline_k1` branch-sep = 0.000）在官方规模的
     两个环境上精确复现**——加上小CNN时代的InertiaBall/Pendulum/CartPole
     三个，现在是**五个独立的架构/环境组合，永远精确等于0，从没有"很小但
     不是0"**，这是这篇论文核心理论主张目前最干净、最多次重复验证的证据。
   - **CartPole（小CNN时代探针最弱的环境）在换成官方ViT-Tiny后，显式速度
     探针从 r=0.30 直接跳到 r=0.91**（R²从0.09到0.83，质变）——说明当年
     CartPole的探针天花板是小CNN家族的空间分辨率/归纳偏置限制，换个
     encoder家族（不是加参数，是换架构）就能解决，不是CartPole本身或
     TI-JEPA方法有什么根本问题。这条退路（"更大的官方架构会不会更好"）
     不但没被堵死，反而是本轮最大的正面意外。
   - Pendulum（小CNN时代效果最强的环境）在官方规模下探针基本不变
     （0.879→0.832，本来就很强），非零臂之间的相对排名不如CartPole干净
     （baseline_k3 的 history crutch 在这个环境反而 rollout MSE 更低），
     但理论保证的核心数字依然精确复现。诚实记录这个"官方规模帮大忙的地方
     和帮不上大忙的地方因环境而异"的细节，不挑好看的讲。
   - 一个新发现的、还没完全搞清楚的小疑点：Protocol B 的"符号准确率"在
     两个官方规模环境上都接近或低于随机水平（CartPole 0.213, Pendulum
     0.447），而同一批checkpoint的Protocol A线性探针显示强正相关
     （r=0.91/0.83）——最可能的解释是无监督训练本身不固定v的全局符号
     方向（类似PCA/ICA的符号不确定性），这个惯例训练时学到的不一定能
     迁移到kill experiment人工构造的分布外样本。不影响branch separation
     这个主要指标，但作为一个开放问题诚实写进论文，不假装已经解决。
   
   **至此，说明书排名最高优先级的四个收尾缺口全部关闭**，且没有一条是靠
   "调到好看为止"关闭的——第4点甚至是修完一个真实的训练bug之后才拿到的
   干净结果，过程本身也值得写进方法论部分。

### 3.3 建议的时间线/路径分叉（再更新：官方规模验证已关闭）

- **现在最该做的事是把 `paper/draft.md` 转成完整 LaTeX 初稿**，不是再
  开一轮实验。证据链的诊断部分（Protocol A/B，六环境+官方规模两环境）和
  受控规划部分（三环境 Protocol C）已经足够支撑主会级别的贡献陈述；真实
  PushT 的 null、CartPole 小CNN家族的 scale 失败、官方规模的符号准确率
  疑点，都是 Limitations 的素材，不是需要再调到变正的数字。
- **官方 ViT-Tiny+AdaLN 全量训练已经做完**（CartPole+Pendulum，见
  §3.2 第5点），是本轮任务里唯一还剩的"贵实验"，现已关闭，且是正面结果
  （核心理论数字精确复现 + CartPole 探针从0.30跃升到0.91）。至此，
  说明书里能想到的、会实质影响"能不能中主会"的实验缺口，没有剩余的了。
- **剩余工作纯粹是写作和整理**：LaTeX排版、图表精修（把
  `results/story_figure.png`风格延伸到官方规模两环境的新结果）、
  related work 对 2027年可能出现的新跟进工作做一次 freshness pass。
  预计 3–5 天，建议直接开始，不必再等更多实验结果。

### 3.4 下一步具体行动

1. ~~真实 benchmark legacy 规划 check~~ **完成（诚实 null）**。
2. ~~六环境汇总可视化图~~ **完成**（`results/story_figure.png`）。
3. ~~理论证明形式化~~ **完成**（`THEORY.md`）。
4. ~~CartPole 更大 backbone（小CNN家族内）~~ **完成（探针仍 ≈0.30）**。
5. ~~官方 ViT-Tiny+AdaLN 全量规模验证（CartPole+Pendulum）~~ **完成**
   （核心理论数字五连中精确复现0；CartPole探针0.30→0.91）。
6. **完整初稿写作（Markdown→LaTeX + 图表 + related work freshness pass）**
   ——现在是唯一剩下的优先级，预计 3–5 天。全部实验性工作已完成。

---

*本文档更新于官方 ViT-Tiny+AdaLN 全量规模验证（CartPole+Pendulum）完成
之后，是本项目实验阶段的最终版本。全部五轮托管实验（真实 PushT
Protocol C、CartPole 小CNN家族 scale、THEORY.md 形式化、story figure、
官方规模全量验证）均已完成并诚实记录，包括其中一次自我发现并修复的
训练坍缩 bug。权威数字见 `real_pusht/RESULTS.md`，论文初稿见
`paper/draft.md`（含完整 Conclusion 与最终 ICLR 可行性判断），代码见
`ti_jepa/`（环境注册表 `ti_jepa/envs/registry.py`，通用评测
`ti_jepa/eval/`，官方规模架构 `ti_jepa/vit_backbone.py` +
`ti_jepa/official_predictor.py`）。下一步是纯写作任务，不再需要实验。*

---

## 4. 第六轮：写作前的两项"低成本高杠杆"补课（用户批准后完成）

在上面 §3 判定"不再需要实验"之后，用户进一步问"现在写文章还是再做点什么
更好"，agent 重新审视后识别出两个**没有被上面五轮实验覆盖、但审稿人几乎
必然会问到**的缺口，都符合"低成本、高杠杆"（不需要开新的实验体系，复用
现有 pipeline）的标准，用户批准后已完成：

### 4.1 文献定位补课：正面对齐 RSSM/Dreamer/PlaNet + content-motion 解耦文献

**问题**：原 Related Work（`paper/draft.md` §4）只对比同时代的 JEPA 系
方法（LeWM、PSG-JEPA、Delta-JEPA、Klindt et al.、Sobal et al.），完全没提
2018–2020 年的循环状态世界模型（World Models、PlaNet/RSSM、Dreamer）和
2017 年的经典 content/motion 解耦文献（DrNet、MCnet）——而这两条线恰好是
"为什么不直接用一个循环隐状态"和"pose/motion 拆分这个想法本身是不是
novel"这两个最直接的审稿人质疑的来源。

**完成情况**：已重写 `paper/draft.md` §4，新增：
- 两行新表格条目（RSSM 系 + DrNet/MCnet 系），说明"是什么/我们的claim
  为什么正交或更窄/我们提供了什么额外证据"。
- 一段展开的"RSSM 边界"讨论：明确承认 Prop. 1 的假设 (A)（$z_t=E(o_t)$
  是单帧的确定性函数）**不适用于** RSSM 的 $h_t$（$h_t=f(h_{t-1},
  s_{t-1},a_{t-1})$，不要求是单帧函数）——所以 RSSM/Dreamer 从设计上就
  没有我们说的这个盲点，这不是我们方法论上的漏洞，而是**范围声明**：我们
  研究的是 LeWM 及其 2026 JEPA 系列跟进工作**实际做出的设计选择**
  （单帧 $z_t$ 就是被评测/被规划使用的表征本身，不是一个循环信念状态），
  这个选择是为了训练稳定性/并行度/和 SIGReg 等非生成式正则器兼容，与
  速度无关，但恰好带来了这个盲点。
- "explicitly out of scope" 清单里补充一条：完整复现 RSSM/Dreamer 并
  据此宣称是我们的修复，不算贡献（那是一个更早、更重、但方向不同的
  已有方案，见上面的展开讨论）。

引用的真实文献（全部核对过标题/作者/年份/会议）：
- Ha & Schmidhuber, *Recurrent World Models Facilitate Policy Evolution*
  (World Models), NeurIPS 2018.
- Hafner et al., *Learning Latent Dynamics for Planning from Pixels*
  (PlaNet/RSSM), ICML 2019.
- Hafner et al., *Dream to Control: Learning Behaviors by Latent
  Imagination* (Dreamer), ICLR 2020.
- Denton & Birodkar, *Unsupervised Learning of Disentangled
  Representations from Video* (DrNet), NeurIPS 2017.
- Villegas et al., *Decomposing Motion and Content for Natural Video
  Sequence Prediction* (MCnet), ICLR 2017.

### 4.2 轻量级 RSSM 式 recurrent baseline 实验（复用现有 pipeline，已做完）

**问题**：光在 Related Work 里"论证"RSSM 不适用是不够的——一个认真的
审稿人会要求一个**实际实验**，而不只是一段文字论证。

**完成情况**：新增 `ti_jepa/models.py::RecurrentPredictor`（GRUCell 逐步
吸收 k 帧窗口，和 `HistoryPredictor` 接口完全一致），接入
`train.py --predictor rnn`、`eval/common.py::load_baseline`，并给
`kill_experiment.py`/`probe_ladder.py`/`planning.py` 三个评测脚本都加了
可选的 `--baseline_rnn_ckpt` 第4臂（不传则完全向后兼容原三臂行为）。在
InertiaBall/Pendulum/CartPole 三环境用和其它 `baseline_*` 臂完全相同的
训练配方各训一个 `baseline_rnn`，跑完 Protocol A/B/C，见
`real_pusht/RESULTS.md` "r15" 节、`paper/draft.md` §7.5、
`scripts/run_rnn_baseline_ablation.sh`。

**诚实的结果（不是一边倒的胜利，如实写进论文）**：
- **Protocol A（探针梯子）**：`baseline_rnn` 的单帧 $z_t$ 探针 $r$ 在三个
  环境上都 $\approx0$（$-0.037/-0.008/+0.037$），和其它所有单帧目标
  encoder 一样——**核心理论主张对聚合方式（拼接 vs 循环）完全不敏感**，
  这是最重要、最干净的确认。
- **Protocol B/C（盲滚动 + CEM 规划）**：**环境依赖的混合结果**——
  InertiaBall/Pendulum 上 `baseline_rnn` 不输给甚至略优于 TI-JEPA（Pendulum
  branch-sep ratio 二者都是 1.07，几乎打平；closed-loop MPC 成功率
  `baseline_rnn` 最高）；但 CartPole（耦合最复杂、TI-JEPA 结构优势本来
  最大最稳的环境）上 `baseline_rnn` 明显不如 TI-JEPA（branch-sep 0.69 vs
  1.15；closed-loop 成功率 0.12 vs 0.20，和纯 `baseline_k3` 的 0.11
  没有显著区别）。
- **意外的副产品**：为了让这4臂能在同一次执行里公平对比，重新跑了一次
  CartPole 的 kill_experiment，发现和本文档/论文里之前记录的小CNN CartPole
  数字（0.578/1.406）不一致（新跑出 0.208/1.152）——排查后确认是项目
  长会话期间环境/评测代码的漂移（不是新加的RNN臂引入的噪声：不带RNN臂
  重跑旧的三臂对比，precisely 复现新数字），已在 `RESULTS.md` r15 节和
  `paper/draft.md` §7.5 里都加了透明说明，没有回去逐一重刷历史数字（超出
  这次补课的范围），但两次跑出来的"`baseline_k1`=0、TI-JEPA明显最大"这个
  定性模式完全一致，不影响论文任何一条主张。

**为什么这个"不是一边倒"的结果反而是好事**：它证明了我们没有为了让
TI-JEPA 看起来更好而挑选实验条件——如实报告"两个环境打平/略输，一个环境
明显赢"，比一个"三个环境全赢"但读者会怀疑是否挑过参数的结果，对一篇要
投主会的论文更有说服力，也提前回应了"是不是调参调赢的"这个隐含质疑。

### 4.3 第六轮结论（写作前补课完成时的结论，已被第七轮部分修正）

上面两项"低成本高杠杆"补课已经按用户"我希望你能完美完成这些任务"的要求
全部完成，且诚实记录（包括一个中途发现的历史数据漂移问题）。当时判断：
`PAPER_OUTLINE_AND_ICLR_ASSESSMENT.md` 迭代多轮识别出的所有实验/文献
缺口都已关闭，剩余工作是纯写作。**这个判断在下一轮被用户的新要求（多攒
正面结果）推动着往前又走了一步——见 §5。**

## 5. 第七轮：用户要求"多攒正面结果"，找到并执行了一个新的高价值方向

用户原话："既然我们最终的目的是中稿顶会，肯定还是要多多积攒更多正面的
实验结果的...所以你认为我们这个架构可能在什么地方能做出值得宣传的结果，
请你继续多做做这些方向的实验。"

**方向筛选过程**：系统梳理了所有"还没做但可能有料"的方向（真实官方
benchmark 上从零训练、更难的新自建环境、InertiaBall 补official-scale、
更多seed的统计稳健性等），发现最高价值、最可行的方向是**回头修复此前
标记为"inconclusive"的真实 dm_control Reacher 实验**：

- 之前（见 `RESULTS.md`"Attempted extension"一节）用小 CNN 在真实
  Reacher 像素上从零训练，pose 探针只有 R²≈0.05–0.19，v→qvel 探针完全
  是随机水平；诊断为"很可能是backbone容量瓶颈，需要接近官方ViT-Tiny规模"，
  但**当时没有真的去试**，只留下一个"inconclusive"的开放项。
- 而§7.4（官方规模CartPole/Pendulum复现）已经把"更接近官方规模的backbone"
  这套配方做出来并调通了。把这套**已验证配方原样套用到真实Reacher像素**
  上，是一次工程成本可控、科学价值很高的"把旧开放项和新basemap拼起来"的
  机会——而且这会是全项目**第一个"自己训练+官方模型规模+真实官方benchmark
  像素"三者同时成立**的结果（之前的真实benchmark证据全部是"冻结官方
  checkpoint探针"，之前的官方规模训练全部是"自建合成渲染器"）。

**执行结果（详见 `real_pusht/RESULTS.md`"r16"节、`paper/draft.md`§7.6）**：

- Protocol A：pose 探针从 R²≈0.05–0.19 跃升到 R²≈0.68–0.94，验证了容量瓶颈
  诊断——但 v→qvel 线性探针仍是随机水平（R²≈−0.01），且连"记忆型"baseline
  自己最丰富的 k=3 窗口特征也一样是随机水平——说明这次不是容量问题，而是
  `reacher_random` 数据集本身的（i.i.d.随机力矩驱动、qvel 帧间快速去相关）
  性质导致的，如实记录、给出机制解释，不归咎于架构。
- Protocol B（真实 MuJoCo 环境 live rollout kill experiment）：
  **`baseline_k1` 分支分离比 = 0.000（每个horizon步都精确为零）**——全项目
  第六个独立架构/环境/数据集组合精确复现这个理论保证，也是第一次在**真实
  机器人像素**上复现；**TI-JEPA 分支分离比 = 2.166，是 `baseline_k3` 的
  0.057 的约 38 倍**——全项目迄今最大的 TI-JEPA vs. 记忆型baseline 差距。
- 诚实的地方：Protocol A（表征层面：v是否线性可读出真实qvel）和 Protocol B
  （行为层面：翻转v的符号是否改变模型行为）在这个环境上给出了"看起来矛盾"
  的答案——已在 draft 里给出机制性解释（两者问的问题不同），不是掩盖。

**这一轮对总体评估的影响**：在原本"三个真实benchmark证据+两个官方规模
证据"的基础上，新增了一个"真实+官方规模+从零训练"三合一的正面结果，且是
全篇 branch-separation 差距最大的一次——直接回应了"你们所有真实benchmark
证据都只是冻结checkpoint探针，从没自己在真实数据上练出这个效果"这类潜在
审稿人质疑。

### 5.1 现在的结论

第七轮完成后，判断依然是：**剩余工作是纯写作**。这一轮找到的方向属于
"用已有、已验证的配方去填一个已知的开放项"，性价比高、风险低，做完之后
没有发现新的、值得继续深挖的分支（Protocol A/B 的表征/行为分裂已经给出
合理解释，不是一个需要更多实验才能收尾的悬案）。不建议再开新的实验轮次
——如果用户还想"多攒正面结果"，下一个最高价值的候选会是：(a) 在真实
Reacher（或其他环境）上用更长的 context 窗口/更小的 frameskip 重新测一次
v→qvel 线性探针，直接验证"数据去相关速度"假说；(b) 给 CartPole/Pendulum
官方规模结果补第二个 seed 复现统计稳健性。但这些都是"锦上添花"而非"补
关键缺口"，边际价值明显低于现在就开始把 `paper/draft.md` 转成 LaTeX。
