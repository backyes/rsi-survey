import os
from playwright.sync_api import sync_playwright

OUT_DIR = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "survey" / "figures")
os.makedirs(OUT_DIR, exist_ok=True)

COMMON_CSS = """
@page { margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: "Noto Sans CJK SC", "PingFang SC", "Microsoft YaHei", "Roboto", sans-serif;
  background: #ffffff;
  color: #1f2937;
  -webkit-font-smoothing: antialiased;
}
.canvas {
  width: 1120px;
  padding: 28px 32px 24px 32px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
}
.fig-title {
  font-size: 19px;
  font-weight: 700;
  color: #1e2761;
  margin-bottom: 4px;
  letter-spacing: 0.2px;
}
.fig-sub {
  font-size: 12.5px;
  color: #64748b;
  margin-bottom: 18px;
}
.fig-footer {
  margin-top: 14px;
  font-size: 11px;
  color: #64748b;
  display: flex;
  justify-content: space-between;
  border-top: 1px solid #e2e8f0;
  padding-top: 8px;
}
"""

# ---------------- FIGURE 1: RSI Bi-Level Loop & 5-Layer Taxonomy ----------------
FIG1_HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}
.grid-main {{
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 20px;
  align-items: stretch;
}}
.panel {{
  border: 1.5px solid #cbd5e1;
  border-radius: 10px;
  padding: 16px;
  background: #f8fafc;
}}
.panel-hdr {{
  font-size: 14px;
  font-weight: 700;
  color: #1e2761;
  margin-bottom: 12px;
  padding-bottom: 6px;
  border-bottom: 2px solid #1e2761;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.badge {{
  font-size: 10.5px;
  padding: 2px 8px;
  border-radius: 99px;
  background: #e0e7ff;
  color: #1e2761;
  font-weight: 600;
}}
.outer-loop {{
  border: 2px dashed #1a73e8;
  border-radius: 10px;
  padding: 12px;
  background: #eff6ff;
  position: relative;
}}
.loop-label {{
  font-size: 11.5px;
  font-weight: 700;
  color: #1a56db;
  margin-bottom: 8px;
}}
.inner-loop {{
  border: 1.5px solid #0d9488;
  border-radius: 8px;
  padding: 10px 12px;
  background: #f0fdfa;
  margin-bottom: 10px;
}}
.inner-label {{
  font-size: 11.5px;
  font-weight: 700;
  color: #0f766e;
  margin-bottom: 6px;
}}
.step-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}}
.box {{
  background: #ffffff;
  border: 1.2px solid #94a3b8;
  border-radius: 6px;
  padding: 7px 8px;
  text-align: center;
  flex: 1;
}}
.box b {{ display: block; font-size: 11.5px; color: #0f172a; margin-bottom: 2px; }}
.box span {{ font-size: 10px; color: #475569; line-height: 1.25; display: block; }}
.box-teal {{ border-color: #14b8a6; }}
.box-blue {{ border-color: #3b82f6; }}
.box-purple {{ border-color: #7c3aed; background: #f5f3ff; }}
.box-amber {{ border-color: #d97706; background: #fffbeb; }}
.arrow {{ font-size: 14px; font-weight: 700; color: #475569; flex: 0 0 auto; }}
.down-arrow {{ text-align: center; font-size: 13px; color: #1a56db; font-weight: 700; margin: 5px 0; }}
.meta-bar {{
  margin-top: 10px;
  background: #1e2761;
  color: #ffffff;
  border-radius: 7px;
  padding: 9px 12px;
  font-size: 11px;
  line-height: 1.45;
}}
.meta-bar b {{ color: #93c5fd; }}
.stack-item {{
  display: flex;
  align-items: stretch;
  margin-bottom: 9px;
  border-radius: 7px;
  overflow: hidden;
  border: 1px solid #cbd5e1;
  background: #ffffff;
}}
.stack-item:last-child {{ margin-bottom: 0; }}
.stack-lv {{
  width: 78px;
  padding: 8px 6px;
  color: #ffffff;
  font-weight: 700;
  font-size: 11.5px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  flex-shrink: 0;
}}
.stack-lv small {{ font-size: 9.5px; font-weight: 400; opacity: 0.9; margin-top: 2px; }}
.stack-body {{
  padding: 8px 11px;
  flex: 1;
}}
.stack-body .st-title {{ font-size: 12px; font-weight: 700; color: #0f172a; margin-bottom: 2px; }}
.stack-body .st-desc {{ font-size: 10.5px; color: #475569; line-height: 1.35; }}
.stack-body .st-ex {{ font-size: 10px; color: #1d4ed8; margin-top: 3px; font-weight: 500; }}
.verify-strip {{
  margin-top: 12px;
  background: #fff7ed;
  border: 1px solid #fdba74;
  border-radius: 7px;
  padding: 9px 12px;
}}
.verify-strip .vt {{ font-size: 11.5px; font-weight: 700; color: #9a3412; margin-bottom: 4px; }}
.v-chain {{ display: flex; align-items: center; gap: 5px; flex-wrap: nowrap; }}
.v-node {{
  flex: 1;
  text-align: center;
  font-size: 10px;
  padding: 4px 5px;
  border-radius: 4px;
  font-weight: 600;
}}
</style></head><body>
<div class="canvas" id="root">
  <div class="fig-title">图 1：递归自我改进（RSI）双层嵌套闭环机制与五级自主性演进图谱</div>
  <div class="fig-sub">Bi-Level Recursive Self-Improvement Architecture, Verification Hierarchy &amp; 5-Level Autonomy Ladder (Synthesized from Duan et al., 2026; Chen et al., 2026)</div>
  <div class="grid-main">
    <div class="panel">
      <div class="panel-hdr"><span>A. 双层嵌套闭环架构（Nested Meta-Loop）</span><span class="badge">状态继承 → 元改进</span></div>
      <div class="outer-loop">
        <div class="loop-label">外层：递归演化与元改进环路（Proposal → Verify → Select → Consolidate）</div>
        <div class="inner-loop">
          <div class="inner-label">内层：任务执行环路（传统 Agent / Coding Agent 范畴，系统参数与脚手架冻结）</div>
          <div class="step-row">
            <div class="box box-teal"><b>环境感知</b><span>代码库/实验状态/观测</span></div>
            <div class="arrow">→</div>
            <div class="box box-teal"><b>策略推理 (θ, H)</b><span>规划、代码生成、工具调用</span></div>
            <div class="arrow">→</div>
            <div class="box box-teal"><b>沙箱执行</b><span>编译、测试、数值仿真</span></div>
            <div class="arrow">→</div>
            <div class="box box-teal"><b>经验轨迹 Eₜ</b><span>日志、报错、基准得分</span></div>
          </div>
        </div>
        <div class="down-arrow">▼ 轨迹汇总与诊断反馈（跨回合经验转化为修改提案）</div>
        <div class="step-row">
          <div class="box box-blue"><b>1. 修改提案 U</b><span>更新权重 θ / 代码 H / 算子 / 架构</span></div>
          <div class="arrow">→</div>
          <div class="box box-amber"><b>2. 独立验证 V</b><span>形式化证明 / 留出基准 / 沙箱实测</span></div>
          <div class="arrow">→</div>
          <div class="box box-purple"><b>3. 归档选择与固化</b><span>帕累托/多样性归档、版本回滚、状态继承 Sₜ₊₁</span></div>
        </div>
        <div class="meta-bar">
          <b>递归闭合判据（Genuine RSI）：</b>新状态 Sₜ₊₁ 不仅提升任务得分 f(Sₜ₊₁) &gt; f(Sₜ)，更需反哺外层修改算子 U 与验证器 V（如 AIDE²、RQGM、HyperAgents），使下一轮改进效率 Δf/ΔCompute 持续提升。
        </div>
      </div>
      <div class="verify-strip">
        <div class="vt">验证信号强度层级（Verification Hierarchy：实证 RSI 强度与锚定可靠性严格正相关）</div>
        <div class="v-chain">
          <div class="v-node" style="background:#dcfce7;color:#166534;">L1 形式化验证<br>(Lean/SMT/RTL)</div>
          <div class="arrow">›</div>
          <div class="v-node" style="background:#d1fae5;color:#065f46;">L2 可执行沙箱<br>(单测/Kernel耗时)</div>
          <div class="arrow">›</div>
          <div class="v-node" style="background:#fef3c7;color:#92400e;">L3 过程奖励/量规<br>(PRM/Rubric)</div>
          <div class="arrow">›</div>
          <div class="v-node" style="background:#ffedd5;color:#9a3412;">L4 模型裁判<br>(LLM-as-Judge)</div>
          <div class="arrow">›</div>
          <div class="v-node" style="background:#fee2e2;color:#991b1b;">L5 内在自评<br>(易致坍塌/幻觉)</div>
        </div>
      </div>
    </div>
    <div class="panel">
      <div class="panel-hdr"><span>B. RSI 五级自主性演进阶梯与关键技术映射</span><span class="badge">2024–2026 前沿全景</span></div>
      <div class="stack-item">
        <div class="stack-lv" style="background:#64748b;">Level 1<small>执行自主</small></div>
        <div class="stack-body">
          <div class="st-title">改进执行自主（Improvement-Execution Autonomy）</div>
          <div class="st-desc">人类设计更新流水线与规则，AI 自动执行迭代微调、Prompt 搜索或局部代码修复。</div>
          <div class="st-ex">代表：STaR、Self-Refine、DSPy、基础 RLVR 离线训练流水线</div>
        </div>
      </div>
      <div class="stack-item">
        <div class="stack-lv" style="background:#2563eb;">Level 2<small>策略自主</small></div>
        <div class="stack-body">
          <div class="st-title">改进策略自主（Improvement-Strategy Autonomy）</div>
          <div class="st-desc">系统自主提出架构、算法、脚手架（Harness）或超参修改策略，经由演化归档筛选保留。</div>
          <div class="st-ex">代表：AlphaEvolve、DGM、ASI-Arch、ShinkaEvolve、Meta-Harness</div>
        </div>
      </div>
      <div class="stack-item">
        <div class="stack-lv" style="background:#0d9488;">Level 3<small>经验自主</small></div>
        <div class="stack-body">
          <div class="st-title">经验获取自主（Experience-Acquisition Autonomy）</div>
          <div class="st-desc">摆脱静态人工数据集，通过零数据自博弈、主动出题与课程生成自主获取高信息量训练信号。</div>
          <div class="st-ex">代表：Absolute Zero Reasoner (AZR)、Agent0、TT-RSI、R-Zero</div>
        </div>
      </div>
      <div class="stack-item">
        <div class="stack-lv" style="background:#d97706;">Level 4<small>环境自主</small></div>
        <div class="stack-body">
          <div class="st-title">环境与评估共演化（Environment-Adaptation Autonomy）</div>
          <div class="st-desc">突破静态基准饱和与评估器作弊，实现任务环境、世界模型与评估器的对抗共演化。</div>
          <div class="st-ex">代表：Red Queen Gödel Machine (RQGM)、Dream-RSI、SWE-Gym</div>
        </div>
      </div>
      <div class="stack-item">
        <div class="stack-lv" style="background:#7c3aed;">Level 5<small>元改进</small></div>
        <div class="stack-body">
          <div class="st-title">递归元改进（Recursive Meta-Improvement）</div>
          <div class="st-desc">系统直接重写“改进器自身”（搜索策略、学习算法、多智能体组织），实现跨轮次复利加速。</div>
          <div class="st-ex">代表：AIDE²、Gödel Agent、HyperAgents、ASGM（仍处受控早期阶段）</div>
        </div>
      </div>
    </div>
  </div>
  <div class="fig-footer">
    <span>注：当前工业界生产系统主要集中于 L1–L2（有界自改进），学术界前沿正突破 L3–L4 并探索 L5 的可验证边界。</span>
    <span>RSI Academic Survey (2026) · Figure 1</span>
  </div>
</div></body></html>"""

# ---------------- FIGURE 2: Coding Agent vs RSI Computing System Architecture ----------------
FIG2_HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}
.cmp-grid {{
  display: grid;
  grid-template-columns: 0.92fr 1.28fr;
  gap: 18px;
}}
.arch-col {{
  border-radius: 10px;
  padding: 15px;
  border: 1.5px solid #cbd5e1;
}}
.col-left {{ background: #f8fafc; border-color: #94a3b8; }}
.col-right {{ background: #f0f4ff; border-color: #1e3a8a; }}
.col-hdr {{
  font-size: 14.5px;
  font-weight: 700;
  margin-bottom: 10px;
  padding-bottom: 6px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.col-left .col-hdr {{ color: #334155; border-bottom: 2px solid #64748b; }}
.col-right .col-hdr {{ color: #1e2761; border-bottom: 2px solid #1e2761; }}
.tag {{ font-size: 10px; padding: 2px 7px; border-radius: 4px; font-weight: 600; }}
.tag-gray {{ background: #e2e8f0; color: #334155; }}
.tag-blue {{ background: #dbeafe; color: #1e40af; }}
.pool {{
  border-radius: 8px;
  padding: 10px 12px;
  margin-bottom: 10px;
  border: 1.2px solid;
  background: #ffffff;
}}
.pool-title {{ font-size: 12px; font-weight: 700; margin-bottom: 4px; display: flex; justify-content: space-between; }}
.pool-desc {{ font-size: 10.5px; color: #475569; line-height: 1.4; }}
.pool-kv {{ font-size: 10px; margin-top: 4px; padding: 4px 7px; border-radius: 4px; font-weight: 600; }}
.p-inf {{ border-color: #3b82f6; }}
.p-inf .pool-title {{ color: #1d4ed8; }}
.p-inf .pool-kv {{ background: #eff6ff; color: #1e40af; }}
.p-cpu {{ border-color: #10b981; }}
.p-cpu .pool-title {{ color: #047857; }}
.p-cpu .pool-kv {{ background: #ecfdf5; color: #065f46; }}
.p-trn {{ border-color: #7c3aed; background: #faf5ff; }}
.p-trn .pool-title {{ color: #6d28d9; }}
.p-trn .pool-kv {{ background: #ede9fe; color: #5b21b6; }}
.p-eval {{ border-color: #d97706; background: #fffbeb; }}
.p-eval .pool-title {{ color: #b45309; }}
.p-eval .pool-kv {{ background: #fef3c7; color: #92400e; }}
.link-bar {{
  text-align: center;
  font-size: 10.5px;
  font-weight: 700;
  padding: 5px 8px;
  margin: -3px 0 7px 0;
  border-radius: 5px;
}}
.link-weak {{ background: #f1f5f9; color: #475569; border: 1px dashed #94a3b8; }}
.link-strong {{ background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }}
.link-mid {{ background: #e0e7ff; color: #1e40af; border: 1px solid #93c5fd; }}
.two-col {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}}
.supernode-box {{
  border: 2px solid #1e2761;
  border-radius: 9px;
  padding: 10px;
  background: linear-gradient(135deg, #eef2ff 0%, #ffffff 100%);
  margin-bottom: 10px;
}}
.sn-hdr {{
  font-size: 11.5px;
  font-weight: 700;
  color: #1e2761;
  margin-bottom: 7px;
  display: flex;
  justify-content: space-between;
}}
.metrics-strip {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-top: 8px;
}}
.m-card {{
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 6px 8px;
  text-align: center;
}}
.m-card .mv {{ font-size: 12.5px; font-weight: 700; color: #1e2761; }}
.m-card .ml {{ font-size: 9.5px; color: #64748b; margin-top: 2px; }}
</style></head><body>
<div class="canvas" id="root">
  <div class="fig-title">图 2：Coding Agent 与 RSI 的异构计算系统拓扑及互联流量架构对比</div>
  <div class="fig-sub">Architectural Shift: From Stateless Inference + Ephemeral CPU Sandboxes (Coding Agent) to Supernode-Coupled 4-Pool Closed-Loop Systems (RSI)</div>
  <div class="cmp-grid">
    <!-- Left: Coding Agent -->
    <div class="arch-col col-left">
      <div class="col-hdr"><span>A. Coding Agent 计算系统拓扑</span><span class="tag tag-gray">单向推理流 · 弱耦合</span></div>
      <div class="pool p-inf">
        <div class="pool-title"><span>1. AI 推理服务池（PD 分离集群）</span><span>无反向传播</span></div>
        <div class="pool-desc">
          • 特征：长上下文代码库（32K–200K+）、短输出（Patch/命令）、极高前缀复用率<br>
          • 硬件：中规模 GPU/NPU 推理节点（FP4/FP8 Decode，HBM 带宽敏感，WideEP）<br>
          • 核心优化：Prefix Caching、LMCache / HiCache 分层 KV 卸载至 DRAM/SSD
        </div>
        <div class="pool-kv">主要瓶颈：工具等待期 KV Cache Thrashing（延迟最高恶化 7.14×）</div>
      </div>
      <div class="link-bar link-weak">⇅ 低带宽 HTTP/RPC（文本 Prompt + 工具输出，会话级弱同步，无权重传输）</div>
      <div class="pool p-cpu">
        <div class="pool-title"><span>2. 通用计算沙箱池（CPU 微虚拟机）</span><span>独立会话隔离</span></div>
        <div class="pool-desc">
          • 形态：Firecracker / gVisor / Docker 容器（按用户会话按需拉起与销毁）<br>
          • 负载：Git/AST 索引、代码编译、Linter、单元测试（单次任务低并发、人类节奏）<br>
          • 权重状态：完全只读（Frozen Weights），经验仅停留在上下文窗口或外置日志
        </div>
        <div class="pool-kv">主要瓶颈：冷启动延迟、长尾工具调用、主机内存碎片化</div>
      </div>
      <div class="metrics-strip">
        <div class="m-card"><div class="mv">TTFT / TPOT</div><div class="ml">核心 SLA 指标</div></div>
        <div class="m-card"><div class="mv">0%</div><div class="ml">梯度/权重同步占比</div></div>
        <div class="m-card"><div class="mv">会话级</div><div class="ml">状态生命周期</div></div>
      </div>
    </div>

    <!-- Right: RSI -->
    <div class="arch-col col-right">
      <div class="col-hdr"><span>B. RSI 四池异构闭环计算系统拓扑</span><span class="tag tag-blue">全栈演化流 · 超节点强耦合</span></div>
      <div class="supernode-box">
        <div class="sn-hdr"><span>超节点一致域（Supernode：NVL72 / Rubin / CloudMatrix 384 / Ascend 950 SuperPoD）</span><span>1.8–3.6 TB/s NVLink · UB 128TB 统一内存</span></div>
        <div class="two-col">
          <div class="pool p-trn" style="margin-bottom:0;">
            <div class="pool-title"><span>1. AI 训练更新池 (Trainer)</span><span>BF16/FP8</span></div>
            <div class="pool-desc">
              • GRPO/PPO/自蒸馏反向传播、多副本权重与优化器状态<br>
              • 强依赖超节点内 All-Reduce / FSDP / EP All-to-All
            </div>
            <div class="pool-kv">通信密集 · 高显存容量刚需</div>
          </div>
          <div class="pool p-inf" style="margin-bottom:0;">
            <div class="pool-title"><span>2. AI 探索采样池 (Rollout)</span><span>高并发树搜索</span></div>
            <div class="pool-desc">
              • B×G 批量并发轨迹生成、Partial Rollout 与优先级调度<br>
              • 占端到端墙钟时间 &gt;70%，长尾与轮次气泡严重
            </div>
            <div class="pool-kv">需消除 Rollout-Train 精度漂移</div>
          </div>
        </div>
        <div class="link-bar link-strong" style="margin:8px 0 0 0;">⇄ 高频权重重排与参数同步（Weight Refit / Resharding：未优化时阻塞 GPU 高达 27%，需超节点级总线/RDMA 加速）</div>
      </div>
      <div class="link-bar link-mid">⇅ 海量异步轨迹队列 + 状态快照流 + 奖励/梯度信号回传（veRL / AReaL / VenusRL / SkyRL 编排）</div>
      <div class="two-col">
        <div class="pool p-cpu" style="margin-bottom:0;">
          <div class="pool-title"><span>3. 通用计算与形式化验证池 (CPU)</span><span>百万级并发</span></div>
          <div class="pool-desc">
            • 百万级有状态微虚拟机（CoW 页共享降本 89%）<br>
            • 形式化证明（Lean 4/SMT）、编译压测、演化谱系库与归档 DB
          </div>
          <div class="pool-kv">瓶颈：主机内存硬上限（Memory Ceiling）</div>
        </div>
        <div class="pool p-eval" style="margin-bottom:0;">
          <div class="pool-title"><span>4. 嵌套式 AI 评估/实验池 (GPU Sandbox)</span><span>AI-in-Sandbox</span></div>
          <div class="pool-desc">
            • 过程奖励模型（PRM）/ 裁判模型并发打分<br>
            • 科研/架构 RSI 需在沙箱内动态调度 GPU 运行子模型训练与 CUDA Kernel 实测
          </div>
          <div class="pool-kv">打破“GPU思考+CPU执行”传统分工</div>
        </div>
      </div>
      <div class="metrics-strip">
        <div class="m-card"><div class="mv">ΔCapability / GPU·h</div><div class="ml">演化效率核心指标</div></div>
        <div class="m-card"><div class="mv">双向强耦合</div><div class="ml">Scale-Up + Scale-Out</div></div>
        <div class="m-card"><div class="mv">跨代持久</div><div class="ml">权重/归档生命周期</div></div>
      </div>
    </div>
  </div>
  <div class="fig-footer">
    <span>数据来源：VenusRL (arXiv:2610.03286)、WeightBridge (arXiv:2609.25442)、CacheWise (2026)、Epoch AI (2026) 等系统实测汇总。</span>
    <span>RSI Academic Survey (2026) · Figure 2</span>
  </div>
</div></body></html>"""

# ---------------- FIGURE 3: Supernode Specs & System Bottleneck Profile ----------------
FIG3_HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{COMMON_CSS}
.grid2 {{
  display: grid;
  grid-template-columns: 1.05fr 0.95fr;
  gap: 20px;
}}
.card {{
  border: 1.5px solid #cbd5e1;
  border-radius: 10px;
  padding: 15px;
  background: #ffffff;
}}
.card-title {{
  font-size: 13.5px;
  font-weight: 700;
  color: #1e2761;
  margin-bottom: 12px;
  padding-bottom: 6px;
  border-bottom: 1.5px solid #e2e8f0;
}}
.bar-group {{ margin-bottom: 11px; }}
.bar-label {{
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  font-weight: 600;
  color: #334155;
  margin-bottom: 4px;
}}
.bar-track {{
  height: 11px;
  background: #f1f5f9;
  border-radius: 6px;
  overflow: hidden;
  position: relative;
  margin-bottom: 3px;
}}
.bar-fill {{ height: 100%; border-radius: 6px; }}
.legend-row {{
  display: flex;
  gap: 16px;
  font-size: 11px;
  margin-bottom: 12px;
  color: #475569;
}}
.dot {{ width: 10px; height: 10px; border-radius: 2px; display: inline-block; margin-right: 5px; vertical-align: middle; }}
.sn-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 10.5px;
}}
.sn-table th {{
  background: #1e2761;
  color: #ffffff;
  padding: 7px 6px;
  text-align: left;
  font-weight: 600;
}}
.sn-table td {{
  padding: 7px 6px;
  border-bottom: 1px solid #e2e8f0;
  color: #1f2937;
  vertical-align: top;
}}
.sn-table tr:nth-child(even) td {{ background: #f8fafc; }}
.note-box {{
  margin-top: 11px;
  padding: 8px 10px;
  background: #eff6ff;
  border-left: 3.5px solid #1d4ed8;
  border-radius: 4px;
  font-size: 10.5px;
  color: #1e3a8a;
  line-height: 1.45;
}}
</style></head><body>
<div class="canvas" id="root">
  <div class="fig-title">图 3：Coding Agent 与 RSI 的六维系统负载画像及代表性超节点硬件能力映射</div>
  <div class="fig-sub">Six-Dimensional System Pressure Profile (Coding Agent vs. RSI) &amp; Representative Supernode Interconnect / Memory Domains (2025–2026)</div>
  <div class="grid2">
    <div class="card">
      <div class="card-title">A. 六维计算系统压力画像对比（归一化相对强度 0–100）</div>
      <div class="legend-row">
        <span><i class="dot" style="background:#64748b;"></i>Coding Agent（生产推理+沙箱）</span>
        <span><i class="dot" style="background:#1d4ed8;"></i>RSI 系统（闭环演化+RLVR/科研）</span>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>1. 超节点 Scale-Up 域通信（All-Reduce / All-to-All / 权重同步）</span><span>35 vs 96</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:35%;background:#64748b;"></div></div>
        <div class="bar-track"><div class="bar-fill" style="width:96%;background:#1d4ed8;"></div></div>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>2. 单卡 HBM 容量与多精度混合训练需求（FP4/FP8/BF16/优化器）</span><span>48 vs 95</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:48%;background:#64748b;"></div></div>
        <div class="bar-track"><div class="bar-fill" style="width:95%;background:#1d4ed8;"></div></div>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>3. 前缀 KV Cache 复用与分层卸载压力（长上下文交互）</span><span>94 vs 82</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:94%;background:#64748b;"></div></div>
        <div class="bar-track"><div class="bar-fill" style="width:82%;background:#1d4ed8;"></div></div>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>4. 通用计算 CPU/内存沙箱高密度并发（B×G 并发 + 形式化验证）</span><span>52 vs 92</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:52%;background:#64748b;"></div></div>
        <div class="bar-track"><div class="bar-fill" style="width:92%;background:#1d4ed8;"></div></div>
      </div>
      <div class="bar-group">
        <div class="bar-label"><span>5. 跨池 Scale-Out 异构流量（Weight Refit + 轨迹/验证高频交互）</span><span>25 vs 94</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:25%;background:#64748b;"></div></div>
        <div class="bar-track"><div class="bar-fill" style="width:94%;background:#1d4ed8;"></div></div>
      </div>
      <div class="bar-group" style="margin-bottom:0;">
        <div class="bar-label"><span>6. 交互低延迟敏感度（单用户 TTFT / 实时响应 SLA）</span><span>95 vs 40</span></div>
        <div class="bar-track"><div class="bar-fill" style="width:95%;background:#64748b;"></div></div>
        <div class="bar-track"><div class="bar-fill" style="width:40%;background:#1d4ed8;"></div></div>
      </div>
    </div>

    <div class="card">
      <div class="card-title">B. 2025–2026 主流超节点架构规格与 RSI 适配特征</div>
      <table class="sn-table">
        <thead>
          <tr>
            <th style="width:24%;">超节点平台</th>
            <th style="width:17%;">Scale-Up 域</th>
            <th style="width:27%;">单卡/整域互联与统一内存</th>
            <th style="width:32%;">RSI 场景关键优势</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>NVIDIA GB200 / GB300 NVL72</b></td>
            <td>72 GPU + 36 Grace CPU</td>
            <td>NVLink 5 (1.8 TB/s/卡, 130 TB/s/柜)<br>14–20 TB 一致域内存</td>
            <td>单机柜超高带宽，适合紧密耦合的 MoE 训练与毫秒级 Trainer→Rollout 权重同步</td>
          </tr>
          <tr>
            <td><b>NVIDIA Vera Rubin NVL72 (2026)</b></td>
            <td>72 Rubin GPU + Vera CPU</td>
            <td>NVLink 6 (3.0–3.6 TB/s/卡, 216–260 TB/s/柜), HBM4</td>
            <td>极高 FP4/FP8 训练-推理双态吞吐，面向全栈长时程 Agentic RL 与科研演化</td>
          </tr>
          <tr>
            <td><b>Huawei CloudMatrix 384</b></td>
            <td>384 Ascend 910 NPU</td>
            <td>UB / MatrixLink 全对等光铜互联<br>400 GB/s/卡, 16 机柜非阻塞</td>
            <td>超大 Scale-Up 域支持极宽专家并行 (WideEP) 与同域池化，弥补单卡带宽约束</td>
          </tr>
          <tr>
            <td><b>Huawei Ascend 950 SuperPoD (2026)</b></td>
            <td>1,024 NPU (单排 16 柜)</td>
            <td>UB 2.0 统一内存语义 (Load/Store)<br>128 TB 统一编址, 4,096 TB/s 聚合</td>
            <td>统一总线打通训练/推理/内存池，直接承载 2T–3T 参数超大模型与热态归档</td>
          </tr>
          <tr>
            <td><b>Google TPU Pod (v5p / v6e / Ironwood)</b></td>
            <td>256–9,216 TPU 芯片</td>
            <td>3D Torus / ICI 光电路交换 (OCS) 动态拓扑重构</td>
            <td>原生适配 AlphaEvolve 等大规模演化评测与弹性训练/推理池动态切分</td>
          </tr>
        </tbody>
      </table>
      <div class="note-box">
        <b>核心洞见：</b>Coding Agent 追求“极致单会话推理性价比”，可通过常规 8 卡集群+CPU 沙箱解耦交付；而 RSI 追求“单位时间内的能力演化通量”，其权重重同步、万亿级 MoE 训练与百万级沙箱验证迫使基础设施向<b>大一致域超节点 + 内存语义统一互联（NVLink / UB）+ 异构资源池化调度</b>演进。
      </div>
    </div>
  </div>
  <div class="fig-footer">
    <span>注：左图相对强度基于 2025–2026 公开系统论文（TraceLab、CacheWise、VenusRL、WeightBridge、Epoch AI）的典型瓶颈特征综合刻画。</span>
    <span>RSI Academic Survey (2026) · Figure 3</span>
  </div>
</div></body></html>"""

pages = [
    ("fig1_rsi_architecture.png", FIG1_HTML),
    ("fig2_system_comparison.png", FIG2_HTML),
    ("fig3_supernode_profile.png", FIG3_HTML),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=2)
    for fname, html in pages:
        page.set_content(html, wait_until="load")
        el = page.locator("#root")
        out_path = os.path.join(OUT_DIR, fname)
        el.screenshot(path=out_path)
        print("Saved:", out_path)
    browser.close()
