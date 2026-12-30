#!/usr/bin/env python3
"""Render Figure 13: Model-Centric Equivalence Analysis & Convergence Architecture
between Parameter-Updating RSI and RL Post-Training Fine-Tuning ([127]-[142]).
"""

from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

OUT_PATH = Path(__file__).resolve().parents[2] / "survey" / "figures" / "fig13_param_rsi_posttrain_convergence.png"

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1440px;
    background: #F8FAFC;
    font-family: "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
    color: #1E293B;
    padding: 20px 24px 16px 24px;
  }
  .hdr {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2.5px solid #1E2761;
    padding-bottom: 9px;
    margin-bottom: 13px;
  }
  .hdr h1 { font-size: 22px; font-weight: 800; color: #1E2761; letter-spacing: -0.2px; }
  .hdr .sub { font-size: 12px; color: #475569; margin-top: 3px; }
  .badge {
    background: #1E2761; color: #fff; font-size: 11px; font-weight: 700;
    padding: 5px 12px; border-radius: 999px; white-space: nowrap;
  }

  /* Upper 3-column architectural synthesis */
  .top-grid {
    display: grid;
    grid-template-columns: 0.90fr 1.32fr 1.18fr;
    gap: 12px;
    margin-bottom: 12px;
  }
  .panel {
    background: #FFFFFF;
    border: 1.4px solid #CBD5E1;
    border-radius: 10px;
    padding: 11px 12px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    display: flex;
    flex-direction: column;
  }
  .panel-hdr {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
    padding-bottom: 6px;
    border-bottom: 1.5px solid #E2E8F0;
  }
  .panel-title { font-size: 13.2px; font-weight: 800; color: #0F172A; display: flex; align-items: center; gap: 6px; }
  .pill {
    font-size: 10px; font-weight: 700; padding: 2px 8px; border-radius: 999px; color: #fff;
  }
  .p-slate { background: #475569; }
  .p-navy  { background: #1E2761; }
  .p-teal  { background: #0F5B78; }
  .p-purp  { background: #6D28D9; }
  .p-grn   { background: #137333; }
  .p-amb   { background: #B06000; }
  .p-red   { background: #B91C1C; }

  .mono {
    font-family: "Noto Sans Mono CJK SC", "DejaVu Sans Mono", monospace;
    font-size: 10.2px;
    background: #F1F5F9;
    padding: 0.5px 4px;
    border-radius: 3px;
    color: #0F172A;
  }

  /* Left Panel: Micro-equivalence */
  .eq-box {
    background: #F8FAFC;
    border: 1.2px solid #94A3B8;
    border-radius: 7px;
    padding: 8px 10px;
    margin-bottom: 8px;
    text-align: center;
  }
  .eq-formula {
    font-family: "Noto Sans Mono CJK SC", monospace;
    font-size: 12px;
    font-weight: 800;
    color: #1E2761;
    margin-bottom: 3px;
  }
  .eq-sub { font-size: 10.5px; color: #475569; line-height: 1.38; }
  .side-mini {
    background: #F1F5F9;
    border-left: 3.5px solid #475569;
    border-radius: 5px;
    padding: 7px 9px;
    margin-bottom: 7px;
    font-size: 10.7px;
    line-height: 1.42;
  }
  .side-mini strong:first-child { color: #0F172A; display: block; margin-bottom: 2px; font-size: 11px; }
  .side-mini strong { color: #0F172A; }
  .verdict-left {
    margin-top: auto;
    background: #FEF3C7;
    border: 1.2px solid #F59E0B;
    border-radius: 7px;
    padding: 8px 9px;
    font-size: 10.6px;
    line-height: 1.42;
    color: #78350F;
  }
  .verdict-left strong { color: #92400E; }

  /* Center Panel: 5 Model-Centric Divides */
  .div-row {
    display: grid;
    grid-template-columns: 112px 1fr;
    gap: 7px;
    align-items: stretch;
    margin-bottom: 6px;
  }
  .div-row:last-child { margin-bottom: 0; }
  .div-tag {
    border-radius: 6px;
    padding: 6px 7px;
    color: #fff;
    font-size: 10.3px;
    font-weight: 800;
    line-height: 1.28;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .div-tag span { font-size: 9px; font-weight: 500; opacity: 0.9; margin-top: 2px; }
  .div-body {
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 10.4px;
    line-height: 1.38;
    color: #334155;
  }
  .div-body strong { color: #0F172A; }

  /* Right Panel: Dual-Speed Unified Flywheel */
  .fly-box {
    border-radius: 8px;
    padding: 8px 10px;
    margin-bottom: 7px;
  }
  .fly-outer {
    background: #ECFEFF;
    border: 1.4px solid #0891B2;
  }
  .fly-gate {
    background: #FFFBEB;
    border: 1.4px dashed #D97706;
    text-align: center;
  }
  .fly-inner {
    background: #EFF6FF;
    border: 1.4px solid #1E2761;
  }
  .fly-arch {
    background: #F5F3FF;
    border: 1.3px solid #7C3AED;
    margin-bottom: 0;
    margin-top: auto;
  }
  .fly-title { font-size: 11.4px; font-weight: 800; margin-bottom: 3px; }
  .fly-outer .fly-title { color: #0E7490; }
  .fly-gate .fly-title  { color: #B45309; }
  .fly-inner .fly-title { color: #1E2761; }
  .fly-arch .fly-title  { color: #6D28D9; }
  .fly-txt { font-size: 10.4px; line-height: 1.40; color: #334155; }
  .arrow-row {
    display: flex;
    justify-content: space-around;
    font-size: 10.2px;
    font-weight: 800;
    color: #0F5B78;
    margin: -3px 0 4px 0;
  }

  /* Lower Section: 4 Converged Frontier Tracks */
  .bot-wrap {
    background: #FFFFFF;
    border: 1.4px solid #CBD5E1;
    border-radius: 10px;
    padding: 10px 13px 11px 13px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
  }
  .bot-hdr {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }
  .bot-title { font-size: 13.4px; font-weight: 800; color: #1E2761; display: flex; align-items: center; gap: 7px; }
  .bot-sub { font-size: 10.8px; color: #475569; }
  .track-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }
  .track-card {
    border-radius: 8px;
    padding: 9px 10px;
    border: 1.2px solid #CBD5E1;
    background: #F8FAFC;
    display: flex;
    flex-direction: column;
  }
  .t1 { border-top: 3.5px solid #0F5B78; background: #F0FDFA; }
  .t2 { border-top: 3.5px solid #137333; background: #F0FDF4; }
  .t3 { border-top: 3.5px solid #B06000; background: #FFFBEB; }
  .t4 { border-top: 3.5px solid #6D28D9; background: #F5F3FF; }
  .track-card h4 { font-size: 11.4px; font-weight: 800; margin-bottom: 5px; }
  .t1 h4 { color: #0F5B78; }
  .t2 h4 { color: #137333; }
  .t3 h4 { color: #B06000; }
  .t4 h4 { color: #6D28D9; }
  .track-card ul { list-style: none; font-size: 10.2px; line-height: 1.40; color: #334155; }
  .track-card li { margin-bottom: 4px; padding-left: 10px; position: relative; }
  .track-card li:last-child { margin-bottom: 0; }
  .track-card li::before { content: "▸"; position: absolute; left: 0; font-weight: 800; color: inherit; }
  .track-card strong { color: #0F172A; }
  .track-foot {
    margin-top: auto;
    padding-top: 5px;
    border-top: 1px dashed #CBD5E1;
    font-size: 9.8px;
    font-weight: 700;
    color: #475569;
  }

  .footer {
    margin-top: 9px;
    display: flex;
    justify-content: space-between;
    font-size: 10.2px;
    color: #64748B;
  }
</style>
</head>
<body>
  <div class="hdr">
    <div>
      <h1>图 13：模型参数视角下的等价性辨析与未来融合架构——强化后训练微调 × 参数更新型 RSI</h1>
      <div class="sub">直面“单步梯度无异”之问：拆解五大模型级信息/优化分水岭、诊断切换律与 2025–2026 四大融合前沿路线（[127–142]）</div>
    </div>
    <div class="badge">模型参数视角 · 分水岭与双速融合</div>
  </div>

  <!-- Upper 3-Column Synthesis -->
  <div class="top-grid">
    <!-- Col 1: Micro-level Gradient Equivalence -->
    <div class="panel">
      <div class="panel-hdr">
        <div class="panel-title"><span class="pill p-slate">微观切面</span> 一、为何“站在权重内”看似无异？</div>
      </div>
      <div class="eq-box">
        <div class="eq-formula">θ<sub>t+1</sub> = θ<sub>t</sub> + η · ∇<sub>θ</sub> J(θ<sub>t</sub> ; τ<sub>1:T</sub>, r)</div>
        <div class="eq-sub">单步参数更新算子完全同构：均经多轮交互 Rollout、验证奖励/KL 优势估计与反向传播写回权重。</div>
      </div>
      <div class="side-mini">
        <strong>强化后训练微调（Agentic RLVR / GRPO）</strong>
        多轮调工具/沙箱生成轨迹 → 规则或单测打分 → 按梯度更新参数 θ；单步视角下已具备“多轮试错→改自身权重”。
      </div>
      <div class="side-mini">
        <strong>参数更新型 RSI（AZR / SEAL / SIA / WHALE）</strong>
        同样落回 SFT / Rejection-Sampling / GRPO / 自蒸馏梯度更新；<strong>不存在脱离反向传播的神秘“新学习物理”</strong>。
      </div>
      <div class="verdict-left">
        <strong>核心辨析结论（微观等价 ≠ 宏观等价）：</strong><br/>
        只盯住第 t 步梯度 Δθ，二者几乎无差；真正拉开质变的，是<strong>输入给梯度的信息源是否突破基座支撑集、参数与脚手架是否联合演化、以及学习过程是否跨越部署边界实现二阶自指</strong>。
      </div>
    </div>

    <!-- Col 2: Five Model-Centric Divides -->
    <div class="panel">
      <div class="panel-hdr">
        <div class="panel-title"><span class="pill p-navy">本质破壁</span> 二、打破假象：五大模型级本质分水岭（表 4B）</div>
      </div>

      <div class="div-row">
        <div class="div-tag" style="background:#1E2761;">1. 信息论上界<span>锐化 vs. 扩界</span></div>
        <div class="div-body">
          <strong>Yue et al. (NeurIPS'25 Oral [127])</strong> 实证常规静态 RLVR 仅锐化 <span class="mono">pass@1</span>，大 k <span class="mono">pass@k</span> 反落后基座；参数型 RSI 借外环搜索发现支撑集外新策略再回灌蒸馏进 θ，实现真正能力扩界。
        </div>
      </div>

      <div class="div-row">
        <div class="div-tag" style="background:#0F5B78;">2. 耦合优化域<span>单 θ vs. (θ, H)</span></div>
        <div class="div-body">
          后训练冻结脚手架 H<sub>0</sub>；联合 RSI 面临强协同适配：<strong>[139]</strong> 实证在演化脚手架下离线模仿强专家致弱模型全线暴跌 <strong>−4~−30 分</strong>，须用同策略单轮纠错（<strong>+8.2</strong>）守护适配。
        </div>
      </div>

      <div class="div-row">
        <div class="div-tag" style="background:#B06000;">3. 分布动力学<span>静态 D vs. P(x|θ<sub>t</sub>)</span></div>
        <div class="div-body">
          后训练基于人类静态题库 D<sub>human</sub>（i.i.d. 易饱和）；参数型 RSI 由 θ<sub>t</sub> 自身生成前沿课程（<strong>R-Zero [129]</strong> 零数据、<strong>Meta SPICE [130]</strong> 语料锚定 <strong>+8.9%/+9.8%</strong>），直面非平稳自诱发链。
        </div>
      </div>

      <div class="div-row">
        <div class="div-tag" style="background:#137333;">4. 生命周期<span>离线冻结 vs. 持续</span></div>
        <div class="div-body">
          后训练上线即永久冻结；RSI 消融训推界限：<strong>TTT-Discover [132]</strong> 测试时针对单难题在线 RL 刷新 SOTA；<strong>SDFT [133]</strong> 推进持续编译，但 <strong>[135]</strong> 警示自蒸馏伪影放大反逊保守 GRPO。
        </div>
      </div>

      <div class="div-row">
        <div class="div-tag" style="background:#6D28D9;">5. 二阶自指<span>人工配方 vs. 自编排</span></div>
        <div class="div-body">
          <strong>MIT SEAL [128]</strong> 让模型自生成微调数据与超参（Self-Edit）；<strong>AI Post-Training AI [137]</strong> 分析 1,338 轨迹揭露现有 Agent 策略切换率仅 <strong>2.1%</strong>（单次人类转向可反超 <strong>+17.44 分</strong>）。
        </div>
      </div>
    </div>

    <!-- Col 3: Unified Convergence Architecture -->
    <div class="panel">
      <div class="panel-hdr">
        <div class="panel-title"><span class="pill p-teal">融合终局</span> 三、统一双速融合架构（正在发生）</div>
      </div>

      <div class="fly-box fly-outer">
        <div class="fly-title">外环 · RSI 发现与控制面（System-2：分钟–小时级）</div>
        <div class="fly-txt">
          脚手架/工具/记忆演化（Meta-Harness / SIA / Co-Harness）+ 自博弈课程（R-Zero / SPICE）+ 测试时搜索 → <strong>消除 F2/F3 过程失败、产出支撑集外高质量新轨迹</strong>。
        </div>
      </div>

      <div class="arrow-row">
        <span>⬇ 诊断触发内化（Write 行为 / F4 瓶颈）</span>
        <span>⬆ 释放上下文开启更高阶搜索</span>
      </div>

      <div class="fly-box fly-gate">
        <div class="fly-title">诊断切换门（Diagnose-then-Intervene Law [142]）</div>
        <div class="fly-txt">
          <span class="mono">ΔS = q̄·Δr + r'·Δq̄</span>：<strong>F2/F3 过程失败 → 演化 Harness</strong>；<strong>F4 内容失败 → 权重训练</strong>；改“写”行为内化入 θ，改“看”观测留运行时 [142]。
        </div>
      </div>

      <div class="arrow-row">
        <span>⬇ 同策略单轮纠错 / 小步高频交错（WHALE [138]）</span>
      </div>

      <div class="fly-box fly-inner">
        <div class="fly-title">内环 · 强化后训练编译引擎（System-1：小时–天级）</div>
        <div class="fly-txt">
          将外环验证轨迹经 <strong>GRPO / Rejection-Sampling / SDFT / Harness-Zero [140]</strong> 蒸馏编译回 θ：F4 失败 <strong>28%→5%</strong> [142]，卸甲后仍反超且省 <strong>27%–86%</strong> Token [140]。
        </div>
      </div>

      <div class="fly-box fly-arch">
        <div class="fly-title">远期合流 · 架构-优化器一体化（Nested Learning [131]）</div>
        <div class="fly-txt">
          打破“后训练 vs. 推理”人工分段：以连续多速记忆系统（Hope）在神经网络原生层统一快上下文与慢参数巩固。
        </div>
      </div>
    </div>
  </div>

  <!-- Lower Section: 4 Converged Research Fronts -->
  <div class="bot-wrap">
    <div class="bot-hdr">
      <div class="bot-title"><span class="pill p-grn">2025–2026 前沿实证图谱</span> 四、探讨“RSI × 后训练融合”的四大核心研究路线（表 4C）</div>
      <div class="bot-sub">结论：后训练微调正沉淀为 RSI 的内环参数编译器，而 RSI 正升级为后训练的外环持续控制与信息注入机制</div>
    </div>
    <div class="track-grid">
      <div class="track-card t1">
        <h4>路线一 · 脚手架与权重交替协同演化</h4>
        <ul>
          <li><strong>SIA [134]：</strong>Feedback-Agent 同步改 H 与 θ，三域全胜纯脚手架（LawBench <strong>+25.1%</strong>、GPU 核快 <strong>12.4%</strong>、去噪 <strong>+20.4%</strong>）。</li>
          <li><strong>Co-Harness [136]：</strong>HarnessCritic 诊断 ↔ 权重微调交替两轮 <strong>58.5→78.9%</strong>（超人类静态脚手架 +24.7 pp）。</li>
          <li><strong>Stanford WHALE [138] & COEVO [141]：</strong>小步交错优于大阶段串行（<strong>+4.15–24.38 pp</strong>）；熵与注意力引导参数–上下文共演化。</li>
        </ul>
        <div class="track-foot">定位：最直接的工业“双杠杆”融合范式</div>
      </div>

      <div class="track-card t2">
        <h4>路线二 · 脚手架蒸馏内化与诊断切换律</h4>
        <ul>
          <li><strong>Harness-Zero [140]：</strong>借 <span class="mono">agent-as-harness</span> 蒸馏后彻底卸载特化脚手架，成功率 <strong>23.3→44.3%</strong>（反超挂脚手架 41.7%），Token <strong>−27%~86%</strong>。</li>
          <li><strong>Harness Ceiling [142]：</strong>划定 F2/F3 vs. F4 失败谱与“改写内化、改看外置”黄金准则，9B 权重微调将 F4 压至 <strong>5%–7%</strong>。</li>
          <li><strong>On-Policy Correction [139]：</strong>破解离线模仿 <strong>−4~−30</strong> 倒退陷阱，单轮纠错守住适配再升 <strong>+8.2</strong>。</li>
        </ul>
        <div class="track-foot">定位：解决“何时训权重、何时保脚手架”</div>
      </div>

      <div class="track-card t3">
        <h4>路线三 · 自博弈 × 测试时训练 × 持续自蒸馏</h4>
        <ul>
          <li><strong>R-Zero [129] & Meta SPICE [130]：</strong>Challenger/Reasoner 零数据与语料锚定自博弈，摆脱静态人类题库饱和上限。</li>
          <li><strong>TTT-Discover [132]：</strong>打破离线后训练泛化目标，测试时针对单难题在线 RL 改权重，开源 120B 刷新数学/GPU 核 <strong>2×</strong> SOTA。</li>
          <li><strong>MIT SEAL [128] & SDFT [133]：</strong>模型自生微调配方；但 <strong>Denser ≠ Better [135]</strong> 警示持续自蒸馏漂移反逊保守 GRPO。</li>
        </ul>
        <div class="track-foot">定位：消融训推边界的在线参数自进化</div>
      </div>

      <div class="track-card t4">
        <h4>路线四 · 嵌套架构一体化与 AI 接管后训练</h4>
        <ul>
          <li><strong>Google Nested Learning [131]：</strong>统一神经网络架构与梯度优化器为多级嵌套关联记忆，Hope 模型原生支持多时间尺度持续学习。</li>
          <li><strong>AI Post-Training AI [137]：</strong>外环 RSI 直接端到端执行 LLM 后训练（1,338 轨迹实证），揭示“执行强但策略切换率仅 <strong>2.1%</strong>”的二阶元决策短板。</li>
          <li><strong>长期合流目标：</strong>把“推翻当前后训练配方”本身建模为可奖励决策，打通真正 L4–L5 闭环。</li>
        </ul>
        <div class="track-foot">定位：从外挂工具链迈向原生自修改学习机</div>
      </div>
    </div>
  </div>

  <div class="footer" style="font-size: 9.4px; align-items: center; gap: 12px;">
    <span>一手文献：Yue [127] · SEAL [128] · R-Zero [129] · SPICE [130] · Nested Learning [131] · TTT-Discover [132] · SDFT [133] · SIA [134] · Denser≠Better [135] · Co-Harness [136] · AI-PT [137] · WHALE [138] · On-Policy [139] · Harness-Zero [140] · COEVO [141] · Harness Ceiling [142]</span>
    <span style="white-space: nowrap; font-weight: 700;">14_RSI_Academic_Survey_2026 · Fig. 13</span>
  </div>
</body>
</html>
"""

def main():
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page.set_content(HTML, wait_until="load")
        h = page.evaluate("document.body.scrollHeight")
        page.set_viewport_size({"width": 1440, "height": h})
        page.screenshot(path=str(OUT_PATH), full_page=True)
        browser.close()
    im = Image.open(OUT_PATH).convert("RGB")
    q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q.save(OUT_PATH, optimize=True)
    print(f"Rendered {OUT_PATH} -> {im.size[0]}x{im.size[1]} ({OUT_PATH.stat().st_size/1024:.1f} KB)")

if __name__ == "__main__":
    main()
