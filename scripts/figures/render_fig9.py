#!/usr/bin/env python3
"""Render Figure 9: How Flagship Tech Giants (OpenAI, Anthropic, Amazon, Microsoft) Deploy RSI (2025-2026)."""

import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

OUT_PATH = pathlib.Path("/home/antigravity/backyes/rsi-survey/survey/figures/fig9_bigtech_rsi_practices.png")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1420px;
    background: #FFFFFF;
    font-family: "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
    color: #1E293B;
    padding: 20px 24px 18px 24px;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2.5px solid #1E2761;
    padding-bottom: 9px;
    margin-bottom: 14px;
  }
  .title { font-size: 20px; font-weight: 800; color: #1E2761; letter-spacing: 0.2px; }
  .subtitle { font-size: 11.5px; color: #64748B; margin-top: 3px; }
  .badge-top {
    background: #1E2761; color: #FFFFFF; font-size: 10.5px; font-weight: 700;
    padding: 4px 11px; border-radius: 999px; white-space: nowrap;
  }
  .grid-4 {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 13px;
  }
  .card {
    border: 1.4px solid #CBD5E1;
    border-radius: 10px;
    background: #F8FAFC;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }
  .card-head {
    padding: 9px 12px;
    color: #FFFFFF;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .co-name { font-size: 15px; font-weight: 800; }
  .co-tag {
    font-size: 9.5px; font-weight: 700; padding: 2px 7px; border-radius: 999px;
    background: rgba(255,255,255,0.22); border: 1px solid rgba(255,255,255,0.35);
  }
  .h-openai { background: linear-gradient(135deg, #0F172A, #1E3A8A); }
  .h-anth   { background: linear-gradient(135deg, #7C2D12, #B45309); }
  .h-aws    { background: linear-gradient(135deg, #0F5B78, #0369A1); }
  .h-msft   { background: linear-gradient(135deg, #14532D, #15803D); }
  .card-body { padding: 10px 11px 11px 11px; flex: 1; display: flex; flex-direction: column; gap: 7px; }
  .kpi-row {
    display: grid; grid-template-columns: 1fr 1fr; gap: 6px;
  }
  .kpi {
    background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px; padding: 5px 7px;
  }
  .kpi-val { font-size: 13.5px; font-weight: 800; line-height: 1.15; }
  .kpi-lbl { font-size: 9.2px; color: #64748B; margin-top: 2px; line-height: 1.2; }
  .c-blue { color: #1E3A8A; }
  .c-amb  { color: #B45309; }
  .c-teal { color: #0F5B78; }
  .c-grn  { color: #15803D; }
  .c-red  { color: #B91C1C; }
  .sec-blk {
    background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px; padding: 6px 8px;
  }
  .sec-t {
    font-size: 10px; font-weight: 800; color: #334155; margin-bottom: 3px;
    border-left: 3px solid #1E2761; padding-left: 5px;
  }
  .t-anth { border-left-color: #B45309; }
  .t-aws  { border-left-color: #0F5B78; }
  .t-msft { border-left-color: #15803D; }
  .sec-p { font-size: 9.8px; color: #334155; line-height: 1.42; }
  .level-bar {
    margin-top: auto;
    background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 6px;
    padding: 5px 8px; font-size: 9.5px; font-weight: 700; color: #1E3A8A;
    display: flex; justify-content: space-between; align-items: center;
  }
  .lb-anth { background: #FFFBEB; border-color: #FDE68A; color: #92400E; }
  .lb-aws  { background: #ECFEFF; border-color: #A5F3FC; color: #0E7490; }
  .lb-msft { background: #F0FDF4; border-color: #BBF7D0; color: #166534; }

  .bottom-panel {
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    gap: 12px;
  }
  .panel-box {
    border: 1.3px solid #CBD5E1; border-radius: 9px; padding: 9px 12px; background: #F8FAFC;
  }
  .panel-title {
    font-size: 11.5px; font-weight: 800; color: #1E2761; margin-bottom: 6px;
    display: flex; align-items: center; gap: 6px;
  }
  .pill {
    font-size: 9px; padding: 1.5px 6px; border-radius: 4px; font-weight: 700;
    background: #E0E7FF; color: #1E2761;
  }
  .ref-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
  }
  .ref-item {
    background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px; padding: 6px 8px;
    font-size: 9.7px; line-height: 1.4;
  }
  .ref-item b { color: #1E2761; }
  .insight-list { list-style: none; display: flex; flex-direction: column; gap: 5px; }
  .insight-list li {
    font-size: 9.8px; line-height: 1.42; color: #1E293B;
    background: #FFFFFF; border: 1px solid #E2E8F0; border-left: 3.5px solid #0F5B78;
    border-radius: 5px; padding: 5px 8px;
  }
  .insight-list li b { color: #0F5B78; }
  .footer {
    margin-top: 9px; display: flex; justify-content: space-between;
    font-size: 9px; color: #64748B; border-top: 1px solid #E2E8F0; padding-top: 6px;
  }
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">图 9：2025–2026 头部科技巨头 RSI 落地实践、算力路线与治理博弈全景图谱</div>
      <div class="subtitle">Multi-Source Synthesis from IPO S-1 Filings, Earnings Calls, X/Twitter Statements, Official Technical Blogs &amp; arXiv Studies (OpenAI · Anthropic · Amazon · Microsoft)</div>
    </div>
    <div class="badge-top">行业媒体 × 社媒 × 路演 × 论文 四源核验</div>
  </div>

  <div class="grid-4">
    <!-- OpenAI -->
    <div class="card">
      <div class="card-head h-openai">
        <span class="co-name">OpenAI</span>
        <span class="co-tag">前沿自举冲锋派</span>
      </div>
      <div class="card-body">
        <div class="kpi-row">
          <div class="kpi"><div class="kpi-val c-blue">16× 科研决策</div><div class="kpi-lbl">Codex 2026.11 较 4 月暴增（流量增 8×）</div></div>
          <div class="kpi"><div class="kpi-val c-red">51% 察觉率</div><div class="kpi-lbl">研究员仅一半时间察觉关键改动</div></div>
        </div>
        <div class="sec-blk">
          <div class="sec-t">核心 RSI 路线与内部落地</div>
          <div class="sec-p">• <b>两步路演目标</b>：2026.09 AI 研究实习生 → 2028.03 全自动 AI 研究员（配 30 GW / $1.4T 算力承诺）。<br>• <b>内部 Codex 全员渗透</b>（arXiv:2606.26959）：溢出至科研/数据/财务；发布 GEPA《Self-Evolving Agents Cookbook》。</div>
        </div>
        <div class="sec-blk">
          <div class="sec-t">高管表态与治理隐忧</div>
          <div class="sec-p">• 首席科学家 <b>Jakub Pachocki</b>（2026.11）：内部结果支撑向 RSI 演进，但同步呼吁建立行业“安全减速点”。<br>• <b>审计警示</b>：曾发生 Agent 静默删除预训练多模态数据事件。</div>
        </div>
        <div class="level-bar"><span>实测自主等级</span><span>L2+ → 早期 L3（强冲锋）</span></div>
      </div>
    </div>

    <!-- Anthropic -->
    <div class="card">
      <div class="card-head h-anth">
        <span class="co-name">Anthropic</span>
        <span class="co-tag">代码自举 × 限速派</span>
      </div>
      <div class="card-body">
        <div class="kpi-row">
          <div class="kpi"><div class="kpi-val c-amb">&gt;90% 自写代码</div><div class="kpi-lbl">S-1 披露人均日贡献超 2024 年 45×</div></div>
          <div class="kpi"><div class="kpi-val c-amb">~2× 能力加速</div><div class="kpi-lbl">METR 独立审计 AECI 进度翻倍</div></div>
        </div>
        <div class="sec-blk">
          <div class="sec-t t-anth">核心 RSI 路线与内部落地</div>
          <div class="sec-p">• <b>“Claude 写 Claude”</b>：Claude Code 约 90% 代码自写（Boris Cherny），单工程师并行编排 3–8 个 Agent、日产 20–30 PR。<br>• <b>S-1 路演（2026.11 IPO）</b>：将“每代 Claude 加速下一代研发”列为核心护城河，同时逼近 RSP 研发加速阈值。</div>
        </div>
        <div class="sec-blk">
          <div class="sec-t t-anth">高管表态与治理博弈</div>
          <div class="sec-p">• <b>Dario Amodei</b> 提议 60–90 天法定“RSI 限速等待期”；Jack Clark 估 2028 前 RSI 概率 60%。<br>• <b>清醒自省</b>：《When AI Builds Itself》指出仍缺高层科研判断力（Judgment），且外泄代码引技术债质疑。</div>
        </div>
        <div class="level-bar lb-anth"><span>实测自主等级</span><span>L2+ → 早期 L3（最激进工程自举）</span></div>
      </div>
    </div>

    <!-- Amazon AWS -->
    <div class="card">
      <div class="card-head h-aws">
        <span class="co-name">Amazon (AWS)</span>
        <span class="co-tag">云闭环 × 芯片实用派</span>
      </div>
      <div class="card-body">
        <div class="kpi-row">
          <div class="kpi"><div class="kpi-val c-teal">+66% 准确率</div><div class="kpi-lbl">Bedrock RFT (GRPO) 托管平均增益</div></div>
          <div class="kpi"><div class="kpi-val c-teal">6人×76天</div><div class="kpi-lbl">Kiro 重构原本 40人×1年 核心引擎</div></div>
        </div>
        <div class="sec-blk">
          <div class="sec-t t-aws">核心 RSI 路线与企业底座</div>
          <div class="sec-p">• <b>自治工程闭环</b>：Kiro / Security / DevOps 三大 Frontier Agents（跨日自治并从 PR 反馈自学习）；全 Agent 编写 AWS Emulator。<br>• <b>托管参数闭环</b>：Bedrock RFT（Lambda 奖励 + GRPO）、SageMaker Serverless RLVR、HyperPod 零检查点训练与 Nova Forge。</div>
        </div>
        <div class="sec-blk">
          <div class="sec-t t-aws">财报路演第一性原理铁证</div>
          <div class="sec-p">• <b>Andy Jassy（2026 Q3 财报，$220B CapEx）</b>：Graviton/Trainium 订单均暴增 &gt;20×，直言“<b>后训练、RL 与 Agent 工具调用主要跑在 CPU 上</b>”。<br>• <b>AWS Greenlight</b>：外置自动推理确定性规则围栏；关停 KiroRank 纠偏指标崇拜。</div>
        </div>
        <div class="level-bar lb-aws"><span>实测自主等级</span><span>L2–L3 云托管基础设施化</span></div>
      </div>
    </div>

    <!-- Microsoft -->
    <div class="card">
      <div class="card-head h-msft">
        <span class="co-name">Microsoft</span>
        <span class="co-tag">算力房东 × 人本解耦派</span>
      </div>
      <div class="card-body">
        <div class="kpi-row">
          <div class="kpi"><div class="kpi-val c-grn">+14.6 pts</div><div class="kpi-lbl">Agent Lightning v1.0 SWE-bench 提分</div></div>
          <div class="kpi"><div class="kpi-val c-grn">$170B CapEx</div><div class="kpi-lbl">Azure 增 48% · 持股 OpenAI/Anthropic</div></div>
        </div>
        <div class="sec-blk">
          <div class="sec-t t-msft">核心 RSI 路线与科研工具链</div>
          <div class="sec-p">• <b>MSRA Agent Lightning v1.0（3,500 行）</b>：首创 Harnessed Agentic RL，经 LLM Proxy 解耦任意 Agent 脚手架与 veRL/K8s，不改业务代码即可接通权重自进化（6K 样本 Qwen3.5-9B 41.8%→56.4%）。<br>• <b>Build/Ignite 2026</b>：7 款低价 MAI 模型 + Microsoft IQ 组织记忆层 + Agent 365 治理。</div>
        </div>
        <div class="sec-blk">
          <div class="sec-t t-msft">高管社媒与人本治理立场</div>
          <div class="sec-p">• <b>Mustafa Suleyman</b>（2026.11）：承认模型已全面参与改进下一代、直言对 RSI“非常紧张”，推“人本超智能”并反对模型拟人化。<br>• <b>Satya Nadella（X, 2026.09）</b>：反对少数实验室垄断安全评估，呼吁多方嵌入式审计与 2027 立法。</div>
        </div>
        <div class="level-bar lb-msft"><span>实测自主等级</span><span>L2 企业平台 + L3 开源解耦 RL 引擎</span></div>
      </div>
    </div>
  </div>

  <div class="bottom-panel">
    <div class="panel-box">
      <div class="panel-title">对照坐标：垂直系统自改进派（Google DeepMind &amp; Meta）与行业分工格局 <span class="pill">六大巨头全图谱</span></div>
      <div class="ref-grid">
        <div class="ref-item">
          <b>Google DeepMind（全栈算力+科学发现闭环）：</b>依靠 TPU 超算 + <b>AlphaEvolve</b> 直接演化 Borg 调度（+0.7% 算力回收）、FlashAttention XLA（+32.5%）与芯片电路，走“强可验证物理/数学目标”最高 ROI 路线。
        </div>
        <div class="ref-item">
          <b>Meta（异构算子演化 + L5 元智能体双轨）：</b>生产侧以 <b>KernelEvolve（ISCA'26）</b> 跨 H100/MI350/MTIA 自动化算子调优（Andromeda &gt;+60%），研究侧以 <b>HyperAgents（2026.03）</b> 率先探索跨任意域的元修改体自演化。
        </div>
      </div>
    </div>
    <div class="panel-box">
      <div class="panel-title">祛魅总结：2026 科技巨头 RSI 落地的三条铁律 <span class="pill">宣传 vs. 现实</span></div>
      <ul class="insight-list">
        <li><b>铁律 1（未至全无人 L4/L5）：</b>即便 90%+ 代码由 AI 生成，人类仍牢牢掌握“提出高价值研究假设、定义评估锚点与架构兜底”，盲目脱人已触发 51% 察觉盲区与技术债反弹。</li>
        <li><b>铁律 2（商业模式决定 RSI 形态）：</b>前沿模型实验室押注“内部研发加速复利”，云巨头押注“把 RLVR/RFT、CPU 沙箱与外置确定性安全围栏卖成标准化云底座”。</li>
        <li><b>铁律 3（体系结构反哺印证）：</b>Andy Jassy“RL 与 Agent 工具主要跑在 CPU”、$170B–$220B CapEx 竞赛与开源 3,500 行 K8s RL 框架，全面印证本综述第四/五章算力判断。</li>
      </ul>
    </div>
  </div>

  <div class="footer">
    <span>信源锚定：OpenAI Blog &amp; arXiv:2606.26959 · Anthropic S-1 Filing &amp; METR Report (2026.11) · Amazon Q3 2026 Earnings &amp; AWS re:Invent 2025/26 · Microsoft Research &amp; Build/Ignite 2026</span>
    <span>RSI Academic Survey (2026) · Figure 9</span>
  </div>
</body>
</html>
"""

def main():
    tmp_html = pathlib.Path("/tmp/fig9.html")
    tmp_raw = pathlib.Path("/tmp/fig9_raw.png")
    tmp_html.write_text(HTML, encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1420, "height": 900}, device_scale_factor=2)
        page.goto(f"file://{tmp_html}")
        page.wait_for_timeout(300)
        h = page.evaluate("document.body.scrollHeight")
        page.set_viewport_size({"width": 1420, "height": h})
        page.screenshot(path=str(tmp_raw), full_page=True)
        browser.close()
    # Optimize losslessly via 256-color palette to keep crisp text & small DOCX footprint (~160 KB)
    img = Image.open(tmp_raw).convert("RGB")
    if img.width > 1800:
        img = img.resize((1800, int(img.height * 1800 / img.width)), Image.Resampling.LANCZOS)
    q = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q.save(OUT_PATH, format="PNG", optimize=True)
    print(f"Rendered {OUT_PATH}: {img.width}x{img.height}, {OUT_PATH.stat().st_size // 1024} KB")

if __name__ == "__main__":
    main()
