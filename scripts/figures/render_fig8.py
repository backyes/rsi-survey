#!/usr/bin/env python3
"""Render Figure 8: ShinkaEvolve (ICLR 2026) Architecture Deep-Dive & 2025-2026 Flagship Industry RSI Taxonomy."""

import pathlib
from playwright.sync_api import sync_playwright

SURVEY_DIR = pathlib.Path(__file__).resolve().parents[2] / "survey"
FIG_DIR = SURVEY_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
OUT_PNG = FIG_DIR / "fig8_flagship_rsi_architectures.png"

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1400px;
    background: #FFFFFF;
    font-family: "Noto Sans CJK SC", "Noto Sans SC", "DejaVu Sans", sans-serif;
    color: #1F2937;
    padding: 24px 32px 20px 32px;
  }
  .header { margin-bottom: 13px; }
  .title { font-size: 20.5px; font-weight: 700; color: #1E2761; letter-spacing: 0.2px; }
  .subtitle { font-size: 12.2px; color: #5F6368; margin-top: 3px; }

  .top-box {
    background: #EFF6FF;
    border: 1.5px solid #1E40AF;
    border-radius: 10px;
    padding: 12px 15px;
    margin-bottom: 13px;
  }
  .sec-head {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 9px;
  }
  .sec-title { font-size: 13.8px; font-weight: 700; color: #1E2761; }
  .badge {
    font-size: 10.5px; font-weight: 600; padding: 2px 9px; border-radius: 12px;
    background: #DBEAFE; color: #1E3A8A;
  }

  .shinka-flow {
    display: grid; grid-template-columns: 1fr 22px 1fr 22px 1fr 22px 1fr;
    align-items: stretch; gap: 4px; margin-bottom: 10px;
  }
  .scard {
    background: #FFFFFF; border: 1px solid #93C5FD; border-top: 3.5px solid #1D4ED8;
    border-radius: 7px; padding: 8px 10px;
  }
  .scard.s2 { border-top-color: #0F5B78; }
  .scard.s3 { border-top-color: #6D28D9; }
  .scard.s4 { border-top-color: #15803D; }
  .scard-t { font-size: 11.6px; font-weight: 700; color: #111827; margin-bottom: 3px; }
  .scard-d { font-size: 10.4px; line-height: 1.42; color: #374151; }
  .sarrow { display: flex; align-items: center; justify-content: center; font-size: 15px; font-weight: 700; color: #1D4ED8; }

  .bench-strip {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px;
  }
  .bchip {
    background: #FFFFFF; border: 1px solid #BFDBFE; border-left: 3.5px solid #15803D;
    border-radius: 6px; padding: 6px 9px;
  }
  .bchip .bt { font-size: 11px; font-weight: 700; color: #14532D; }
  .bchip .bd { font-size: 10px; line-height: 1.38; color: #374151; margin-top: 2px; }

  .bot-box {
    background: #F8FAFC;
    border: 1.5px solid #0F5B78;
    border-radius: 10px;
    padding: 12px 15px;
  }
  .bot-box .sec-title { color: #0F5B78; }
  .bot-box .badge { background: #CFFAFE; color: #155E75; }

  .tri-grid {
    display: grid; grid-template-columns: 1.18fr 1fr 0.96fr; gap: 11px;
  }
  .col-card {
    background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 8px;
    padding: 10px 12px; display: flex; flex-direction: column; gap: 7px;
  }
  .col-head {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 5px; border-bottom: 1.5px solid #E2E8F0;
  }
  .col-t { font-size: 12.6px; font-weight: 700; color: #1E2761; }
  .col-pill { font-size: 9.8px; font-weight: 700; padding: 2px 7px; border-radius: 10px; background: #E0E7FF; color: #1E3A8A; }
  .col-c2 .col-t { color: #5B21B6; }
  .col-c2 .col-pill { background: #EDE9FE; color: #5B21B6; }
  .col-c3 .col-t { color: #92400E; }
  .col-c3 .col-pill { background: #FEF3C7; color: #92400E; }

  .fw-item {
    background: #F8FAFC; border-left: 3px solid #2563EB; border-radius: 5px;
    padding: 6px 8px;
  }
  .col-c2 .fw-item { border-left-color: #7C3AED; }
  .col-c3 .fw-item { border-left-color: #D97706; }
  .fw-name { font-size: 11.2px; font-weight: 700; color: #111827; }
  .fw-desc { font-size: 10.1px; line-height: 1.4; color: #374151; margin-top: 2px; }

  .merge-bar {
    margin-top: 10px;
    background: #ECFDF5; border: 1px dashed #15803D; border-radius: 7px;
    padding: 7px 12px; font-size: 10.8px; color: #14532D; line-height: 1.42;
  }
  .footer {
    margin-top: 9px; display: flex; justify-content: space-between;
    font-size: 10.3px; color: #6B7280; border-top: 1px solid #E5E7EB; padding-top: 6px;
  }
</style>
</head>
<body>
  <div class="header">
    <div class="title">图 8：ShinkaEvolve（ICLR 2026）深度架构解剖与 2025–2026 行业三大流派头部 RSI 架构全景图谱</div>
    <div class="subtitle">Deep-Dive into ShinkaEvolve's Sample-Efficient Evolutionary Loop &amp; Architectural Landscape of Flagship Industry RSI Frameworks</div>
  </div>

  <div class="top-box">
    <div class="sec-head">
      <div class="sec-title">A. Sakana AI ShinkaEvolve（ICLR 2026, Apache 2.0 开源）——以四大算法机制将程序演化样本效率提升一个数量级</div>
      <div class="badge">核心包：shinka.core (EvolutionRunner) · shinka.database · shinka.launch · WebUI</div>
    </div>
    <div class="shinka-flow">
      <div class="scard">
        <div class="scard-t">① 探索-利用平衡父代采样</div>
        <div class="scard-d">多岛屿子种群归档维护精英约束与步石（Stepping-Stone）谱系，平衡高分利用与多样性探索，避免过早陷入局部最优。</div>
      </div>
      <div class="sarrow">→</div>
      <div class="scard s2">
        <div class="scard-t">② 双阶段新颖性拒绝采样</div>
        <div class="scard-d">先做代码 Embedding 相似度查重，再经 LLM-as-Novelty-Judge 判定提案创造力，前置拦截平庸微调变体，省去昂贵无效评估。</div>
      </div>
      <div class="sarrow">→</div>
      <div class="scard s3">
        <div class="scard-t">③ Bandit 自适应模型集成</div>
        <div class="scard-d">基于多臂老虎机按实时边际增益动态调配多模型概率（快/强推理模型自适应切换），随演化进程自动择优模型。</div>
      </div>
      <div class="sarrow">→</div>
      <div class="scard s4">
        <div class="scard-t">④ 在线元草稿本知识扩散</div>
        <div class="scard-d">周期性提炼三层元经验（个体摘要 + 全局规律洞察 + 可执行实现建议）附加至变异 Prompt，驱动跨分支规律复用。</div>
      </div>
    </div>
    <div class="bench-strip">
      <div class="bchip">
        <div class="bt">★ MoE 负载均衡损失（核心突破）</div>
        <div class="bd">仅 <b>30 代</b>超越 DeepSeek Global LBL：低效路由 <b>-5.81%</b>，7 基准均升 <b>+1.73%</b>，零改泛化至 <b>5× 更大 MoE</b>。</div>
      </div>
      <div class="bchip">
        <div class="bt">Circle Packing（n=26）</div>
        <div class="bd">仅用 <b>150 次评估</b>刷新 SOTA，较 AlphaEvolve 所需数千次样本效率提升一个数量级。</div>
      </div>
      <div class="bchip">
        <div class="bt">AIME 智能体脚手架演化</div>
        <div class="bd">以 gpt-4.1-nano 演化 75 代，7 次查询达帕累托峰值，成功跨年（2025）且跨模型迁移至 o4-mini/gpt-4.1。</div>
      </div>
      <div class="bchip">
        <div class="bt">ALE-Bench 组合优化竞赛</div>
        <div class="bd">在真实复杂启发式算法基准上持续产出超越人类与基线的多阶段混合策略。</div>
      </div>
    </div>
  </div>

  <div class="bot-box">
    <div class="sec-head">
      <div class="sec-title">B. 2025–2026 行业头部 RSI 架构三大主流演进流派与技术代际跃迁</div>
      <div class="badge">横向覆盖 Google DeepMind · Meta · Sakana AI · UC Berkeley · ByteDance · DeepSeek</div>
    </div>
    <div class="tri-grid">
      <div class="col-card">
        <div class="col-head">
          <div class="col-t">流派一：演化程序与算子发现系</div>
          <div class="col-pill">L2 → L5 元演化</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">Google DeepMind · AlphaEvolve (2025–26)</div>
          <div class="fw-desc">工业级闭源标杆：Prompt Sampler + Gemini Flash/Pro + MAP-Elites 多岛 + 级联评估，打通 Borg/TPU/XLA/Gemini 间接递归闭环 [5]。</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">OpenEvolve (7.6K★) &amp; ShinkaEvolve (ICLR'26)</div>
          <div class="fw-desc">开源社区两大支柱：OpenEvolve 复现 MAP-Elites + 绝对最优追踪 + 并行池（MLX Metal 内核 +106% 峰值 [68]）；ShinkaEvolve 专注极致样本效率 [12, 67]。</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">UC Berkeley · AdaEvolve &amp; EvoX (SkyDiscover, 2026)</div>
          <div class="fw-desc"><b>AdaEvolve</b> 以单一信号 G(t) 联动 L1 探索/L2 跨岛 Bandit/L3 Meta-Guidance 零超参横扫 185 题 [41]；<b>EvoX</b> 同步演化“搜索策略自身”迈向元演化 [69]。</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">Meta KernelEvolve (ISCA'26) &amp; ModelBlaster (2026)</div>
          <div class="fw-desc">KernelEvolve 主攻跨 H100/MI350/MTIA 单算子（+60% 推理吞吐 [40]）；ModelBlaster 打通整模型计算图重写与内环算子 RL 双向反馈（B200 5.58× [70]）。</div>
        </div>
      </div>

      <div class="col-card col-c2">
        <div class="col-head">
          <div class="col-t">流派二：自指元智能体与脚手架自改系</div>
          <div class="col-pill">L2 → L5 改写 U/V</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">Sakana AI · Darwin Gödel Machine (DGM, 2025–26)</div>
          <div class="fw-desc">用开放式谱系归档树 + SWE-bench 经验验证取代哥德尔机形式证明，SWE 解决率 20%→50% 且跨基座迁移，但归档规则仍固定 [6]。</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">Meta AI · HyperAgents (arXiv:2603.19461, 2026)</div>
          <div class="fw-desc"><b>核心突破</b>：将任务智能体与自修改元智能体统一入同一可编辑代码库，首次让“元级修改程序本身”可被迭代重写，直指 L5 元改进 [71]。</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">Meta-Harness / Co-Harness (2026) &amp; RQGM / ASGM</div>
          <div class="fw-desc">Meta-Harness 端到端搜索脚手架 [13]；Co-Harness 交替演化脚手架与权重；RQGM 将评估器拉入对抗共演化 [10]，ASGM 演化多智能体组织拓扑 [14]。</div>
        </div>
      </div>

      <div class="col-card col-c3">
        <div class="col-head">
          <div class="col-t">流派三：参数闭环 RLVR 算力底座系</div>
          <div class="col-pill">L1 → L3 权重内化</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">ByteDance veRL (EuroSys'25) &amp; AReaL (NeurIPS'25)</div>
          <div class="fw-desc">奠定混合控制编排（3D-HybridEngine）与全异步训推解耦标准，解决多轮长尾轨迹阻塞与跨引擎权重重排 [19, 20]。</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">VenusRL / TideRL / Libra (2026)</div>
          <div class="fw-desc">攻克长周期非平稳漂移与 250TB 沙箱内存墙：CoW 模板页表降环境成本 89%、就绪度弹性重配 GPU 提速 4.24×–5.6× [15, 22, 66]。</div>
        </div>
        <div class="fw-item">
          <div class="fw-name">DeepSeek-V3.2 &amp; Absolute Zero (AZR)</div>
          <div class="fw-desc">1,800+ 合成交互环境 + Keep Routing 训推对齐 [50]；AZR 以单模型自提题+自解题实现零外部数据权重自博弈 [8]。</div>
        </div>
      </div>
    </div>

    <div class="merge-bar">
      <b>2026 下半年架构合流终局（Dual-Speed Unified RSI）：</b>三大流派正迅速走向融合——快环（分钟级）采用 <b>ShinkaEvolve / AdaEvolve / EvoX / HyperAgents</b> 演化代码、脚手架与搜索策略本身；中环依托 <b>FaaS / Modal 百万沙箱 + 超节点硬件剖析</b>输出零作弊物理反馈；慢环（天/周级）经 <b>veRL / VenusRL</b> 将高价值轨迹蒸馏回基座权重 θ，形成“符号架构演化 × 神经权重内化”的双速复利引擎。
    </div>
  </div>

  <div class="footer">
    <div>数据来源：ShinkaEvolve [12, 67]、AlphaEvolve [5]、OpenEvolve [68]、AdaEvolve [41]、EvoX [69]、KernelEvolve [40]、ModelBlaster [70]、HyperAgents [71]、veRL/AReaL/VenusRL [15, 19, 20]。</div>
    <div>RSI Academic Survey (2026) · Figure 8</div>
  </div>
</body>
</html>
"""

html_path = SURVEY_DIR / "_fig8_tmp.html"
html_path.write_text(HTML, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
    page.goto(f"file://{html_path}", wait_until="networkidle")
    height = page.evaluate("document.body.scrollHeight")
    page.set_viewport_size({"width": 1400, "height": height})
    page.screenshot(path=str(OUT_PNG), full_page=True)
    browser.close()

html_path.unlink(missing_ok=True)
print("Saved:", OUT_PNG, "height:", height)
