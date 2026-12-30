#!/usr/bin/env python3
"""Render Figure 12: Meta PyTorch KernelAgent Source-Code Architecture & Deep Contrast vs. Meta KernelEvolve."""

import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

OUT_PATH = pathlib.Path("/home/antigravity/backyes/rsi-survey/survey/figures/fig12_kernelagent_vs_kernelevolve.png")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1440px;
    background: #FFFFFF;
    font-family: "Noto Sans CJK SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
    color: #1E293B;
    padding: 20px 26px 18px 26px;
  }
  .header {
    display: flex; justify-content: space-between; align-items: flex-end;
    border-bottom: 2.5px solid #1E2761; padding-bottom: 9px; margin-bottom: 13px;
  }
  .title { font-size: 19.6px; font-weight: 800; color: #1E2761; letter-spacing: 0.2px; }
  .subtitle { font-size: 11.4px; color: #64748B; margin-top: 3px; }
  .badge-top {
    background: #0F5B78; color: #FFFFFF; font-size: 10.4px; font-weight: 700;
    padding: 5px 12px; border-radius: 999px; white-space: nowrap;
  }

  /* Upper Architecture Section: 3-column KernelAgent full stack */
  .ka-wrap {
    background: #F8FAFC;
    border: 1.5px solid #94A3B8;
    border-radius: 10px;
    padding: 11px 13px 12px 13px;
    margin-bottom: 13px;
  }
  .sec-bar {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 9px;
  }
  .sec-title { font-size: 12.6px; font-weight: 800; color: #1E2761; display: flex; align-items: center; gap: 8px; }
  .pill { background: #1E40AF; color: #FFF; font-size: 9.6px; font-weight: 700; padding: 2px 8px; border-radius: 4px; }
  .pill.teal { background: #0F766E; }
  .pill.purple { background: #6D28D9; }
  .pill.amber { background: #B45309; }
  .stat-line { font-size: 10.2px; color: #475569; font-weight: 600; }

  .ka-grid {
    display: grid;
    grid-template-columns: 330px 1fr 330px;
    gap: 11px;
  }
  .mod-box {
    border-radius: 9px;
    padding: 10px 11px;
    display: flex; flex-direction: column; gap: 6px;
  }
  .mod-fuser { background: #EFF6FF; border: 1.5px solid #2563EB; }
  .mod-opt   { background: #F0FDFA; border: 1.5px solid #0F766E; }
  .mod-oink  { background: #FAF5FF; border: 1.5px solid #7C3AED; }

  .mod-hdr {
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid rgba(15,23,42,0.10); padding-bottom: 5px;
  }
  .mod-hdr h3 { font-size: 11.8px; font-weight: 800; }
  .mod-fuser .mod-hdr h3 { color: #1E3A8A; }
  .mod-opt   .mod-hdr h3 { color: #115E59; }
  .mod-oink  .mod-hdr h3 { color: #5B21B6; }
  .loc-tag { font-size: 9.2px; font-weight: 700; color: #FFF; padding: 2px 6px; border-radius: 999px; }
  .mod-fuser .loc-tag { background: #2563EB; }
  .mod-opt   .loc-tag { background: #0F766E; }
  .mod-oink  .loc-tag { background: #7C3AED; }

  .step-card {
    background: #FFFFFF; border: 1px solid #CBD5E1; border-left: 3px solid #2563EB;
    border-radius: 6px; padding: 6px 8px;
  }
  .mod-opt .step-card { border-left-color: #0F766E; border-color: #99F6E4; }
  .mod-oink .step-card { border-left-color: #7C3AED; border-color: #DDD6FE; }
  .step-card h4 { font-size: 10.1px; font-weight: 800; color: #0F172A; margin-bottom: 2px; }
  .step-card p { font-size: 9.2px; color: #334155; line-height: 1.35; }

  .opt-inner-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 7px;
  }
  .opt-wide { grid-column: 1 / -1; background: #115E59; color: #FFF; border-radius: 7px; padding: 7px 9px; }
  .opt-wide h4 { font-size: 10.2px; font-weight: 800; color: #5EEAD4; margin-bottom: 2px; }
  .opt-wide p { font-size: 9.2px; color: #ECFEFF; line-height: 1.35; }

  .oink-bench {
    background: #5B21B6; color: #FFF; border-radius: 7px; padding: 7px 9px; margin-top: auto;
  }
  .oink-bench h4 { font-size: 10.1px; font-weight: 800; color: #DDD6FE; margin-bottom: 2px; }
  .oink-bench p { font-size: 9.1px; color: #F5F3FF; line-height: 1.36; }

  /* Lower Comparison Matrix: KernelAgent vs KernelEvolve (8 Dimensions) */
  .cmp-wrap {
    background: #FFFFFF;
    border: 1.6px solid #1E2761;
    border-radius: 10px;
    padding: 10px 13px 11px 13px;
  }
  .cmp-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 9.5px;
    margin-top: 4px;
  }
  .cmp-table th {
    background: #1E2761; color: #FFFFFF; font-weight: 700; text-align: left;
    padding: 6px 8px; border: 1px solid #CBD5E1; font-size: 9.8px;
  }
  .cmp-table th.col-ka { background: #0F766E; }
  .cmp-table th.col-ke { background: #1E3A8A; }
  .cmp-table th.col-verdict { background: #B45309; }
  .cmp-table td {
    padding: 5.5px 8px; border: 1px solid #CBD5E1; vertical-align: top; line-height: 1.36;
  }
  .cmp-table tr:nth-child(even) td { background: #F8FAFC; }
  .dim-cell { font-weight: 800; color: #1E2761; width: 13.5%; }
  .ka-cell  { width: 32%; color: #0F172A; }
  .ke-cell  { width: 32%; color: #0F172A; }
  .vd-cell  { width: 22.5%; color: #7C2D12; font-weight: 600; background: #FFFBEB !important; }
  .mono { font-family: "DejaVu Sans Mono", monospace; font-size: 8.8px; background: rgba(15,23,42,0.06); padding: 0.5px 3.5px; border-radius: 3px; }

  /* Bottom Triad Bar */
  .triad {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 10px;
  }
  .tri-card {
    border-radius: 7px; padding: 7px 10px; font-size: 9.3px; line-height: 1.36;
  }
  .tri-ka   { background: #F0FDFA; border: 1.2px solid #0F766E; }
  .tri-ke   { background: #EFF6FF; border: 1.2px solid #1E40AF; }
  .tri-cann { background: #FEF2F2; border: 1.2px solid #B91C1C; }
  .tri-card strong { display: block; font-size: 10.1px; margin-bottom: 2px; }
  .tri-ka strong { color: #115E59; }
  .tri-ke strong { color: #1E3A8A; }
  .tri-cann strong { color: #991B1B; }

  .footer {
    margin-top: 8px; font-size: 9.4px; color: #64748B;
    display: flex; justify-content: space-between;
  }
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">图 12：Meta PyTorch 开源 KernelAgent 源码全栈架构解构及与 Meta 内部 KernelEvolve 本质对比</div>
      <div class="subtitle">基于 github.com/meta-pytorch/KernelAgent（Apache-2.0 · 44.9K LOC · 663★）源码审计 × Meta KernelEvolve（ISCA 2026 [40]）七维架构代差全景</div>
    </div>
    <div class="badge-top">同门双生解剖 · 开源 Deep Agent vs. 工业 RSI</div>
  </div>

  <!-- Upper: KernelAgent 4-Subsystem Architecture -->
  <div class="ka-wrap">
    <div class="sec-bar">
      <div class="sec-title"><span class="pill teal">开源代码全景剖析</span> Meta PyTorch KernelAgent 四大子系统与双闭环执行流水线 [123–125]</div>
      <div class="stat-line">663 Stars · 112 Forks · 149 Py 文件 · 44,942 LOC · 250/250 KernelBench 100% 正确 · 1.56× torch.compile · 89% H100 Roofline</div>
    </div>
    <div class="ka-grid">
      <!-- Subsystem 1: Fuser -->
      <div class="mod-box mod-fuser">
        <div class="mod-hdr">
          <h3>一、Fuser 整模型代码拆解层</h3>
          <span class="loc-tag">4,483 LOC</span>
        </div>
        <div class="step-card">
          <h4>1. AST 静态路由（<span class="mono">auto_agent.py</span>）</h4>
          <p>解析 PyTorch AST（Attention/转置卷积/长算子链/控制流），在直连单核路径与全 Fuser 管线间自动路由，配 <span class="mono">.fuse/router_cache.json</span> 与失败回退。</p>
        </div>
        <div class="step-card">
          <h4>2. 代码到代码子图隔离与去重</h4>
          <p>保留 Python 原生语义（<span class="mono">if/else/while</span>、动态形状），<span class="mono">subgraph_extractor.py</span> 生成带形状/权重契约的 <span class="mono">subgraphs.json</span>，<span class="mono">dedup.py</span> 按签名合并重复子图。</p>
        </div>
        <div class="step-card">
          <h4>3. 并行派发与端到端重组校验</h4>
          <p><span class="mono">dispatch_kernel_agent.py</span> 并发生成各子核（Early-Win 4 路抢先成功即取消同侪），<span class="mono">compose_end_to_end.py</span> 重组整模块前向并子进程验证 PASS。</p>
        </div>
      </div>

      <!-- Subsystem 2+3: triton_kernel_agent + kernel_perf_agent -->
      <div class="mod-box mod-opt">
        <div class="mod-hdr">
          <h3>二、硬件引导六角色优化闭环（triton_kernel_agent + kernel_perf_agent）</h3>
          <span class="loc-tag">12,661 LOC</span>
        </div>
        <div class="opt-inner-grid">
          <div class="step-card">
            <h4>① NCU 剖析与 Roofline 早停</h4>
            <p><span class="mono">ncu_profiler.py</span> + <span class="mono">ncu_roofline.py</span> 采集 DRAM/L2/Warp Stall 与 Compute/Memory SOL，达 <strong>≥95% SOL</strong> 或连续收敛即停（配 300s 超时/900s 信号量）。</p>
          </div>
          <div class="step-card">
            <h4>② 瓶颈诊断 + 三级 Embedding RAG</h4>
            <p><span class="mono">BottleneckAnalyzer</span> 产出结构化病灶；<span class="mono">RAGPrescriber</span> 检索精简 3 层知识库（6 篇文档：TMA/Persistence/PID Swizzle + 7 样例代码）。</p>
          </div>
          <div class="step-card">
            <h4>③ 编排器与 Reflexion 共享工作记忆</h4>
            <p><span class="mono">optimization_orchestrator.py</span>（1,277 L）驱动每轮 <span class="mono">reflexion_prompt.j2</span> 反思成败原因，广播至下一轮全员并持久化至加锁单文件 <span class="mono">JSONProgramDatabase</span>。</p>
          </div>
          <div class="step-card">
            <h4>④ 串行锁评测 + PlatformRegistry</h4>
            <p><span class="mono">BenchmarkLockManager</span> 互斥保护 <span class="mono">triton.testing.do_bench</span>（25 warmup/100 repeat）；平台抽象层当前仅完整实现 <span class="mono">nvidia.py</span>（XPU 仅生成）。</p>
          </div>
          <div class="opt-wide">
            <h4>★ 核心算法亮点：四维扇出并行 Beam Search（90 Workers/轮）× 归一化 PTX 编译指纹去重（ptx_fingerprint.py）</h4>
            <p>按 <span class="mono">P × M × K × C</span> 展开（如 <span class="mono">beam_search_diverse_concentrated.yaml</span>：2 头部父代 × 3 瓶颈 × 3 异构 LLM [Claude/GPT/Gemini] × 5 采样 = 90 并行进程）；候选核经剥离调试头并稠密重编号 <span class="mono">%rd/%rs/%fd/%r/%f/%p</span> 寄存器后计算 PTX 哈希，精准折叠等价内核保留最快代表。</p>
          </div>
        </div>
      </div>

      <!-- Subsystem 4: Oink -->
      <div class="mod-box mod-oink">
        <div class="mod-hdr">
          <h3>三、Oink：Blackwell CuTeDSL 交付</h3>
          <span class="loc-tag">19,781 LOC</span>
        </div>
        <div class="step-card">
          <h4>1. 突破 Triton 天花板的 CuTeDSL 子包</h4>
          <p>面向 NVIDIA Blackwell SM100/SM103（GB200/GB300），直接采用 <span class="mono">nvidia-cutlass-dsl</span> 交付 <span class="mono">rmsnorm</span>、<span class="mono">fused_add_rms_norm</span>、<span class="mono">layernorm</span>、<span class="mono">softmax</span> 与 <span class="mono">cross_entropy</span>。</p>
        </div>
        <div class="step-card">
          <h4>2. vLLM 插件与 ATen 透明劫持</h4>
          <p>提供 <span class="mono">VLLM_USE_OINK_RMSNORM=1</span> 通用插件与 <span class="mono">aten_override.py</span>（<span class="mono">register_all_kernels</span>），兼容 <span class="mono">torch.compile</span> 与 CUDA Graph 生产推理。</p>
        </div>
        <div class="oink-bench">
          <h4>GB300 SM103 实测（7.140 TB/s 屋顶线）</h4>
          <p>覆盖 Quack / DeepSeek-V3 / DeepSeek-V4-Flash 形状，相对 Dao-AILab Quack 均加速：RMSNorm <strong>1.02×–1.10×</strong> · LayerNorm <strong>1.24×</strong> · CrossEntropy <strong>1.64×</strong> · Softmax <strong>1.67×</strong>。</p>
        </div>
      </div>
    </div>
  </div>

  <!-- Lower: 7-Dimension Deep Comparison Matrix -->
  <div class="cmp-wrap">
    <div class="sec-bar" style="margin-bottom: 5px;">
      <div class="sec-title"><span class="pill amber">同门双生核心差异</span> Meta KernelAgent（开源）vs. Meta KernelEvolve（ISCA 2026 内部生产）七维本质对照</div>
      <div class="stat-line">二者同属 Meta，却分别面向“PyTorch 开源开发者单机确定性提效”与“日均数百万亿次异构集群 RSI 基础设施”</div>
    </div>
    <table class="cmp-table">
      <thead>
        <tr>
          <th>对比维度</th>
          <th class="col-ka">Meta PyTorch KernelAgent（开源 Apache-2.0 [123–125]）</th>
          <th class="col-ke">Meta KernelEvolve（ISCA 2026 内部生产 [40]）</th>
          <th class="col-verdict">核心架构取舍与本质差异</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="dim-cell">1. 定位与优化粒度</td>
          <td class="ka-cell">面向开源 PyTorch/vLLM 推理前向与 KernelBench；<strong>自带 Fuser 整模型代码到代码拆解与端到端组合</strong>，保留动态控制流。</td>
          <td class="ke-cell">面向 Meta 广告/推荐（HSTU/WuKong/Andromeda）200+ 长尾算子与 MTIA 上线阻塞；聚焦<strong>单算子</strong>（整图另由 ModelBlaster [70] 承接）。</td>
          <td class="vd-cell">KernelAgent 胜在整模块前端拆解与开源即用；KernelEvolve 胜在长尾非规则产线算子与新芯片使能。</td>
        </tr>
        <tr>
          <td class="dim-cell">2. Agent 编排哲学</td>
          <td class="ka-cell"><strong>显式多角色确定性流水线（Deep Agents）</strong>：Profiler → Diagnose → RAG Prescriber → Orchestrator → Manager → Benchmark，配 6 套固定 Jinja 模板。</td>
          <td class="ke-cell"><strong>主动废除多算子静态模板</strong>（引 Toledo et al.），统一为单一上下文感知 <strong>Universal Operator</strong>，凭 20 步文件/Lint 工具链统筹精修与提速。</td>
          <td class="vd-cell">最尖锐的设计分歧：“结构化确定性分工防 LLM 犯错” vs. “废除模板解放跨问题耦合认知”。</td>
        </tr>
        <tr>
          <td class="dim-cell">3. 搜索与去重机理</td>
          <td class="ka-cell">生成期 Early-Win 抢先停；优化期 <strong>4 维并行 Beam Search（最高 90 Workers/轮）+ 归一化 PTX 编译指纹去重</strong>（集中深挖头部父代）。</td>
          <td class="ke-cell"><strong>两阶段图/树搜索 (F, π_sel, O, τ)</strong>：0–10 步无记忆 Draft → 10–50 步祖先反馈 Tree Expansion（Greedy/MCTS/演化），目前仍偏串行。</td>
          <td class="vd-cell">KernelAgent 单轮并发宽度与 PTX 硬件等价去重更优；KernelEvolve 树回溯深度与跨分支谱系更强。</td>
        </tr>
        <tr>
          <td class="dim-cell">4. 性能剖析与早停</td>
          <td class="ka-cell">直接调用外部 <strong>NVIDIA Nsight Compute (NCU)</strong>，以 <strong>≥95% SOL</strong> 早停；剖析耗时重（KernelBrain [126] 实证多保真粗筛可省 48% 耗时并再提 1.4×）。</td>
          <td class="ke-cell">因实测 NCU/NVBit 插桩破坏 Hopper TMA 异步重叠，自研 TTGIR 级零扰动 <strong>Triton MPP</strong>，并为 MTIA 暴露 <span class="mono">asm["cpp"]+replay_cpp()</span>。</td>
          <td class="vd-cell">公开工具复用 vs. 编译器底层零扰动自研——决定高异步 Hopper/Blackwell 架构下的剖析保真度。</td>
        </tr>
        <tr>
          <td class="dim-cell">5. 知识库与持久化</td>
          <td class="ka-cell">精简 3 层 <strong>Embedding RAG</strong>（6 篇 TMA/Swizzle 文档 + 7 样例）；单机加锁 <strong>JSONProgramDatabase</strong> + 轮内 <strong>Reflexion</strong> 反思（限单次运行目录）。</td>
          <td class="ke-cell"><strong>Context Memory → Deep Search</strong> 沿 <span class="mono">index.md</span> 渐进检索 <strong>100+ 私有硬件手册</strong>（含 TLX/MTIA）；<strong>五列 SQL 关系表 + Object Store</strong> 跨会话热启动与原子续跑。</td>
          <td class="vd-cell">单会话局部工作记忆 vs. 跨会话分布式谱系资产沉淀——决定是否形成跨项目知识复利。</td>
        </tr>
        <tr>
          <td class="dim-cell">6. 硬件与算力调度</td>
          <td class="ka-cell">单机多卡 <span class="mono">mp.Process</span> + 互斥 Benchmark 锁；优化后端目前仅 <strong>NVIDIA</strong> 完整实现（Intel XPU 仅生成），但 <strong>Oink</strong> 直达 Blackwell <strong>CuTeDSL</strong>。</td>
          <td class="ke-cell">跨 <strong>NVIDIA A100/H100 + AMD MI300/MI350 + 自研 MTIA v3</strong> 三厂商，经内部 <strong>GPU/MTIA 扩展 FaaS（Thrift+fbpkg）</strong> 彻底解耦 LLM 与真机池。</td>
          <td class="vd-cell">KernelEvolve 赢在多厂商集群 FaaS 弹性与零语料新芯片适配；KernelAgent 借 Oink 率先突破 Triton 达 CuTeDSL。</td>
        </tr>
        <tr>
          <td class="dim-cell">7. 实证与 RSI 层级</td>
          <td class="ka-cell">KernelBench 250/250 100% 正确；L1 100 题 1.56× <span class="mono">torch.compile</span>（89% H100 SOL）；GB300 Oink 最高 1.67× Quack。定位：<strong>L1.5–L2 开源多代理优化器</strong>。</td>
          <td class="ke-cell">480 算子-平台 100% 正确；Andromeda >+60%、Conv1D MTIA v3 4.71×、Batch Event Truncate 14.5×。定位：<strong>L2+ 工业异构持久化 RSI 引擎</strong>。</td>
          <td class="vd-cell">从“单次任务确定性提速工具”迈向“跨硬件、跨会话持续演进的企业级算子基础设施”。</td>
        </tr>
      </tbody>
    </table>

    <!-- Bottom 3-Way Ecosystem Positioning -->
    <div class="triad">
      <div class="tri-card tri-ka">
        <strong>① Meta KernelAgent（PyTorch 开源开发者首选）</strong>
        适合单机 NVIDIA / Blackwell 团队快速上手：复用 <span class="mono">Fuser</span> 整模块拆解、90-Worker PTX 去重 Beam Search 与 <span class="mono">Oink</span> CuTeDSL vLLM 插件。
      </div>
      <div class="tri-card tri-ke">
        <strong>② Meta KernelEvolve（超大规模异构产线标杆）</strong>
        适合拥有多代异构芯片（含自研 ASIC/NPU）与集群 FaaS 底座的大厂：借鉴无模板 Universal Operator、Triton MPP 与 SQL 跨会话热启动。
      </div>
      <div class="tri-card tri-cann">
        <strong>③ 华为 CANNBot-RSI（国产昇腾契约治理范本）</strong>
        适合强安全审计与高卡价约束团队：借鉴纯 CPU 零 NPU 锁静态门禁（<span class="mono">dsl_lint/isa_audit</span>）与双见证精炼机制（<span class="mono">refinery.md</span>）。
      </div>
    </div>
  </div>

  <div class="footer">
    <span>一手来源：github.com/meta-pytorch/KernelAgent [123] · PyTorch KernelFalcon/KernelAgent Blog [124, 125] · KernelBrain arXiv:2608.02611 [126] · Meta KernelEvolve ISCA'26 [40] · CANNBot-RSI [92]</span>
    <span>14_RSI_Academic_Survey_2026 · Fig. 12</span>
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
