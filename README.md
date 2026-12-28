# 递归自我改进（RSI）学术综述与并发安全系统工程原型（2026）

> **Recursive Self-Improvement (RSI) in AI Systems: A Comprehensive Academic Survey on Core Mechanisms, Computing Infrastructure, RL Post-Training Divergence, Multi-Source Evidence Ledger, and a Concurrency-Safe GPU Traffic Scheduling Prototype**

[![Survey Version](https://img.shields.io/badge/Survey-2026%20Full%20Edition-1E2761)](#)
[![Chapters](https://img.shields.io/badge/Structure-Prelude%20Ch.0%20%2B%2010%20Chapters%20%2B%20Appendices%20A%20%26%20B-0F5B78)](survey/RSI_Academic_Survey_2026.md)
[![Figures & Tables](https://img.shields.io/badge/Visuals-9%20HD%20Figures%20%7C%2016%20Tables-137333)](#核心架构图谱一览)
[![References](https://img.shields.io/badge/References-71%20Verified%20Multi--Source-B06000)](survey/RSI_Academic_Survey_2026.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

本仓库包含一份严格遵循学术 Survey Paper 方法论编写的 **《递归自我改进（RSI）学术综述：关键技术、范式演进、异构算力系统特性与生态案例研究》**（9.4 万余字、开篇第 0 章真实生产框架解剖 + 10 大主章 + 附录 A 全景论据溯源总表 + 附录 B 十二轮研究对话与核心基础观点演进纪要 + 71 篇多源可点击文献 + 9 张 2× 高清架构图 + 16 张系统对照表），以及与综述第 4.9 节配套的 **GPU MoE + KV Cache 混合流量调度并发安全 RSI 五面架构工程脚手架原型**。

---

## 核心内容亮点

0. **开篇真实工业标本解剖（第 0 章）**：以发表于 **ACM/IEEE ISCA 2026** 的 Meta 生产级算子演化框架 **KernelEvolve**（`arXiv:2512.23236`）为开篇导览，完整拆解其四大软件子系统（图搜索状态机、Context Memory / Deep Search 双子智能体、动态提示合成与通用算子、FaaS 解耦硬件解释器）、端到端六步计算流，以及在 NVIDIA H100（Convolutional-Transformer 融合算子 `0.34243 ms → 0.14864 ms`，提速 `2.30× / 1.62×`）、Andromeda 推理（吞吐 `>+60%`）与自研芯片 MTIA（`2.94×–9.25×`）上的真实生产实证。
1. **形式化定义与五级自主性演进阶梯（第 1–2 章）**：给出五元组状态模型 `S(t) = (θ(t), H(t), M(t), V(t), U(t))`，严格区分有界自精炼、自演化、最小 RSI 与真正元改进（Meta-RSI），系统梳理参数层零数据自博弈 RLVR、Harness 自指重写、AI-for-AI 架构发现、五层验证信号强度及 Agent-环境协同演化。
2. **RSI vs. 传统 AI Agent & 传统 RL 后训练双轴深层辨析（第 3 章、第 5 章）**：
   - 剖析 RSI 与传统 AI Agent / Coding Agent 的七维本质代差；
   - **独立第 5 章** 聚焦“RSI 与传统强化学习后训练（RLHF / 离线静态 RLVR）在 Rollout–Reward–Update 流水线高度相似表象下的六大范式跃迁与四大一级系统瓶颈放大”。
3. **计算机体系结构与第一性原理定量推导（第 4 章，含 4.1–4.10 节）**：
   - 对比 Coding Agent、传统大模型训练/推理与 RSI 三代计算范式，系统梳理 2024–2026 年六大顶会计算系统前沿研究方向；
   - 补足 **18×–36× Scale-Up/Scale-Out 带宽剪刀差、MoE 跨池权重同步耗时下界与静态 NCCL 容错失效** 的定量推演，交叉引用 NVIDIA Vera Rubin / GB200 NVL72、华为 CloudMatrix 384 / Atlas 950 SuperPoD、SemiAnalysis、Epoch AI、SGLang GitHub #33522 与 NVIDIA Dynamo 线上 Known Issues；
   - 以 **ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统**（第 4.8 节）和 **GPU MoE + KV Cache 混合流量调度（Hermes 交互式 Agent vs. RSI 改造）**（第 4.9 节）做端到端生产级解剖，并在第 4.10 节直面“RSI 是软件架构框架化创新还是范式跃迁”的三重分水岭思辨。
4. **ShinkaEvolve（ICLR 2026）深度解剖与行业头部 RSI 架构全景解读（独立第 6 章）**：
   - 深度拆解 Sakana AI 开源框架 **ShinkaEvolve**（`arXiv:2509.19349`）的四大高样本效率机制（探索-利用自适应父代采样、代码 Embedding + LLM 新颖性拒绝采样、Bandit LLM 集成路由、三层在线 Meta-Scratchpad）及其在 MoE 负载均衡损失（30 代超越 DeepSeek Global LBL、泛化至 5× 模型）、Circle Packing（150 样本刷 SOTA）、AIME 推理脚手架与 ALE-Bench 上的实证；
   - 按“演化程序/算子发现系 × 自指元智能体系 × 参数闭环 RLVR 引擎系”三大流派横向解读 **Google DeepMind AlphaEvolve、OpenEvolve、UC Berkeley AdaEvolve & EvoX（SkyDiscover）、Meta KernelEvolve & ModelBlaster、Meta AI HyperAgents & DGM、veRL / AReaL / VenusRL / DeepSeek-V3.2** 八大头部架构（表 4B、图 8）。
5. **应用生态、六大里程碑案例与双附录体系（第 7–10 章 + 附录 A & B）**：深度解剖 AlphaEvolve、DGM、AIDE²、AZR/TT-RSI、ASI-Arch/ASI-Evolve 与 RQGM/ASGM；文末附 **附录 A（12 项核心观点—分析逻辑—71 篇多源实证论据全景溯源总表）** 与 **附录 B（十二轮研究对话脉络与核心基础观点演进纪要，表 7）**，完整沉淀全篇思考路径。

---

## 仓库目录结构

```text
rsi-survey/
├── README.md                                  # 项目总览与快速导览
├── LICENSE                                    # MIT 开源许可
├── survey/
│   ├── RSI_Academic_Survey_2026.md            # 完整精校 Markdown 学术综述（可直接在线阅读）
│   ├── 14_RSI_Academic_Survey_2026.docx       # Word 成品版（与 Google Doc 同步）
│   └── figures/                               # 全部 9 张 2× 高清 PNG 架构与范式对比图
│       ├── fig0_kernelevolve_anatomy.png
│       ├── fig1_rsi_architecture.png
│       ├── fig2_system_comparison.png
│       ├── fig3_supernode_profile.png
│       ├── fig4_paradigm_shift.png
│       ├── fig5_shinkaevolve_inference_rsi.png
│       ├── fig6_hermes_vs_rsi_moe_kv.png
│       ├── fig7_rl_posttrain_vs_rsi.png
│       └── fig8_flagship_rsi_architectures.png
├── scripts/
│   ├── figures/                               # 全部 9 张图表的 Playwright 可复现渲染源码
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

- **图 0**：[开篇实战解剖：Meta KernelEvolve（ISCA 2026）软件架构、六步计算流与 H100/MTIA 真实算子加速](survey/figures/fig0_kernelevolve_anatomy.png)
- **图 1**：[RSI 双层嵌套闭环机制、验证信号强度层级与五级自主性演进图谱](survey/figures/fig1_rsi_architecture.png)
- **图 2**：[Coding Agent（推理解耦+轻量沙箱型）vs. RSI（四池异构闭环+超节点强耦合型）架构对比](survey/figures/fig2_system_comparison.png)
- **图 3**：[Coding Agent 与 RSI 六维系统压力画像及 2025–2026 主流超节点架构能力映射](survey/figures/fig3_supernode_profile.png)
- **图 4**：[传统大模型训练、推理到 RSI 闭环演化的三代范式跃迁与六大计算系统研究版图](survey/figures/fig4_paradigm_shift.png)
- **图 5**：[ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统的全栈架构、三级漏斗与四层存储栈](survey/figures/fig5_shinkaevolve_inference_rsi.png)
- **图 6**：[GPU MoE + KV Cache 混合流量调度系统：Hermes 交互式 Agent vs. 红蓝对抗 RSI 改造架构](survey/figures/fig6_hermes_vs_rsi_moe_kv.png)
- **图 7**：[传统强化学习后训练（RLHF / 静态 RLVR）vs. 递归自我改进（RSI）范式与系统压力代差](survey/figures/fig7_rl_posttrain_vs_rsi.png)
- **图 8**：[ShinkaEvolve（ICLR 2026）深度架构解剖与 2025–2026 行业三大流派头部 RSI 架构全景图谱](survey/figures/fig8_flagship_rsi_architectures.png)

![图 8：ShinkaEvolve（ICLR 2026）深度架构解剖与 2025–2026 行业三大流派头部 RSI 架构全景图谱](survey/figures/fig8_flagship_rsi_architectures.png)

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

## 重新渲染高清图表（可选）

如需修改并重新生成 `survey/figures/` 中的 9 张高清配图（需 Python + Playwright + Chromium + Noto Sans CJK 字体）：

```bash
python3 scripts/figures/render_fig0.py
python3 scripts/figures/render_figures.py
python3 scripts/figures/render_fig4.py
python3 scripts/figures/render_fig5.py
python3 scripts/figures/render_fig6.py
python3 scripts/figures/render_fig7.py
python3 scripts/figures/render_fig8.py
```

---

## 引用方式（BibTeX）

```bibtex
@techreport{rsi_academic_survey_2026,
  title   = {Recursive Self-Improvement (RSI) in AI Systems: A Comprehensive Academic Survey on Core Mechanisms, Computing Infrastructure, RL Post-Training Divergence, and Multi-Source Evidence},
  author  = {backyes},
  year    = {2026},
  month   = {December},
  url     = {https://github.com/backyes/rsi-survey}
}
```
