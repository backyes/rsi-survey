import os
from playwright.sync_api import sync_playwright

OUT_DIR = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "survey" / "figures")
os.makedirs(OUT_DIR, exist_ok=True)

FIG5_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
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
  font-size: 11.8px;
  color: #64748b;
  margin-bottom: 14px;
}
.main-grid {
  display: grid;
  grid-template-columns: 1.38fr 0.82fr;
  gap: 16px;
  align-items: stretch;
}
.plane-stack {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.plane {
  border-radius: 8px;
  padding: 10px 12px;
  border: 1.5px solid;
}
.p-ctrl { background: #f8fafc; border-color: #1e2761; }
.p-mut  { background: #eff6ff; border-color: #2563eb; }
.p-eval { background: #faf5ff; border-color: #7c3aed; }
.plane-hdr {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 7px;
  font-size: 12px;
  font-weight: 700;
}
.p-ctrl .plane-hdr { color: #1e2761; }
.p-mut .plane-hdr  { color: #1d4ed8; }
.p-eval .plane-hdr { color: #6d28d9; }
.ptag {
  font-size: 9.5px;
  padding: 2px 7px;
  border-radius: 99px;
  font-weight: 600;
}
.row3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.row2 {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 8px;
}
.box {
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 7px 8px;
}
.box b {
  display: block;
  font-size: 11px;
  color: #0f172a;
  margin-bottom: 2px;
}
.box span {
  display: block;
  font-size: 9.8px;
  color: #475569;
  line-height: 1.32;
}
.flow-bar {
  text-align: center;
  font-size: 10px;
  font-weight: 700;
  color: #1e40af;
  margin: -3px 0;
}
.funnel {
  display: grid;
  grid-template-columns: 0.85fr 0.95fr 1.35fr;
  gap: 8px;
  align-items: stretch;
}
.f-stage {
  border-radius: 6px;
  padding: 8px 9px;
  border: 1px solid;
  background: #ffffff;
}
.f-l0 { border-color: #94a3b8; }
.f-l1 { border-color: #d97706; background: #fffbeb; }
.f-l2 { border-color: #7c3aed; background: #f5f3ff; border-width: 1.5px; }
.f-stage .ft { font-size: 11px; font-weight: 700; margin-bottom: 3px; }
.f-stage .fd { font-size: 9.6px; color: #334155; line-height: 1.34; }
.f-stage .fk {
  margin-top: 4px;
  font-size: 9.3px;
  font-weight: 700;
  padding: 2px 5px;
  border-radius: 4px;
  display: inline-block;
}
.side-col {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.side-card {
  border: 1.5px solid #cbd5e1;
  border-radius: 8px;
  padding: 10px 12px;
  background: #f8fafc;
  flex: 1;
}
.side-hdr {
  font-size: 12px;
  font-weight: 700;
  color: #1e2761;
  padding-bottom: 5px;
  margin-bottom: 8px;
  border-bottom: 2px solid #1e2761;
}
.st-item {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-left: 3.5px solid;
  border-radius: 5px;
  padding: 6px 8px;
  margin-bottom: 6px;
}
.st-item:last-child { margin-bottom: 0; }
.st-item b { font-size: 10.6px; color: #0f172a; display: block; margin-bottom: 1px; }
.st-item span { font-size: 9.6px; color: #475569; line-height: 1.32; display: block; }
.bn-pill {
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 5px;
  padding: 5px 8px;
  margin-bottom: 5px;
  font-size: 9.7px;
  color: #991b1b;
  line-height: 1.32;
}
.bn-pill:last-child { margin-bottom: 0; }
.bn-pill b { color: #7f1d1d; }
.fig-footer {
  margin-top: 12px;
  font-size: 10.2px;
  color: #64748b;
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #e2e8f0;
  padding-top: 7px;
}
</style></head><body>
<div class="canvas" id="root">
  <div class="fig-title">图 5：基于 ShinkaEvolve / AlphaEvolve 优化分布式 MoE 推理系统的软件架构、漏斗数据流与存储视图</div>
  <div class="fig-sub">Production RSI System Dissection: Evolving Distributed MoE Inference (PD Disaggregation + WideEP + FlashAttention/Triton Kernels)</div>
  <div class="main-grid">
    <!-- Left: 3 Software & Execution Planes -->
    <div class="plane-stack">
      <div class="plane p-ctrl">
        <div class="plane-hdr">
          <span>① 控制与演化状态面（Evolution Control Plane · CPU 集群）</span>
          <span class="ptag" style="background:#e0e7ff;color:#1e2761;">谱系管理 · Bandit 策略自改</span>
        </div>
        <div class="row3">
          <div class="box">
            <b>多岛屿归档库 (Island Archive)</b>
            <span>MAP-Elites 子种群、帕累托前沿维护、步石 (Stepping-Stone) 父代与跨岛启发采样</span>
          </div>
          <div class="box">
            <b>在线元草稿本 (Meta-Scratchpad)</b>
            <span>聚合历史硬件 Profiling 诊断规律（L2 命中/EP 长尾），动态注入下一轮变异上下文</span>
          </div>
          <div class="box">
            <b>Bandit 多模型路由器</b>
            <span>依据历史 Fitness 增益动态调节快模型（广度）与强推理模型（深度）调用配比</span>
          </div>
        </div>
      </div>

      <div class="flow-bar">▼ KB 级上下文与硬件摘要流入（Prompt Assembly） &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ▲ 结构化多维适应度与硬件诊断回流（Archive Commit）</div>

      <div class="plane p-mut">
        <div class="plane-hdr">
          <span>② 变异与新颖性过滤面（Mutation &amp; Novelty Gate · 元推理 AI 池）</span>
          <span class="ptag" style="background:#dbeafe;color:#1e40af;">时间占比 ~5–10%</span>
        </div>
        <div class="row2">
          <div class="box">
            <b>三类代码变异算子（Protected by EVOLVE-BLOCK）</b>
            <span>1) SEARCH/REPLACE 精准 Diff 补丁；2) 可变块全重写；3) 跨岛 Crossover 杂交（靶向 PD 路由、EP 通信重叠、Triton/CUDA Kernel）</span>
          </div>
          <div class="box">
            <b>新颖性拒绝采样（Novelty Rejection Sampling）</b>
            <span>代码 Embedding 向量余弦查重（η=0.95）+ LLM 语义判重，前置拦截等价平庸变体，避免浪费昂贵多机压测</span>
          </div>
        </div>
      </div>

      <div class="flow-bar">▼ 仅高新颖性代码补丁进入三级验证漏斗（KB 代码触发 TB 级分布式集群运行）</div>

      <div class="plane p-eval">
        <div class="plane-hdr">
          <span>③ 级联评估与嵌套式分布式压测面（Cascade Evaluator · 权限严格隔离）</span>
          <span class="ptag" style="background:#ede9fe;color:#5b21b6;">时间占比 80–90%+（核心算力大头）</span>
        </div>
        <div class="funnel">
          <div class="f-stage f-l0">
            <div class="ft" style="color:#334155;">L0 静态门禁 &amp; JIT 编译</div>
            <div class="fd">多核 CPU 校验不可变区、AST 检查、nvcc/Triton 编译；失败则触发短程 Reflexion 语法修复。</div>
            <div class="fk" style="background:#f1f5f9;color:#475569;">ms–s 级 · 淘汰 ~40%</div>
          </div>
          <div class="f-stage f-l1">
            <div class="ft" style="color:#b45309;">L1 单机精度 &amp; 微基准</div>
            <div class="fd">小规模 GPU 校验数值等价性（max_abs_err ≤ 1e-3）与单算子延迟门限，过滤漂移/退化代码。</div>
            <div class="fk" style="background:#fef3c7;color:#92400e;">s–10s 级 · 淘汰 ~35%</div>
          </div>
          <div class="f-stage f-l2">
            <div class="ft" style="color:#6d28d9;">L2 嵌套式多机生产压测（Cluster-in-Sandbox）</div>
            <div class="fd">在同构 8–64 卡/超节点拉起被测 vLLM/SGLang 集群（PD 分离 + WideEP），回放真实盲测 Trace，采集 Goodput、P99 TTFT/TPOT 及 Nsight/NCCL 硬件计数器。</div>
            <div class="fk" style="background:#ede9fe;color:#5b21b6;">分钟级 · 仅 Top 5–15% 晋级前沿</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Right: 4-Layer Storage + Top Bottlenecks -->
    <div class="side-col">
      <div class="side-card">
        <div class="side-hdr">四层多态核心存储栈（Core Storage Tiers）</div>
        <div class="st-item" style="border-left-color:#1e2761;">
          <b>1. 演化谱系与向量归档库（MB–GB · ACID）</b>
          <span>存源码、岛屿 DAG 谱系、代码 Embedding 索引与 Meta-Scratchpad，支持可审计回滚。</span>
        </div>
        <div class="st-item" style="border-left-color:#0f5b78;">
          <b>2. 编译产物与 CoW 镜像缓存（内容寻址）</b>
          <span>缓存高频重编译的 .so/PTX/CUBIN 与容器 CoW 根文件系统，削减 L0/L1 磁盘 I/O。</span>
        </div>
        <div class="st-item" style="border-left-color:#d97706;">
          <b>3. 超大只读权重与盲测 Trace 池（数百 GB–TB）</b>
          <span>被测 MoE 权重（671B–2.8T）与真实请求 Trace；须借宿主机共享内存/UB 域常驻防冷重载。</span>
        </div>
        <div class="st-item" style="border-left-color:#7c3aed;">
          <b>4. 硬件 Profiling 遥测与取证日志（TB 级追加写）</b>
          <span>Nsight/NCCL 原始事件流与数值 Diff 证据链；热盘实时摘要压缩，冷盘持久化审计。</span>
        </div>
      </div>

      <div class="side-card" style="background:#fffafa;border-color:#fca5a5;">
        <div class="side-hdr" style="color:#991b1b;border-bottom-color:#dc2626;">生产落地关键瓶颈摘要（Top Bottlenecks）</div>
        <div class="bn-pill"><b>① 权重重载墙：</b>改 20 行代码重启 64 卡加载 1TB 权重，冷启动占单轮 50–70% 时间。</div>
        <div class="bn-pill"><b>② 压测噪声墙：</b>跨机抖动/温控致 ±3–5% 噪声，淹没 2% 真实优化增益。</div>
        <div class="bn-pill"><b>③ 隔离-剖析悖论：</b>虚拟化屏蔽 PMU，裸机非法内核又易致 GPU Hang/NCCL 死锁。</div>
        <div class="bn-pill"><b>④ 静态模型断层：</b>纯代码演化冻结 LLM 权重，接入 RLVR 又撞上跨池 Weight Refit。</div>
      </div>
    </div>
  </div>
  <div class="fig-footer">
    <span>注：参考 ShinkaEvolve (ICLR 2026)、AlphaEvolve (FlashAttention +32.5%)、Meta KernelEvolve (Andromeda 推理吞吐 +60%) 与 AdaEvolve (2026) 生产实践综合抽象。</span>
    <span>RSI Academic Survey (2026) · Figure 5</span>
  </div>
</div></body></html>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=2)
    page.set_content(FIG5_HTML, wait_until="load")
    out_path = os.path.join(OUT_DIR, "fig5_shinkaevolve_inference_rsi.png")
    page.locator("#root").screenshot(path=out_path)
    print("Saved:", out_path)
    browser.close()
