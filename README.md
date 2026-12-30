# 递归自我改进（RSI）学术综述与并发安全系统工程原型（2026）

> **Recursive Self-Improvement (RSI) in AI Systems: A Comprehensive Academic Survey on Core Mechanisms, Computing Infrastructure, Model-Centric RSI–Post-Training Convergence, Multi-Source Evidence Ledger, Open-Source Kernel Agent Anatomy, and a Concurrency-Safe GPU Traffic Scheduling Prototype**

[![Survey Version](https://img.shields.io/badge/Survey-2026%20Full%20Edition-1E2761)](#)
[![Chapters](https://img.shields.io/badge/Structure-Prelude%20Ch.0%20%2B%2014%20Chapters%20%2B%20Appendices%20A%20%26%20B-0F5B78)](survey/RSI_Academic_Survey_2026.md)
[![Figures & Tables](https://img.shields.io/badge/Visuals-23%20HD%20Figures%20(14%20Synthesis%20%2B%209%20arXiv%20Originals)%20%7C%2025%20Tables-137333)](#核心架构图谱一览)
[![References](https://img.shields.io/badge/References-142%20Verified%20Multi--Source-B06000)](survey/RSI_Academic_Survey_2026.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

本仓库包含一份严格遵循学术 Survey Paper 方法论编写的 **《递归自我改进（RSI）学术综述：关键技术、范式演进、异构算力系统特性与生态案例研究》**（21.6 万字符、开篇第 0 章问题驱动真实生产框架剖析 + 14 大主章 + 附录 A 16 项核心论断全景溯源总表 + 附录 B 22 轮研究对话与核心基础观点演进纪要 + **142 篇多源可点击一手文献（142/142 全正文独立精准引用闭环）** + **23 张高清图（14 张综合体系结构图 + 9 张从 arXiv LaTeX 源码无损提取并逐图复核的论文原始架构图）** + 25 张系统对照表），以及与综述第 4.9 节配套的 **GPU MoE + KV Cache 混合流量调度并发安全 RSI 五面架构工程脚手架原型**、第 4.11 节 **面向分布式通信库优化的 CommEvolve 架构扩展设计** 与 **25 页深水区演示文稿**。

---

## 核心内容亮点

0. **开篇问题驱动工业标本剖析（第 0 章，表 0A–0B）**：直读发表于 **ACM/IEEE ISCA 2026** 的 Meta 生产级算子演化框架 **KernelEvolve**（`arXiv:2512.23236`）原文，嵌入作者原始架构图（原图 0-A），围绕“三维维度灾难与 10–20 ms CPU 分离部署阻塞”还原作者**为何选择两阶段图/树搜索与单一通用算子（否决 One-Shot / 线性迭代 / 纯 RL 与传统多算子静态模板）**的四大架构权衡（表 0A），沉淀反作弊红线、Triton MPP 低侵入剖析、MTIA C++ 热回放、跨五硬件边际分化与 OOD `0.49×–0.63×` 退化等五大一线工程教训，并系统剖析作者坦承的六大不足及向整图级 `ModelBlaster` 演进路线。
1. **形式化定义与五级自主性演进阶梯（第 1–2 章）**：给出五元组状态模型 `S(t) = (θ(t), H(t), M(t), V(t), U(t))`，严格区分有界自精炼、自演化、最小 RSI 与真正元改进（Meta-RSI），系统梳理参数层零数据自博弈 RLVR、Harness 自指重写、AI-for-AI 架构发现、五层验证信号强度及 Agent-环境协同演化。
2. **三维本质辨析：RSI vs. 传统 Agent × 传统 RL 后训练 × 模型参数视角融合演进（第 3 章、第 5 章、新增独立第 6 章）**：
   - 剖析 RSI 与传统 AI Agent / Coding Agent 的七维本质代差（第 3 章 & 第 4.10 节）；
   - **第 5 章（系统流水线视角）** 聚焦“RSI 与传统 RLHF / 静态 RLVR 在 Rollout–Reward–Update 骨架高度相似表象下的六大范式跃迁与四大一级系统瓶颈放大”（表 4A、图 7）；
   - **新增独立第 6 章（模型参数视角 · 图 13、表 4B–4C、文献 `[127]–[142]`）**：直击“站在模型参数 θ 视角，参数更新型 RSI 与强化后训练微调是否并无本质区别”之核心追问——先正面承认单步梯度算子微观同构，随即依托 16 篇 2025–2026 前沿研究论证**信息论锐化上限**（Yue et al. NeurIPS'25 Oral `[127]` `pass@k` 反超）、**脚手架-权重耦合适配与模仿倒退悖论**（Harness Ceiling `[142]` 失败谱 F2/F3 vs. F4 及写看铁律；Yu et al. `[139]` 离线模仿强专家竟暴跌 `-4~-30` 分）、**内生非平稳自博弈课程**（R-Zero `[129]`、Meta SPICE `[130]`）、**测试时持续自改与漂移红线**（TTT-Discover `[132]`、MIT SDFT `[133]` vs. Denser ≠ Better `[135]`）以及**二阶自指与策略锁死**（MIT SEAL `[128]`、Google Nested Learning `[131]`、AI Post-Training AI `[137]` 1,338 轨迹实证仅 `2.1%` 策略切换）五大分水岭，并全景梳理正在合流的四大双速融合路线（SIA `[134]`、Co-Harness `[136]`、Stanford WHALE `[138]`、Harness-Zero `[140]` 卸甲反超且省 `27%–86%` Token、COEVO `[141]`）。
3. **计算机体系结构、第一性原理推导与 CommEvolve 通信库扩展设计（第 4 章，含 4.1–4.11 节）**：
   - 对比 Coding Agent、传统大模型训练/推理与 RSI 三代计算范式，系统梳理 2024–2026 年六大顶会计算系统前沿研究方向；
   - 补足 **18×–36× Scale-Up/Scale-Out 带宽剪刀差、MoE 跨池权重同步耗时下界与静态 NCCL 容错失效** 的定量推演，交叉引用 NVIDIA Vera Rubin / GB200 NVL72、华为 CloudMatrix 384 / Atlas 950 SuperPoD、SemiAnalysis、Epoch AI、SGLang GitHub #33522 与 NVIDIA Dynamo 线上 Known Issues；
   - 以 **ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统**（第 4.8 节）和 **GPU MoE + KV Cache 混合流量调度（Hermes 交互式 Agent vs. RSI 改造）**（第 4.9 节）做端到端生产级解剖，第 4.10 节直面“软件架构框架化创新 vs. 范式跃迁”的三重分水岭思辨；
   - **第 4.11 节（`CommEvolve`，图 11、表 3H–3I、文献 `[113]–[122]`）**：基于 Meta KernelEvolve 架构系统推演面向分布式集合通信库（NCCL / NCCLX / MSCCL++ / UCCL-EP / HCCL）的 AI 分析与演化系统，剖析单卡到多机状态机的**六大架构断层**（表 3H），并给出**加速单元驾驭、链接与 QP 数量、报文聚合粒度、通信算法融合、流量拓扑路由**五大维度的全栈设计（表 3I）。
4. **全篇 8 篇核心 RSI 论文“架构权衡 × 失败教训 × 坦承局限”一手深剖（第 7 章 & 第 12 章）**：
   - 逐篇精读 8 篇 arXiv 原文消融与附录并保留全部 **8 张官方原始架构图（原图 7-A 至 7-F、原图 12-A 至 12-B）**，彻底去教科书化——揭示 `ShinkaEvolve`、`AlphaEvolve`、`AdaEvolve`、`EvoX`、`HyperAgents`、`AReaL`、`DGM` 与 `AZR` 的真实架构权衡、翻车实录与坦承局限，并按三大流派横向横评八大头部架构（表 4D、图 8）。
5. **头部科技巨头 RSI 工业实践与战略路线专章（独立第 8 章，图 9、表 4E）**：
   - 综合 IPO S-1 招股书、季度财报电话会、X/Twitter 高管发言、METR 审计报告、AWS re:Invent / Microsoft Build & Ignite 2026 与一手论文，深度解剖 **OpenAI**（Codex 16× 科研决策与 51% 察觉率审计盲区）、**Anthropic**（S-1 >90% 代码自写、METR ~2× 加速与 60–90 天安全限速）、**Amazon AWS**（Kiro、Bedrock RFT +66%、Graviton CPU 财报铁证）与 **Microsoft**（MSRA 3,500 行开源 `Agent Lightning v1.0`、`Agent 365` 与人本超智能治理交锋）。
6. **华为昇腾开源 CANNBot-RSI 深度源码剖析专章（独立第 9 章，图 10、表 4F）**：
   - 基于 `gitcode.com/cann/cannbot-rsi` 与 CANNBot 七仓矩阵一手源码，解剖其 **三层递归演进 × 四层严格无环依赖契约**、**零 NPU 锁算子前置漏斗**（950PR/DT UB 248KB/L0C 256KB、910B 192KB/128KB，37 UTs）与 **双见证 Knowledge-RSI 闭环**（`refinery.md` 四公理，4/8→8/8 留出实测，43 UTs）。
7. **Meta PyTorch 开源 `KernelAgent` 源码深度解剖及与 `KernelEvolve` 七维本质对比（独立第 10 章，图 12、表 4G–4H、文献 `[123]–[126]`）**：
   - 全量克隆审计 `github.com/meta-pytorch/KernelAgent`（Apache-2.0、663 Stars、149 Python 文件、44,942 LOC），解构 `Fuser`（整模型动态控制流拆解 + 4 路 Early-Win 首达 KernelBench 250/250 100% 正确）、`triton_kernel_agent`（六角色确定性流水线、90-Worker 四维 Beam Search 与归一化 PTX 编译指纹硬去重）、`kernel_perf_agent`（NCU ≥95% SOL 早停 + 轻 RAG）与占全仓 44% 的 Blackwell CuTeDSL 子包 `oink`（GB300 最高 1.67× 反超 Quack），七维对照 `KernelEvolve` 并引入第三方 `KernelBrain`（`arXiv:2608.02611` `[126]`）祛魅 NCU 剖析开销短板。
8. **双生态全景、六大里程碑案例与双附录体系（第 11–14 章 + 附录 A & B）**：第 11 章融通欧美 GPU/TPU 与国产昇腾 NPU 四层生态及七大治理级基准（表 4I）；第 12 章深度解剖六大里程碑案例（含原图 12-A/12-B、表 5）；第 13–14 章构建五重演化安全刚性防线与三阶段企业落地路线；文末附 **附录 A（16 项核心观点—142 篇多源实证论据溯源总表，表 6）** 与 **附录 B（22 轮研究对话脉络与核心基础观点演进纪要，表 7）**。

---

## 仓库目录结构

```text
rsi-survey/
├── README.md                                  # 项目总览与快速导览
├── LICENSE                                    # MIT 开源许可
├── survey/
│   ├── RSI_Academic_Survey_2026.md            # 完整精校 Markdown 学术综述（21.6 万字符，可直接在线阅读）
│   ├── 14_RSI_Academic_Survey_2026.docx       # Word 成品版（原生 OOXML，含全部 23 张高清图与 142 可点击文献）
│   └── figures/                               # 23 张高清图（14 张综合图 + 9 张 arXiv 论文原图）
│       ├── fig0_kernelevolve_anatomy.png ... fig13_param_rsi_posttrain_convergence.png
│       └── originals/                         # 从 arXiv /e-print/ LaTeX 源码无损提取的 9 张论文原图
│           ├── orig_kernelevolve_arch.png     # Meta KernelEvolve (ISCA'26, arXiv:2512.23236)
│           ├── orig_shinkaevolve_arch.png     # Sakana AI ShinkaEvolve (ICLR'26, arXiv:2509.19349)
│           ├── orig_alphaevolve_arch.png      # Google DeepMind AlphaEvolve (arXiv:2506.13131)
│           ├── orig_adaevolve_arch.png        # UC Berkeley AdaEvolve (arXiv:2602.20133)
│           ├── orig_evox_arch.png             # UC Berkeley EvoX (arXiv:2602.23413)
│           ├── orig_hyperagents_arch.png      # Meta AI HyperAgents (arXiv:2603.19461)
│           ├── orig_areal_arch.png            # AReaL (NeurIPS'25, arXiv:2505.24298)
│           ├── orig_dgm_arch.png              # Sakana AI DGM (arXiv:2505.22954)
│           └── orig_azr_arch.png              # Absolute Zero Reasoner (arXiv:2505.03335)
├── slides/
│   └── 14_RSI_Academic_Survey_2026_DeepDive.pptx # 25 页完整版深水区演示文稿（含模型参数融合、KernelAgent、CommEvolve 与 9 篇原图）
├── scripts/
│   ├── figures/                               # 14 张自绘综合图的 Playwright 可复现渲染源码（含 render_fig11/12/13.py）
│   ├── extract_original_paper_figures.py      # 从 arXiv /e-print/ 无损提取 9 张论文原图的可复现脚本
│   ├── build_ppt_deck.py                      # 25 页完整版深度汇报 PPTX 可复现生成脚本（python-pptx）
│   ├── export_gdoc_json.py                    # Google Docs API JSON → GFM Markdown & 原生 OOXML DOCX 导出器
│   └── export_docx_to_md.py                   # DOCX → GitHub Flavored Markdown 导出工具
└── prototype/
    └── moe_kv_rsi_scheduler/                  # 第 4.9 节：GPU MoE+KV 并发安全 RSI 五面架构原型
        ├── README.md
        ├── specs/                             # TLA+ 无死锁规约、PTX 不变量 YAML 与帕累托 SLO 契约
        ├── kernels/                           # CUDA Persistent Kernel 骨架（EVOLVE-BLOCK + PTX 屏障）
        ├── evolve/                            # 蓝军调度变异、红军 RQGM 冲突注入器、多岛 MAP-Elites 归档
        ├── funnel/                            # 四级刚性并发验证漏斗（S0 静态门禁 -> S1 消毒门禁 -> S2/S3 遥测）
        ├── examples/run_coevolution_demo.py   # 一键端到端红蓝协同演化演示
        └── tests/test_rsi_pipeline.py         # unittest / pytest 自动化验证套件
```

---

## 核心架构图谱一览

### 一、跨框架综合体系结构与范式对比图（14 张）
- **图 0**：[开篇实战解剖：Meta KernelEvolve（ISCA 2026）软件架构、六步计算流与 H100/MTIA 真实算子加速](survey/figures/fig0_kernelevolve_anatomy.png)
- **图 1**：[RSI 双层嵌套闭环机制、验证信号强度层级与五级自主性演进图谱](survey/figures/fig1_rsi_architecture.png)
- **图 2**：[Coding Agent（推理解耦+轻量沙箱型）vs. RSI（四池异构闭环+超节点强耦合型）架构对比](survey/figures/fig2_system_comparison.png)
- **图 3**：[Coding Agent 与 RSI 六维系统压力画像及 2025–2026 主流超节点架构能力映射](survey/figures/fig3_supernode_profile.png)
- **图 4**：[传统大模型训练、推理到 RSI 闭环演化的三代范式跃迁与六大计算系统研究版图](survey/figures/fig4_paradigm_shift.png)
- **图 5**：[ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统的全栈架构、三级漏斗与四层存储栈](survey/figures/fig5_shinkaevolve_inference_rsi.png)
- **图 6**：[GPU MoE + KV Cache 混合流量调度系统：Hermes 交互式 Agent vs. 红蓝对抗 RSI 改造架构](survey/figures/fig6_hermes_vs_rsi_moe_kv.png)
- **图 11**：[从单卡单算子 KernelEvolve 演进至分布式通信库优化分析系统（CommEvolve）全栈架构](survey/figures/fig11_commevolve_architecture.png)
- **图 7**：[传统强化学习后训练（RLHF / 静态 RLVR）vs. 递归自我改进（RSI）范式与系统压力代差](survey/figures/fig7_rl_posttrain_vs_rsi.png)
- **图 13**：[模型参数视角下的等价性辨析与未来融合架构——强化后训练微调 × 参数更新型 RSI](survey/figures/fig13_param_rsi_posttrain_convergence.png)
- **图 8**：[ShinkaEvolve（ICLR 2026）深度架构解剖与 2025–2026 行业三大流派头部 RSI 架构全景图谱](survey/figures/fig8_flagship_rsi_architectures.png)
- **图 9**：[2025–2026 头部科技巨头（OpenAI、Anthropic、Amazon、Microsoft）RSI 落地实践、算力路线与治理博弈全景图谱](survey/figures/fig9_bigtech_rsi_practices.png)
- **图 10**：[华为昇腾 CANNBot-RSI 四层无环依赖软件架构、七仓生态协同版图与 Artifact/Knowledge 双核数据流全景](survey/figures/fig10_cannbot_rsi_architecture.png)
- **图 12**：[Meta PyTorch 开源 KernelAgent 源码全栈架构解构及与 Meta 内部 KernelEvolve（ISCA 2026）七维本质对照全景图](survey/figures/fig12_kernelagent_vs_kernelevolve.png)

### 二、arXiv 原文无损提取的官方核心架构原图（9 张）
- **原图 0-A**：[Meta KernelEvolve（ISCA 2026, arXiv:2512.23236, Fig. 1）](survey/figures/originals/orig_kernelevolve_arch.png)
- **原图 7-A**：[Sakana AI ShinkaEvolve（ICLR 2026, arXiv:2509.19349, Fig. 1）](survey/figures/originals/orig_shinkaevolve_arch.png)
- **原图 7-B**：[Google DeepMind AlphaEvolve（arXiv:2506.13131, Fig. 2）](survey/figures/originals/orig_alphaevolve_arch.png)
- **原图 7-C**：[UC Berkeley AdaEvolve（arXiv:2602.20133, Fig. 1）](survey/figures/originals/orig_adaevolve_arch.png)
- **原图 7-D**：[UC Berkeley EvoX（arXiv:2602.23413, Fig. 1）](survey/figures/originals/orig_evox_arch.png)
- **原图 7-E**：[Meta AI HyperAgents（arXiv:2603.19461, Fig. 1）](survey/figures/originals/orig_hyperagents_arch.png)
- **原图 7-F**：[AReaL（NeurIPS 2025, arXiv:2505.24298, Fig. 1）](survey/figures/originals/orig_areal_arch.png)
- **原图 12-A**：[Sakana AI Darwin Gödel Machine（arXiv:2505.22954, Fig. 1）](survey/figures/originals/orig_dgm_arch.png)
- **原图 12-B**：[Absolute Zero Reasoner（arXiv:2505.03335, Fig. 2）](survey/figures/originals/orig_azr_arch.png)

![图 13：模型参数视角下的等价性辨析与未来融合架构——强化后训练微调 × 参数更新型 RSI](survey/figures/fig13_param_rsi_posttrain_convergence.png)

---

## 快速上手：运行第 4.9 节 GPU MoE+KV 并发安全 RSI 原型

原型采用纯 Python 标准库实现（零强制外部依赖），支持在无 GPU 环境下通过确定性并发竞争模型运行完整闭环，并在配备 CUDA Toolkit 的机器上自动调用真实 `compute-sanitizer`：

```bash
cd prototype/moe_kv_rsi_scheduler

# 运行 15 代红蓝协同演化 + 四级并发验证漏斗演示，并导出 veRL 兼容的 RLVR 轨迹
python3 examples/run_coevolution_demo.py

# 运行完整单元测试（零依赖，兼容 unittest 与 pytest）
python3 -m unittest discover -s tests -v
```

详见 [`prototype/moe_kv_rsi_scheduler/README.md`](prototype/moe_kv_rsi_scheduler/README.md)。

---

## 重新渲染与提取高清图表（可选）

如需重新生成 14 张综合架构图（需 Python + Playwright + Chromium + Noto Sans CJK 字体）或从 arXiv `/e-print/` 重新无损提取 9 张官方论文原图（需 `pymupdf` + `Pillow`）：

```bash
# 1. 重新渲染 14 张综合体系结构图
python3 scripts/figures/render_fig0.py
python3 scripts/figures/render_figures.py
python3 scripts/figures/render_fig4.py
python3 scripts/figures/render_fig5.py
python3 scripts/figures/render_fig6.py
python3 scripts/figures/render_fig7.py
python3 scripts/figures/render_fig8.py
python3 scripts/figures/render_fig9.py
python3 scripts/figures/render_fig10.py
python3 scripts/figures/render_fig11.py
python3 scripts/figures/render_fig12.py
python3 scripts/figures/render_fig13.py

# 2. 从 arXiv LaTeX 源码无损提取 9 篇核心论文原始架构图
python3 scripts/extract_original_paper_figures.py
```

---

## 引用方式（BibTeX）

```bibtex
@techreport{rsi_academic_survey_2026,
  title   = {Recursive Self-Improvement (RSI) in AI Systems: A Comprehensive Academic Survey on Core Mechanisms, Computing Infrastructure, Model-Centric RSI-Post-Training Convergence, and Multi-Source Evidence},
  author  = {backyes},
  year    = {2026},
  month   = {December},
  url     = {https://github.com/backyes/rsi-survey}
}
```
