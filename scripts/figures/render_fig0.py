#!/usr/bin/env python3
"""Render Figure 0: Meta KernelEvolve (ISCA 2026) Software Architecture, 6-Step Compute Flow & Real Production Case."""

import os
import pathlib
from playwright.sync_api import sync_playwright

SURVEY_DIR = pathlib.Path(__file__).resolve().parents[2] / "survey"
FIG_DIR = SURVEY_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
OUT_PNG = FIG_DIR / "fig0_kernelevolve_anatomy.png"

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

  .section-box {
    border-radius: 10px;
    padding: 12px 15px;
    margin-bottom: 12px;
  }
  .sec-a { background: #F8FAFC; border: 1.5px solid #1E40AF; }
  .sec-b { background: #EFF6FF; border: 1.5px solid #0F5B78; }
  .sec-c { background: #F0FDF4; border: 1.5px solid #15803D; }

  .sec-head {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 9px;
  }
  .sec-title { font-size: 13.5px; font-weight: 700; color: #1E2761; }
  .sec-b .sec-title { color: #0F5B78; }
  .sec-c .sec-title { color: #14532D; }
  .badge {
    font-size: 10.5px; font-weight: 600; padding: 2px 9px; border-radius: 12px;
    background: #DBEAFE; color: #1E3A8A;
  }
  .sec-b .badge { background: #CFFAFE; color: #155E75; }
  .sec-c .badge { background: #DCFCE7; color: #166534; }

  .arch-grid {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;
  }
  .acard {
    background: #FFFFFF; border: 1px solid #CBD5E1; border-top: 3.5px solid #1E40AF;
    border-radius: 7px; padding: 9px 11px;
  }
  .acard.a2 { border-top-color: #0F5B78; }
  .acard.a3 { border-top-color: #6D28D9; }
  .acard.a4 { border-top-color: #B45309; }
  .acard-t { font-size: 12px; font-weight: 700; color: #111827; margin-bottom: 4px; }
  .acard-d { font-size: 10.7px; line-height: 1.45; color: #374151; }
  .tag-row { margin-top: 5px; display: flex; flex-wrap: wrap; gap: 4px; }
  .mini-tag {
    font-size: 9.5px; font-weight: 600; padding: 1px 6px; border-radius: 4px;
    background: #F1F5F9; color: #334155; border: 1px solid #E2E8F0;
  }

  .flow-row {
    display: flex; align-items: stretch; justify-content: space-between; gap: 6px;
  }
  .fstep {
    flex: 1; background: #FFFFFF; border: 1px solid #93C5FD; border-radius: 7px;
    padding: 7px 9px;
  }
  .fstep .fn { font-size: 11.2px; font-weight: 700; color: #0F5B78; margin-bottom: 2px; }
  .fstep .fd { font-size: 10.2px; line-height: 1.38; color: #374151; }
  .fstep .fp { font-size: 9.3px; font-weight: 600; color: #6B7280; margin-top: 3px; }
  .farrow { display: flex; align-items: center; font-size: 14px; font-weight: 700; color: #0F5B78; }

  .case-grid {
    display: grid; grid-template-columns: 1.25fr 1fr 0.95fr; gap: 11px;
  }
  .ccard {
    background: #FFFFFF; border: 1px solid #BBF7D0; border-radius: 7px;
    padding: 9px 12px;
  }
  .ccard-t { font-size: 11.8px; font-weight: 700; color: #14532D; margin-bottom: 6px; }
  .bar-row { margin-bottom: 6px; }
  .bar-lbl { display: flex; justify-content: space-between; font-size: 10.3px; color: #374151; margin-bottom: 2px; }
  .bar-track { height: 13px; background: #E5E7EB; border-radius: 4px; overflow: hidden; }
  .bar-fill { height: 100%; border-radius: 4px; }
  .b-base { width: 100%; background: #94A3B8; }
  .b-human { width: 70.4%; background: #F59E0B; }
  .b-rsi { width: 43.4%; background: #15803D; }

  .kv-list { list-style: none; font-size: 10.5px; line-height: 1.48; color: #374151; }
  .kv-list li { margin-bottom: 3px; }
  .kv-list b { color: #111827; }

  .kpi-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
  .kpi {
    background: #F0FDF4; border: 1px solid #86EFAC; border-radius: 6px;
    padding: 6px 8px; text-align: center;
  }
  .kpi-v { font-size: 15px; font-weight: 700; color: #15803D; }
  .kpi-l { font-size: 9.8px; color: #374151; margin-top: 1px; }

  .footer {
    margin-top: 4px; display: flex; justify-content: space-between;
    font-size: 10.3px; color: #6B7280; border-top: 1px solid #E5E7EB; padding-top: 6px;
  }
</style>
</head>
<body>
  <div class="header">
    <div class="title">图 0：真实生产级 RSI 框架全景解剖——Meta KernelEvolve（ISCA 2026）软件架构、六步计算流与算子加速实证</div>
    <div class="subtitle">Opening Real-World RSI Case Study: Graph-Search State Machine, Agentic Retrieval, FaaS Hardware Evaluation &amp; H100/MTIA Production Speedups (arXiv:2512.23236)</div>
  </div>

  <div class="section-box sec-a">
    <div class="sec-head">
      <div class="sec-title">A. 四大核心软件子系统（长周期演化引擎，而非一次性交互编码助手）</div>
      <div class="badge">ISCA 2026 · Meta AI Infrastructure 生产部署</div>
    </div>
    <div class="arch-grid">
      <div class="acard">
        <div class="acard-t">① 图搜索自改进状态机</div>
        <div class="acard-d">将算子优化建模为有向搜索图（节点=完整 Kernel 产物，边=代码变换）；先无记忆 Draft 广度探索，再基于祖先剖析反馈做 Tree-Expansion 精炼。</div>
        <div class="tag-row"><span class="mini-tag">Selection Policy</span><span class="mini-tag">Fitness &amp; Stop</span></div>
      </div>
      <div class="acard a2">
        <div class="acard-t">② 双子智能体代理检索</div>
        <div class="acard-d"><b>Context Memory</b> 管两级存储（元数据谱系 + 对象库源码/overview.md）诊断瓶颈；<b>Deep Search</b> 据此检索三级持久化知识库（constraints / guidance / hardware）。</div>
        <div class="tag-row"><span class="mini-tag">防套壳红线</span><span class="mini-tag">MTIA 私有手册注入</span></div>
      </div>
      <div class="acard a3">
        <div class="acard-t">③ 动态提示与通用算子</div>
        <div class="acard-d">摒弃固定模板，按每轮瓶颈动态合成 Prompt；统一 Universal Operator 通过 read/write/replace/lint 多步生成带 @triton.autotune 的双实现代码。</div>
        <div class="tag-row"><span class="mini-tag">Claude 4.5 / GPT-5</span><span class="mini-tag">Meta CWM</span></div>
      </div>
      <div class="acard a4">
        <div class="acard-t">④ FaaS 解耦硬件解释器</div>
        <div class="acard-d">经 Meta FaaS 将 CPU 侧代码生成与远端 GPU/MTIA 评估池解耦（防生成等待空占算力，支撑高并发宽搜索），自动运行正确性校验与跨栈硬件剖析。</div>
        <div class="tag-row"><span class="mini-tag">TritonBench</span><span class="mini-tag">NCU / Proton / MTIA Insight</span></div>
      </div>
    </div>
  </div>

  <div class="section-box sec-b">
    <div class="sec-head">
      <div class="sec-title">B. 端到端六步闭环计算流（CPU 侧推理编排 ↔ FaaS 远端异构真机评估 ↔ 跨会话双速自改进）</div>
      <div class="badge">单算子调优周期：数周人工 → 数小时自动</div>
    </div>
    <div class="flow-row">
      <div class="fstep">
        <div class="fn">Step 1 节点选择</div>
        <div class="fd">状态机从搜索图选取高潜力祖先节点（兼顾探索与利用）。</div>
        <div class="fp">算力域：CPU 控制面</div>
      </div>
      <div class="farrow">→</div>
      <div class="fstep">
        <div class="fn">Step 2 瓶颈归因</div>
        <div class="fd">Context Memory 分析祖先代码、报错与 NCU/MTIA 剖析指标。</div>
        <div class="fp">存储：Metadata + Object</div>
      </div>
      <div class="farrow">→</div>
      <div class="fstep">
        <div class="fn">Step 3 定向检索</div>
        <div class="fd">Deep Search 以诊断指令为条件检索约束、优化模式与硬件手册。</div>
        <div class="fp">载体：分级持久化 KB</div>
      </div>
      <div class="farrow">→</div>
      <div class="fstep">
        <div class="fn">Step 4 合成与 Lint</div>
        <div class="fd">LLM 驱动 Universal Operator 多步修改并生成 PyTorch+Triton 双实现。</div>
        <div class="fp">算力域：LLM API / CWM</div>
      </div>
      <div class="farrow">→</div>
      <div class="fstep">
        <div class="fn">Step 5 FaaS 真机评估</div>
        <div class="fd">远端 H100/MI350/MTIA 解释器跑数值等价校验、测速与多栈剖析。</div>
        <div class="fp">算力域：远端异构加速器池</div>
      </div>
      <div class="farrow">→</div>
      <div class="fstep">
        <div class="fn">Step 6 归档与自改进</div>
        <div class="fd">新节点与 overview.md 入库；高价值模式回写 KB 并沉淀后训练轨迹。</div>
        <div class="fp">闭环：知识积累 + 权重蒸馏</div>
      </div>
    </div>
  </div>

  <div class="section-box sec-c">
    <div class="sec-head">
      <div class="sec-title">C. 真实生产算子改进实证（Meta 推荐与大模型集群，ISCA 2026 公开实测数据）</div>
      <div class="badge">跨 NVIDIA H100 / AMD MI350 / Meta MTIA v2i &amp; v3</div>
    </div>
    <div class="case-grid">
      <div class="ccard">
        <div class="ccard-t">主案例：H100 Convolutional-Transformer（FP16: 2048×96×96×200）</div>
        <div class="bar-row">
          <div class="bar-lbl"><span>PyTorch 基线 (torch.nn.functional.conv1d)</span><b>0.34243 ms (1.00×)</b></div>
          <div class="bar-track"><div class="bar-fill b-base"></div></div>
        </div>
        <div class="bar-row">
          <div class="bar-lbl"><span>人类专家优化方案 (Optimized conv2d workaround)</span><b>0.24106 ms (1.42×)</b></div>
          <div class="bar-track"><div class="bar-fill b-human"></div></div>
        </div>
        <div class="bar-row">
          <div class="bar-lbl"><span>KernelEvolve 自动演化融合 Triton Kernel</span><b>0.14864 ms (2.30× / 1.62×)</b></div>
          <div class="bar-track"><div class="bar-fill b-rsi"></div></div>
        </div>
        <div style="font-size:10px;color:#374151;margin-top:4px;line-height:1.4;">
          <b>核心突破：</b>非盲调分块，而是经剖析闭环发现算子融合，彻底消除多余的 Layout-Conversion 内核与全局显存往返。
        </div>
      </div>
      <div class="ccard">
        <div class="ccard-t">跨算子与自研专有芯片（MTIA）零语料知识注入</div>
        <ul class="kv-list">
          <li>• <b>WuKong 因子分解机</b>：消除中间张量写回 HBM，实测提速 <b>3.6×–3.9×</b>。</li>
          <li>• <b>InterFormer PFFN</b>：单 Pass 融合链全程驻留片上 SRAM，提速 <b>1.2×–2.6×</b>。</li>
          <li>• <b>MTIA 私有芯片适配</b>：预训练语料缺失 MTIA 手册，靠 KB 注入自动调用 <code>tl.extra.libdevice</code> SFU 查找表与 <code>cb_multiplier / use_dual_core</code>（核 A 跑 DMA、核 B 跑向量），实现 <b>MapIdTransform 4.07×</b>、<b>MergeBucketizedDenseTransform 9.25×</b>（MTIA v3 达 <b>4.71×</b>）。</li>
        </ul>
      </div>
      <div class="ccard">
        <div class="ccard-t">规模化生产验证与端到端业务收益</div>
        <div class="kpi-grid">
          <div class="kpi"><div class="kpi-v">100%</div><div class="kpi-l">KernelBench 250 题<br>三级难度全通过</div></div>
          <div class="kpi"><div class="kpi-v">480 / 480</div><div class="kpi-l">160 ATen × 3 平台<br>100% 数值正确</div></div>
          <div class="kpi"><div class="kpi-v">&gt;60%</div><div class="kpi-l">Andromeda 广告模型<br>NVIDIA GPU 推理吞吐</div></div>
          <div class="kpi"><div class="kpi-v">1.25–17×</div><div class="kpi-l">生产算子加速比<br>(MTIA 训练吞吐 &gt;25%)</div></div>
        </div>
      </div>
    </div>
  </div>

  <div class="footer">
    <div>数据来源：Meta AI Infrastructure Team, KernelEvolve (ACM/IEEE ISCA 2026, DOI: 10.1109/ISCA66397.2026.00063 / arXiv:2512.23236) [40]。</div>
    <div>RSI Academic Survey (2026) · Figure 0</div>
  </div>
</body>
</html>
"""

html_path = SURVEY_DIR / "_fig0_tmp.html"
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
