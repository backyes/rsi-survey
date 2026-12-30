#!/usr/bin/env python3
"""Render Figure 11: From Single-Operator KernelEvolve to Multi-Node CommEvolve Architecture."""

import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

OUT_PATH = pathlib.Path("/home/antigravity/backyes/rsi-survey/survey/figures/fig11_commevolve_architecture.png")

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
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2.5px solid #1E2761;
    padding-bottom: 9px;
    margin-bottom: 13px;
  }
  .title { font-size: 20px; font-weight: 800; color: #1E2761; letter-spacing: 0.2px; }
  .subtitle { font-size: 11.6px; color: #64748B; margin-top: 3px; }
  .badge-top {
    background: #1E2761; color: #FFFFFF; font-size: 10.6px; font-weight: 700;
    padding: 5px 12px; border-radius: 999px; white-space: nowrap;
  }

  /* Top comparison strip: 6 upgrades */
  .upgrade-strip {
    background: #F8FAFC;
    border: 1.5px solid #CBD5E1;
    border-radius: 10px;
    padding: 10px 13px;
    margin-bottom: 13px;
  }
  .strip-title {
    font-size: 12.2px; font-weight: 800; color: #1E2761; margin-bottom: 8px;
    display: flex; align-items: center; gap: 8px;
  }
  .strip-pill {
    background: #0F766E; color: #FFF; font-size: 9.8px; font-weight: 700;
    padding: 2px 8px; border-radius: 4px;
  }
  .up-grid {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
  }
  .up-card {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-top: 3px solid #1E40AF;
    border-radius: 7px;
    padding: 7px 8px;
  }
  .up-card.teal { border-top-color: #0F766E; }
  .up-card.amber { border-top-color: #B45309; }
  .up-card.purple { border-top-color: #6D28D9; }
  .up-card.crimson { border-top-color: #B91C1C; }
  .up-card.emerald { border-top-color: #15803D; }
  .up-head { font-size: 10.5px; font-weight: 800; color: #0F172A; margin-bottom: 4px; }
  .up-from { font-size: 9.3px; color: #64748B; line-height: 1.32; }
  .up-arrow { font-size: 9.5px; font-weight: 800; color: #0F766E; margin: 2px 0; }
  .up-to { font-size: 9.5px; font-weight: 700; color: #1E2761; line-height: 1.34; }

  /* Main 3-column closed loop */
  .main-grid {
    display: grid;
    grid-template-columns: 340px 1fr 345px;
    gap: 12px;
    margin-bottom: 12px;
  }
  .col-box {
    border-radius: 10px;
    padding: 11px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .col-left { background: #F0FDFA; border: 1.6px solid #0F766E; }
  .col-mid  { background: #EFF6FF; border: 1.6px solid #1E40AF; }
  .col-right { background: #FEF2F2; border: 1.6px solid #B91C1C; }

  .col-hdr {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 6px; border-bottom: 1.2px solid rgba(15,23,42,0.12);
  }
  .col-title { font-size: 12.6px; font-weight: 800; }
  .col-left .col-title { color: #115E59; }
  .col-mid  .col-title { color: #1E3A8A; }
  .col-right .col-title { color: #991B1B; }
  .col-tag {
    font-size: 9.2px; font-weight: 700; padding: 2px 7px; border-radius: 999px; color: #FFF;
  }
  .col-left .col-tag { background: #0F766E; }
  .col-mid  .col-tag { background: #1E40AF; }
  .col-right .col-tag { background: #B91C1C; }

  .plane-card {
    background: #FFFFFF;
    border: 1px solid #99F6E4;
    border-left: 3.5px solid #0F766E;
    border-radius: 6px;
    padding: 6px 8px;
  }
  .plane-card h4 { font-size: 10.3px; font-weight: 800; color: #115E59; margin-bottom: 2px; }
  .plane-card p { font-size: 9.4px; color: #334155; line-height: 1.36; }

  .diag-box {
    background: #115E59;
    color: #FFFFFF;
    border-radius: 7px;
    padding: 8px 9px;
    margin-top: auto;
  }
  .diag-box h4 { font-size: 10.5px; font-weight: 800; color: #5EEAD4; margin-bottom: 3px; }
  .diag-box p { font-size: 9.4px; color: #ECFEFF; line-height: 1.38; }

  /* Center: Dual-tier + 5 axes */
  .tiers {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }
  .tier-card {
    background: #FFFFFF;
    border: 1.2px solid #93C5FD;
    border-radius: 7px;
    padding: 7px 9px;
  }
  .tier-card.slow { border-color: #C4B5FD; background: #FAF5FF; }
  .tier-hdr { font-size: 10.6px; font-weight: 800; color: #1E3A8A; margin-bottom: 3px; }
  .tier-card.slow .tier-hdr { color: #5B21B6; }
  .tier-body { font-size: 9.4px; color: #334155; line-height: 1.36; }

  .axes-hdr {
    font-size: 10.8px; font-weight: 800; color: #1E2761;
    background: #DBEAFE; padding: 4px 9px; border-radius: 5px;
    text-align: center;
  }
  .axes-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 7px;
  }
  .axis-card {
    background: #FFFFFF;
    border: 1px solid #BFDBFE;
    border-left: 3.5px solid #2563EB;
    border-radius: 6px;
    padding: 6px 8px;
  }
  .axis-card.full { grid-column: 1 / -1; border-left-color: #6D28D9; }
  .axis-card h4 { font-size: 10.2px; font-weight: 800; color: #1E2761; margin-bottom: 2px; }
  .axis-card p { font-size: 9.3px; color: #334155; line-height: 1.34; }

  /* Right column: 3-stage funnel */
  .stage-card {
    background: #FFFFFF;
    border: 1px solid #FECACA;
    border-left: 3.5px solid #DC2626;
    border-radius: 6px;
    padding: 7px 9px;
  }
  .stage-card.s0 { border-left-color: #B45309; border-color: #FDE68A; background: #FFFBEB; }
  .stage-card.s1 { border-left-color: #0F766E; border-color: #99F6E4; background: #F0FDFA; }
  .stage-card.s2 { border-left-color: #B91C1C; border-color: #FECACA; background: #FFFFFF; }
  .stage-card h4 { font-size: 10.4px; font-weight: 800; margin-bottom: 3px; }
  .stage-card.s0 h4 { color: #92400E; }
  .stage-card.s1 h4 { color: #115E59; }
  .stage-card.s2 h4 { color: #991B1B; }
  .stage-card p { font-size: 9.4px; color: #334155; line-height: 1.36; }

  .fitness-box {
    background: #7F1D1D;
    color: #FFFFFF;
    border-radius: 7px;
    padding: 7px 9px;
    margin-top: auto;
  }
  .fitness-box h4 { font-size: 10.2px; font-weight: 800; color: #FCA5A5; margin-bottom: 3px; }
  .fitness-box p { font-size: 9.2px; color: #FEF2F2; line-height: 1.35; }

  /* Bottom strip: Memory Store + Deployment */
  .bottom-grid {
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    gap: 12px;
  }
  .bot-card {
    border-radius: 9px;
    padding: 9px 12px;
  }
  .bot-mem { background: #FAF5FF; border: 1.5px solid #7C3AED; }
  .bot-dep { background: #ECFDF5; border: 1.5px solid #15803D; }
  .bot-title { font-size: 11.4px; font-weight: 800; margin-bottom: 5px; }
  .bot-mem .bot-title { color: #5B21B6; }
  .bot-dep .bot-title { color: #166534; }
  .bot-body { font-size: 9.6px; color: #334155; line-height: 1.42; }
  .mono { font-family: "DejaVu Sans Mono", monospace; font-size: 9px; background: rgba(15,23,42,0.06); padding: 1px 4px; border-radius: 3px; }
  .footer {
    margin-top: 9px;
    font-size: 9.6px;
    color: #64748B;
    display: flex;
    justify-content: space-between;
  }
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">图 11：从单卡单算子 KernelEvolve 演进至分布式通信库优化分析系统（CommEvolve）全栈架构</div>
      <div class="subtitle">覆盖六大核心架构跃迁 · 四平面全栈因果归因 · 双速分层协同演化器 · 五大通信优化维度 · 三级防死锁安全门禁（面向 NCCL / NCCLX / MSCCL++ / UCCL-EP / HCCL）</div>
    </div>
    <div class="badge-top">KernelEvolve → CommEvolve · 架构扩展推演</div>
  </div>

  <!-- Top Strip: 6 Core Upgrades -->
  <div class="upgrade-strip">
    <div class="strip-title">
      <span class="strip-pill">六大架构断层与必经改进</span>
      为什么单卡 KernelEvolve 不能直接套用到分布式集合通信库？
    </div>
    <div class="up-grid">
      <div class="up-card">
        <div class="up-head">① 执行范式与安全性</div>
        <div class="up-from">KernelEvolve：单卡纯函数，异常仅单 worker 崩溃</div>
        <div class="up-arrow">▼ 演进为</div>
        <div class="up-to">多机全局状态机：防分布式死锁、PFC 暂停风暴与浮点归约漂移</div>
      </div>
      <div class="up-card teal">
        <div class="up-head">② 搜索空间维度</div>
        <div class="up-from">KernelEvolve：单 Triton 文件内 Tiling / TMA 局部搜索</div>
        <div class="up-arrow">▼ 演进为</div>
        <div class="up-to">五维强耦合混合空间：加速单元 × 链接/QP × 聚合粒度 × 算法 × 拓扑</div>
      </div>
      <div class="up-card amber">
        <div class="up-head">③ 适应度函数设计</div>
        <div class="up-from">KernelEvolve：单一标量加速比 F(v)，易 OOD 退化</div>
        <div class="up-arrow">▼ 演进为</div>
        <div class="up-to">跨消息尺寸分段帕累托策略 + 显式扣减 SM 争抢税与背景拥塞抖动</div>
      </div>
      <div class="up-card purple">
        <div class="up-head">④ 性能剖析与归因</div>
        <div class="up-from">KernelEvolve：单卡 NCU / Triton MPP 硬件计数器</div>
        <div class="up-arrow">▼ 演进为</div>
        <div class="up-to">四平面同步遥测（Kernel/CCL/RNIC/Switch）+ LLM 根因假设引擎</div>
      </div>
      <div class="up-card emerald">
        <div class="up-head">⑤ 持久化记忆索引</div>
        <div class="up-from">KernelEvolve：五列单芯片元数据表 + 静态文档库</div>
        <div class="up-arrow">▼ 演进为</div>
        <div class="up-to">拓扑指纹 × 流量矩阵 × 根因标签三维图谱库，支持跨集群热迁移</div>
      </div>
      <div class="up-card crimson">
        <div class="up-head">⑥ 算子变异机制</div>
        <div class="up-from">KernelEvolve：单一 Universal Operator 重写单算子</div>
        <div class="up-arrow">▼ 演进为</div>
        <div class="up-to">双速协同演化器：秒级热插拔 Tuner/DSL 快环 + 分钟级设备核慢环</div>
      </div>
    </div>
  </div>

  <!-- Middle 3-Column Closed Loop -->
  <div class="main-grid">
    <!-- Left Column: Telemetry & Causal Analyzer -->
    <div class="col-box col-left">
      <div class="col-hdr">
        <div class="col-title">一、四平面遥测与因果归因分析</div>
        <div class="col-tag">CommAnalyzer</div>
      </div>
      <div class="plane-card">
        <h4>Plane 1 · GPU/NPU 内核平面</h4>
        <p>Triton MPP / CUPTI / MSPTI 采集 SM 占用率、NVLS/TMA 停顿、与重叠 GEMM 的 SM/L2 争抢税（避免侵入式插桩破坏异步流水）。</p>
      </div>
      <div class="plane-card">
        <h4>Plane 2 · 集合通信平面（零扰动）</h4>
        <p>NCCL Inspector / NIXT [120] 与 Chakra ET 连续记录各 Rank 算法带宽、长尾 Straggler 偏斜（P99/P50）与集合等待气泡。</p>
      </div>
      <div class="plane-card">
        <h4>Plane 3 · RNIC 与主机互联平面</h4>
        <p>mlx5 / rdma_stat 采集 <span class="mono">qp_cache_miss</span>、PCIe MMIO Doorbell 延迟、WQE 批大小、CNP 拥塞包与 <span class="mono">out_of_buffer</span>。</p>
      </div>
      <div class="plane-card">
        <h4>Plane 4 · 交换机与物理拓扑平面</h4>
        <p>INT 队列深度、ECN 标记率、PFC 暂停时长、ECMP 哈希流熵与物理图自动发现（NVML / ibnetdiscover / HCCL ranktable）。</p>
      </div>
      <div class="diag-box">
        <h4>LLM 跨层根因诊断子智能体（先归因、后变异）</h4>
        <p>将四平面异常相关性压缩为结构化瓶颈假设（例：<em>“非算法带宽受限，实为 64 QP/Rank 触发 RNIC SRAM 缓存抖动 + Rail-2 ECMP 碰撞”</em>），精准定向约束后续搜索空间。</p>
      </div>
    </div>

    <!-- Center Column: Dual-Loop Evolver + 5 Optimization Axes -->
    <div class="col-box col-mid">
      <div class="col-hdr">
        <div class="col-title">二、双速分层协同演化核 × 五维通信优化靶点</div>
        <div class="col-tag">Dual-Loop Evolver</div>
      </div>
      <div class="tiers">
        <div class="tier-card">
          <div class="tier-hdr">快环 · 符号策略与调度 DSL（秒级热更）</div>
          <div class="tier-body">免编译演化 NCCL/HCCL Tuner 插件、TACCL 通信草图 [116]、MSCCL++ XML/Python 调度图 [113] 及 Links/QP/Chunk/ECN 分段策略表。</div>
        </div>
        <div class="tier-card slow">
          <div class="tier-hdr">慢环 · 设备端内核与卸载合成（分钟级）</div>
          <div class="tier-body">当快环触及屋顶线天花板时，调用代码演化核生成 MSCCL++ Primitive / NCCL GIN / IBGDA / Ascend SDMA 定制核与 GEMM-Comm 融合核。</div>
        </div>
      </div>

      <div class="axes-hdr">AI 通信分析与演化引擎覆盖的五大核心效率维度（联动寻优，拒绝单维局部最优）</div>
      <div class="axes-grid">
        <div class="axis-card">
          <h4>1. 通信加速单元驾驭（Hardware Offload）</h4>
          <p>动态仲裁 SM Warp 核、交换机网内归约（NVLS/IB SHARP multimem）、零 SM 争抢 DMA/CE/SDMA [117]、设备发起 RDMA（IBGDA/GDAKI/GIN [114]）与跨厂 Host-Proxy（UCCL-EP [121] / PortChannel [113]）。</p>
        </div>
        <div class="axis-card">
          <h4>2. 通信链接与 QP 数量分析（Link / QP Scaling）</h4>
          <p>刻画 <span class="mono">nChannels</span> 与计算 SM 抢占的倒 U 曲线；建模 RNIC 片上 SRAM 仅缓存数千 QP 的硬件红线防缓存抖动 [115]；协同多 Rail NIC 条带化与 PXN 代理通道均衡。</p>
        </div>
        <div class="axis-card">
          <h4>3. 报文聚合与粒度分析（Chunk / Batching）</h4>
          <p>联合优化 <span class="mono">NCCL_BUFFSIZE</span>、切片流水粒度、协议切换门限（LL / LL128 / Simple）、Doorbell 批量敲门（NVSHMEM 32-WQE vs DeepEP 4-msg [114]）、RoCE 4KB MTU / PCIe MPS 对齐及 MoE Token 聚合。</p>
        </div>
        <div class="axis-card">
          <h4>4. 通信算法与融合演化（Algorithm Synthesis）</h4>
          <p>超越静态 Ring/Tree，演化分层混合调度（节点内 NVLS + 节点间 PAT/Swing/Bruck [118]）、非对称 MoE Dispatch-Combine 与算通 Tile 级融合（GEMM+AllGather / ReduceScatter+GEMM）。</p>
        </div>
        <div class="axis-card full">
          <h4>5. 流量拓扑与路由选择优化（Topology &amp; Routing Control）</h4>
          <p>基于实测多层级拓扑图（NVSwitch / PCIe / NUMA / Fat-Tree / Clos / 3D Torus / UB 超节点），联合调优 ECMP 碰撞规避 vs. 自适应路由（AR）/ 逐包喷射、DCQCN/ECN 门限防 PFC 死锁风暴、P2P/SHM/NET 路径仲裁，以及背景流量争用感知 [119] 与 MoE/KV-Cache QoS 流量隔离。</p>
        </div>
      </div>
    </div>

    <!-- Right Column: 3-Stage Verification Funnel -->
    <div class="col-box col-right">
      <div class="col-hdr">
        <div class="col-title">三、三级防死锁门禁与集群压测池</div>
        <div class="col-tag">Gang-Scheduled Pool</div>
      </div>
      <div class="stage-card s0">
        <h4>Stage 0 · 零锁卡静态形式化门禁（毫秒级 CPU）</h4>
        <p>对 MSCCL++/调度 IR 做 Send/Recv 依赖环路检测（防死锁）、环形缓冲 Credit 守恒校验、防偷调默认 NCCL 绕过约束及指针/对齐静态检查——零 GPU 消耗拦截 >70% 致命提案。</p>
      </div>
      <div class="stage-card s1">
        <h4>Stage 1 · 拓扑-拥塞快速仿真代理（秒级 CPU）</h4>
        <p>结合实测物理拓扑图运行扩展 LogGP + 链路竞争/QP 缓存罚项仿真器（Astra-Sim/TACCL 思路 [116]），低成本初筛千级“算法 × 聚合大小 × 路由”组合，仅放行 Top-K 进入真机。</p>
      </div>
      <div class="stage-card s2">
        <h4>Stage 2 · 多机 Gang-Scheduled 金丝雀真机池</h4>
        <p>成组调度 2–16 节点隔离压测：强制 <strong>① 重叠计算 GEMM 压力</strong>（实测 SM 税）、<strong>② 注入背景拥塞流</strong>（防洁净实验室过拟合 [119]）、<strong>③ 硬件 Watchdog + NIC/IB 自动 Reset</strong>（超时秒级止损防整群挂死）、<strong>④ 跨尺寸全谱精度校验</strong>（容忍合理归约顺序误差且严防静默数据损坏）。</p>
      </div>
      <div class="fitness-box">
        <h4>分段帕累托适应度（消除 OOD 退化）</h4>
        <p>F<sub>comm</sub> = Σ<sub>m,ξ</sub> w<sub>m,ξ</sub> [ α·(AlgoBW/Roofline) − β·(P99/P50) − γ·SM_Tax − λ·I(PFC/ECN_Storm) ]，产出“消息尺寸 × 规模 × 拥塞态”分段策略表。</p>
      </div>
    </div>
  </div>

  <!-- Bottom Row: Topology-Aware Memory Store + Hot Deployment -->
  <div class="bottom-grid">
    <div class="bot-card bot-mem">
      <div class="bot-title">四、拓扑-负载-归因三维持久化记忆库（扩展 KernelEvolve 五列关系表 + 两阶段检索）</div>
      <div class="bot-body">
        关系表升级为 <span class="mono">(id, pid, topo_fp, regime_bucket, hw_offload_mode, sm_tax, pareto_vec, root_cause_tag, is_deadlock, path_ref)</span>；持久知识库 <span class="mono">comm_kb/</span> 沉淀各厂商原语规范（NVLS/IBGDA/UCCL-EP/HCCL SDMA）、RNIC QP 缓存上限、DCQCN 安全带与经典死锁反例，经 <span class="mono">Context Memory → Deep Search</span> 精准召回，实现新集群零人工调参热启动。
      </div>
    </div>
    <div class="bot-card bot-dep">
      <div class="bot-title">五、生产闭环热部署与在线漂移自愈（Online Canary Rollout）</div>
      <div class="bot-body">
        胜出策略以 <strong>NCCL/HCCL Tuner 动态插件 + 版本化 MSCCL++ 调度/内核包</strong> 灰度注入训练/推理作业；结合线上 NIXT [120] 持续监控，当光模块降速、链路抖动或 MoE 热点分布突变触发性能漂移时，自动触发快环重新寻优并保留秒级安全回滚基线。
      </div>
    </div>
  </div>

  <div class="footer">
    <span>架构设计综合依据：Meta KernelEvolve [40] · MSCCL++ [113] · GPU-Initiated Anatomy [114] · QP-Scalable RDMA [115] · TACCL [116] · Meta NCCLX 100k+ [118] · Contention-Aware CCL [119] · NIXT [120] · UCCL-EP [121]</span>
    <span>14_RSI_Academic_Survey_2026 · Fig. 11</span>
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
