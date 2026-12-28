import os
from playwright.sync_api import sync_playwright

OUT_DIR = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "survey" / "figures")
os.makedirs(OUT_DIR, exist_ok=True)

FIG4_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page { margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: "Noto Sans CJK SC", "PingFang SC", "Microsoft YaHei", "Roboto", sans-serif;
  background: #ffffff;
  color: #1f2937;
  -webkit-font-smoothing: antialiased;
}
.canvas {
  width: 1140px;
  padding: 26px 30px 22px 30px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
}
.fig-title {
  font-size: 18.5px;
  font-weight: 700;
  color: #1e2761;
  margin-bottom: 4px;
}
.fig-sub {
  font-size: 12px;
  color: #64748b;
  margin-bottom: 16px;
}
.grid-main {
  display: grid;
  grid-template-columns: 1.08fr 1.02fr;
  gap: 18px;
  align-items: stretch;
}
.panel {
  border: 1.5px solid #cbd5e1;
  border-radius: 10px;
  padding: 14px 15px;
  background: #f8fafc;
}
.panel-hdr {
  font-size: 13.5px;
  font-weight: 700;
  color: #1e2761;
  margin-bottom: 11px;
  padding-bottom: 6px;
  border-bottom: 2px solid #1e2761;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.badge {
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 99px;
  background: #e0e7ff;
  color: #1e2761;
  font-weight: 600;
}
.p-card {
  border-radius: 8px;
  padding: 10px 12px;
  margin-bottom: 9px;
  border-left: 4.5px solid;
  background: #ffffff;
  border-top: 1px solid #e2e8f0;
  border-right: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
}
.p-card:last-child { margin-bottom: 0; }
.pc-trn { border-left-color: #475569; }
.pc-inf { border-left-color: #0284c7; }
.pc-rsi { border-left-color: #7c3aed; background: #faf5ff; border-color: #c4b5fd; border-left-width: 4.5px; }
.pc-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}
.pc-title { font-size: 12.5px; font-weight: 700; color: #0f172a; }
.pc-tag {
  font-size: 9.8px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 4px;
}
.pc-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 5px 10px;
  font-size: 10.2px;
  line-height: 1.38;
  color: #334155;
}
.pc-grid b { color: #0f172a; }
.shift-arrow {
  text-align: center;
  font-size: 11px;
  font-weight: 700;
  color: #1d4ed8;
  margin: -3px 0 6px 0;
}
.dir-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
}
.dir-card {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  padding: 8px 10px;
  display: flex;
  gap: 10px;
  align-items: flex-start;
}
.dir-num {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  color: #ffffff;
  font-size: 11.5px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 1px;
}
.dir-body { flex: 1; }
.dir-t { font-size: 11.5px; font-weight: 700; color: #0f172a; margin-bottom: 2px; }
.dir-d { font-size: 10px; color: #475569; line-height: 1.35; }
.dir-p { font-size: 9.8px; color: #1d4ed8; font-weight: 600; margin-top: 2px; }
.fig-footer {
  margin-top: 13px;
  font-size: 10.5px;
  color: #64748b;
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #e2e8f0;
  padding-top: 8px;
}
</style></head><body>
<div class="canvas" id="root">
  <div class="fig-title">图 4：从传统大模型训练、传统推理到 RSI 闭环演化的计算范式跃迁与六大系统研究方向</div>
  <div class="fig-sub">Computing Paradigm Evolution (Pre-training → Serving → Closed-Loop RSI) &amp; Taxonomy of Emerging Systems Research Directions (2024–2026)</div>
  <div class="grid-main">
    <!-- Left: 3 Paradigms -->
    <div class="panel">
      <div class="panel-hdr"><span>A. 三代 AI 计算范式的系统抽象演进</span><span class="badge">控制流 · 权重语义 · 优化目标</span></div>

      <div class="p-card pc-trn">
        <div class="pc-top">
          <span class="pc-title">范式 I：传统大模型训练（Pre-training / 离线 SFT）</span>
          <span class="pc-tag" style="background:#e2e8f0;color:#334155;">静态开环 · 密集批处理</span>
        </div>
        <div class="pc-grid">
          <div><b>计算图：</b>静态确定性 Tensor DAG，序列定长打包</div>
          <div><b>权重语义：</b>批内独占同步写（Write-Only Step）</div>
          <div><b>集群形态：</b>均质 GPU 阵列 + 静态 3D/4D/5D 并行</div>
          <div><b>核心目标：</b>最大化 MFU / 有效算力利用率</div>
        </div>
      </div>

      <div class="shift-arrow">▼ 从“离线吞吐优先”转向“在线低延迟、读只读、前缀复用”</div>

      <div class="p-card pc-inf">
        <div class="pc-top">
          <span class="pc-title">范式 II：传统大模型推理服务（含生产级 Coding Agent）</span>
          <span class="pc-tag" style="background:#e0f2fe;color:#0369a1;">无状态单向 · 前向低延迟</span>
        </div>
        <div class="pc-grid">
          <div><b>计算图：</b>请求级自回归前向流 + 外置工具调用等待</div>
          <div><b>权重语义：</b>全局只读冻结（Read-Only Immutable）</div>
          <div><b>集群形态：</b>PD 分离 + Prefix KV 缓存 + 轻量 CPU 沙箱</div>
          <div><b>核心目标：</b>SLO 约束下最优 TTFT / TPOT / Token 成本</div>
        </div>
      </div>

      <div class="shift-arrow">▼ 打破“训推割裂”，引入有界陈旧度并发读写、长尾树搜索与强验证闭环</div>

      <div class="p-card pc-rsi">
        <div class="pc-top">
          <span class="pc-title">范式 III：递归自我改进（RSI）闭环演化计算</span>
          <span class="pc-tag" style="background:#ede9fe;color:#5b21b6;">动态闭环 · 多态异构流</span>
        </div>
        <div class="pc-grid">
          <div><b>计算图：</b>数据依赖随机树搜索 + 多轮交互 + 双层元环路</div>
          <div><b>权重语义：</b>多版本并发读写（Bounded Staleness + 热重排）</div>
          <div><b>集群形态：</b>超节点 Trainer/Rollout + 百万 CPU 沙箱 + GPU 沙箱</div>
          <div><b>核心目标：</b>有效演化通量 ΔCapability / (GPU·h + CPU·h)</div>
        </div>
      </div>
    </div>

    <!-- Right: 6 Systems Research Directions -->
    <div class="panel">
      <div class="panel-hdr"><span>B. RSI 六大计算系统前沿研究方向（2024–2026）</span><span class="badge">OSDI / NSDI / EuroSys / FAST / NeurIPS</span></div>
      <div class="dir-grid">
        <div class="dir-card">
          <div class="dir-num" style="background:#1e2761;">1</div>
          <div class="dir-body">
            <div class="dir-t">训推共置/解耦、异步流式流水与动态 GPU 重配</div>
            <div class="dir-d">突破同步栅栏气泡，基于就绪度与演化长度漂移在 Rollout/Trainer 间弹性重分配算力。</div>
            <div class="dir-p">代表：HybridFlow (EuroSys'25), StreamRL, AReaL (NeurIPS'25), TideRL, VenusRL</div>
          </div>
        </div>
        <div class="dir-card">
          <div class="dir-num" style="background:#0f5b78;">2</div>
          <div class="dir-body">
            <div class="dir-t">长尾 Rollout 气泡治理、主动部分采样与推测加速</div>
            <div class="dir-d">解决“1% 最慢轨迹决定整批 Makespan”难题，引入部分中断续跑、尾部打包与解耦推测。</div>
            <div class="dir-p">代表：APRIL (2025), RollPacker, ReclaimRL (2026), SpecActor, Rollout Survey (2026)</div>
          </div>
        </div>
        <div class="dir-card">
          <div class="dir-num" style="background:#6d28d9;">3</div>
          <div class="dir-body">
            <div class="dir-t">跨引擎异构权重传输（Weight Refit）与每步零开销快照</div>
            <div class="dir-d">消除 MoE 权重同步高达 27% 的 GPU 停顿，实现拓扑感知 RDMA 直写与梯度多播影子快照。</div>
            <div class="dir-p">代表：WeightBridge (2026), TensorHub (2026), Checkmate (USENIX NSDI'26)</div>
          </div>
        </div>
        <div class="dir-card">
          <div class="dir-num" style="background:#b45309;">4</div>
          <div class="dir-body">
            <div class="dir-t">Rollout–Training 数值一致性与系统-算法契约保障</div>
            <div class="dir-d">消除训推异构内核/量化导致的 Log-Prob 漂移，保障离策略重要采样稳定与批次确定性。</div>
            <div class="dir-p">代表：Rollout–Training Consistency (arXiv:2609.25463), veRL Rollout Correction</div>
          </div>
        </div>
        <div class="dir-card">
          <div class="dir-num" style="background:#047857;">5</div>
          <div class="dir-body">
            <div class="dir-t">百万级有状态微虚拟机沙箱与解耦式奖励/验证服务</div>
            <div class="dir-d">破解 250TB+ 沙箱内存墙（CoW 页共享降本 89%）与批级约束奖励服务、GPU-in-Sandbox 编排。</div>
            <div class="dir-p">代表：DistRS (NSDI'26), VenusRL CoW, ARL-Tangram, ETH Sandbox (arXiv:2612.11230)</div>
          </div>
        </div>
        <div class="dir-card">
          <div class="dir-num" style="background:#be123c;">6</div>
          <div class="dir-body">
            <div class="dir-t">程序感知 Agentic KV 缓存与超节点内存语义统一互联</div>
            <div class="dir-d">面向多轮工具等待的 TTL/DAG 缓存调度，以及基于 UB/NVLink 内存语义的 PDC 对等池化。</div>
            <div class="dir-p">代表：Mooncake (FAST'25 Best), Autellix, Continuum, CloudMatrix384, AIV Layer-First KV</div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="fig-footer">
    <span>核心洞见：RSI 不是“训练 + 推理”的简单拼接，而是催生了一类以“多版本并发读写、异构四池流式耦合与验证驱动演化通量”为特征的新型计算系统范式。</span>
    <span>RSI Academic Survey (2026) · Figure 4</span>
  </div>
</div></body></html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=2)
    page.set_content(FIG4_HTML, wait_until="load")
    out_path = os.path.join(OUT_DIR, "fig4_paradigm_shift.png")
    page.locator("#root").screenshot(path=out_path)
    print("Saved:", out_path)
    browser.close()
