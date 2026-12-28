import os
from playwright.sync_api import sync_playwright

OUT_DIR = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "survey" / "figures")
os.makedirs(OUT_DIR, exist_ok=True)

FIG6_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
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
  padding: 24px 28px 20px 28px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
}
.fig-title {
  font-size: 18px;
  font-weight: 700;
  color: #1e2761;
  margin-bottom: 3px;
}
.fig-sub {
  font-size: 11.6px;
  color: #64748b;
  margin-bottom: 14px;
}
.cmp-grid {
  display: grid;
  grid-template-columns: 0.88fr 1.32fr;
  gap: 16px;
  align-items: stretch;
}
.col {
  border-radius: 10px;
  padding: 13px 14px;
  border: 1.5px solid;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.col-left { background: #fafafa; border-color: #94a3b8; }
.col-right { background: #f4f7ff; border-color: #1e2761; }
.col-hdr {
  font-size: 13.5px;
  font-weight: 700;
  padding-bottom: 6px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.col-left .col-hdr { color: #334155; border-bottom: 2px solid #64748b; }
.col-right .col-hdr { color: #1e2761; border-bottom: 2px solid #1e2761; }
.badge { font-size: 9.8px; padding: 2px 7px; border-radius: 99px; font-weight: 600; }
.box {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  padding: 8px 10px;
}
.box b { display: block; font-size: 11.2px; color: #0f172a; margin-bottom: 3px; }
.box span { display: block; font-size: 9.8px; color: #475569; line-height: 1.36; }
.pain-box {
  background: #fef2f2;
  border: 1px solid #fca5a5;
  border-left: 4px solid #dc2626;
  border-radius: 6px;
  padding: 8px 10px;
}
.pain-box b { display: block; font-size: 11px; color: #991b1b; margin-bottom: 3px; }
.pain-box ul { padding-left: 15px; font-size: 9.7px; color: #7f1d1d; line-height: 1.42; }
.pain-box li { margin-bottom: 2px; }
.arrow-dn { text-align: center; font-size: 10.5px; font-weight: 700; color: #475569; margin: -3px 0; }
.arrow-blue { text-align: center; font-size: 10.5px; font-weight: 700; color: #1d4ed8; margin: -3px 0; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.blue-team { background: #eff6ff; border: 1.2px solid #3b82f6; border-radius: 7px; padding: 8px 9px; }
.red-team  { background: #fff1f2; border: 1.2px solid #f43f5e; border-radius: 7px; padding: 8px 9px; }
.blue-team b { color: #1d4ed8; font-size: 11px; display: block; margin-bottom: 2px; }
.red-team b  { color: #be123c; font-size: 11px; display: block; margin-bottom: 2px; }
.blue-team span, .red-team span { font-size: 9.6px; color: #334155; line-height: 1.33; display: block; }
.funnel4 {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 6px;
}
.f-item {
  background: #ffffff;
  border: 1.2px solid;
  border-radius: 6px;
  padding: 7px 7px;
}
.f-item .ft { font-size: 10.2px; font-weight: 700; margin-bottom: 2px; }
.f-item .fd { font-size: 9.2px; color: #334155; line-height: 1.3; }
.sys-strip {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 7px;
}
.s-card {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-top: 3px solid;
  border-radius: 6px;
  padding: 6px 8px;
}
.s-card b { font-size: 10.2px; color: #0f172a; display: block; margin-bottom: 2px; }
.s-card span { font-size: 9.3px; color: #475569; line-height: 1.3; display: block; }
.fig-footer {
  margin-top: 12px;
  font-size: 10px;
  color: #64748b;
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #e2e8f0;
  padding-top: 7px;
}
</style></head><body>
<div class="canvas" id="root">
  <div class="fig-title">图 6：GPU MoE + KV Cache 推理流量调度系统研发范式对比：Hermes 交互式 Agent vs. 并发安全 RSI 闭环</div>
  <div class="fig-sub">Paradigm Comparison: Human-in-the-Loop Agent (Hermes) vs. Red-Blue Co-Evolutionary &amp; Concurrency-Verified RSI for GPU Traffic Scheduling</div>
  <div class="cmp-grid">
    <!-- Left: Hermes Agent Paradigm -->
    <div class="col col-left">
      <div class="col-hdr"><span>A. 传统 Agent AI 模式（如 Hermes 交互）</span><span class="badge" style="background:#e2e8f0;color:#334155;">单线串行 · 文本记忆</span></div>
      <div class="box">
        <b>1. 人类主导线性迭代环（小时/天级周期）</b>
        <span>人写自然语言设计文档 → Hermes 生成 CUDA/Triton/路由代码 → 调用本地测试脚本 → 人看日志再提修改要求（每日仅迭代 10–20 轮）。</span>
      </div>
      <div class="arrow-dn">▼ 经验仅沉淀为 FTS5 自然语言 SKILL.md，无形式化不变量</div>
      <div class="box">
        <b>2. 常规低并发单测环境（单机开发卡）</b>
        <span>固定 Shape、低并发功能验证；缺少跨机 MoE（DeepEP/NVSHMEM）与 KV（NIXL/Mooncake）双流量高压争抢，也无硬件 PMU 闭环反馈。</span>
      </div>
      <div class="arrow-dn">▼ 面临四大结构性失效</div>
      <div class="pain-box">
        <b>为何 GPU 并发 Kernel 优化不佳且并发 Bug 反复残留？</b>
        <ul>
          <li><b>非凸空间局部震荡：</b>SM 分区、Stream 优先级、Warp 同步与 RDMA 队列高度耦合，单线修补易“改 A 坏 B”。</li>
          <li><b>Heisenbug 逃逸：</b>未加 <code>__threadfence_system()</code> / <code>cp.async</code> 屏障错配 / IBGDA 乱序在低并发下不复现，高并发必崩。</li>
          <li><b>硬件指标盲区：</b>文本日志无法量化 Warp Stall、Register Spill、NVLink/PCIe 拥塞，Agent 只能靠“猜”调参。</li>
          <li><b>物理流量互踩：</b>KB 级超低延迟 MoE All-to-All 与 MB 级 KV 迁移争抢同一 HBM/PCIe/NIC 队列引发队头阻塞。</li>
        </ul>
      </div>
    </div>

    <!-- Right: RSI Transformed Architecture -->
    <div class="col col-right">
      <div class="col-hdr"><span>B. RSI 改造后的并发安全演化架构（ShinkaEvolve + RQGM + KernelEvolve）</span><span class="badge" style="background:#dbeafe;color:#1e40af;">红蓝对抗 · 硬件闭环</span></div>

      <div class="box" style="border-color:#1e2761;background:#eef2ff;">
        <b>① 形式化契约层（Spec &amp; Invariant Contract）</b>
        <span>将自然语言设计文档升级为机器可检契约：TLA+ 协议状态机 + PTX 内存可见性规则 + EVOLVE-BLOCK 边界 + 多目标帕累托 SLO（Goodput, P99 TTFT/TPOT, 0 Race）。</span>
      </div>

      <div class="two-col">
        <div class="blue-team">
          <b>② 蓝军演化归档（Scheduler &amp; Kernel）</b>
          <span>多岛屿演化 MoE/KV 流量切片调度（类 TENT NVLink/RDMA 分流）、CUDA Green Contexts SM 切分、Warp Specialization 双缓冲通信重叠 Kernel。</span>
        </div>
        <div class="red-team">
          <b>③ 红军对抗归档（RQGM Chaos Fuzzer）</b>
          <span>同步演化极端并发冲突生成器：突发 64K KV 迁移 + 热点专家倾斜 MoE + 随机 Stream 抢占与乱序延迟注入，专攻死锁与竞态。</span>
        </div>
      </div>

      <div class="arrow-blue">▼ 四级刚性并发验证漏斗（先“并发消毒”，再“真机压测”，微秒级硬件遥测直连元草稿本）</div>

      <div class="funnel4">
        <div class="f-item" style="border-color:#64748b;">
          <div class="ft" style="color:#334155;">S0 形式化/静态门禁</div>
          <div class="fd">TLA+ 协议防死锁校验 + PTX/IR 内存屏障与异步拷贝配对扫描。</div>
        </div>
        <div class="f-item" style="border-color:#dc2626;background:#fef2f2;">
          <div class="ft" style="color:#b91c1c;">S1 并发消毒域</div>
          <div class="fd">强制 compute-sanitizer (racecheck / synccheck / memcheck) 零竞态准入。</div>
        </div>
        <div class="f-item" style="border-color:#7c3aed;background:#faf5ff;">
          <div class="ft" style="color:#6d28d9;">S2 双流量超节点压测</div>
          <div class="fd">裸金属同构集群灌入 MoE+KV 红军流量，采集 NCU PMU &amp; NIC 计数器。</div>
        </div>
        <div class="f-item" style="border-color:#047857;background:#ecfdf5;">
          <div class="ft" style="color:#065f46;">S3 长稳回归 &amp; 蒸馏</div>
          <div class="fd">盲测 Trace 长稳验证入库；慢环 veRL 将修复轨迹蒸馏进专属模型权重。</div>
        </div>
      </div>

      <div class="sys-strip">
        <div class="s-card" style="border-top-color:#dc2626;">
          <b>计算系统变化 1：独立消毒池</b>
          <span>Sanitizer 带来 10–50× 慢化，需专设 MIG/小卡高并发“消毒算力池”。</span>
        </div>
        <div class="s-card" style="border-top-color:#7c3aed;">
          <b>计算系统变化 2：硬件自愈域</b>
          <span>非法内核高频触发 GPU Hang/Xid，需带外 GPU Reset + QP 强制回收。</span>
        </div>
        <div class="s-card" style="border-top-color:#0f5b78;">
          <b>计算系统变化 3：物理切片暴露</b>
          <span>权重常驻热切 + Green Contexts SM 隔离 + 网络 VL/QoS 硬件通道解耦。</span>
        </div>
      </div>
    </div>
  </div>
  <div class="fig-footer">
    <span>注：综合 Hermes Agent (Nous Research, 2026)、TENT (arXiv:2604.00368)、ShinkaEvolve、RQGM 与 Meta KernelEvolve 架构推演。</span>
    <span>RSI Academic Survey (2026) · Figure 6</span>
  </div>
</div></body></html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=2)
    page.set_content(FIG6_HTML, wait_until="load")
    out_path = os.path.join(OUT_DIR, "fig6_hermes_vs_rsi_moe_kv.png")
    page.locator("#root").screenshot(path=out_path)
    print("Saved:", out_path)
    browser.close()
