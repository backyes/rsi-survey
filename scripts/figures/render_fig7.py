import os
from playwright.sync_api import sync_playwright

SCRATCH = str(__import__("pathlib").Path(__file__).resolve().parents[2] / "survey")
FIG_DIR = os.path.join(SCRATCH, "figures")
os.makedirs(FIG_DIR, exist_ok=True)
OUT_PNG = os.path.join(FIG_DIR, "fig7_rl_posttrain_vs_rsi.png")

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
    padding: 26px 32px 22px 32px;
  }
  .header { margin-bottom: 14px; }
  .title { font-size: 21px; font-weight: 700; color: #1E2761; letter-spacing: 0.2px; }
  .subtitle { font-size: 12.5px; color: #5F6368; margin-top: 3px; }

  .shared-strip {
    background: #F1F5F9;
    border: 1.5px solid #CBD5E1;
    border-radius: 10px;
    padding: 10px 16px;
    margin-bottom: 14px;
  }
  .shared-head {
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 7px;
  }
  .shared-title { font-size: 13px; font-weight: 700; color: #334155; }
  .shared-badge {
    font-size: 11px; font-weight: 600; color: #475569;
    background: #E2E8F0; padding: 2px 9px; border-radius: 12px;
  }
  .pipe {
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
  }
  .pnode {
    flex: 1; background: #FFFFFF; border: 1px solid #94A3B8; border-radius: 6px;
    padding: 6px 8px; text-align: center;
  }
  .pnode .pt { font-size: 12px; font-weight: 700; color: #1E293B; }
  .pnode .ps { font-size: 10.5px; color: #64748B; margin-top: 1px; }
  .parrow { font-size: 15px; font-weight: 700; color: #64748B; }

  .main-grid {
    display: grid;
    grid-template-columns: 1fr 54px 1.18fr;
    gap: 10px;
    align-items: stretch;
    margin-bottom: 14px;
  }
  .panel {
    border-radius: 10px;
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 9px;
  }
  .panel-left {
    background: #FFFBEB;
    border: 1.5px solid #F59E0B;
  }
  .panel-right {
    background: #EFF6FF;
    border: 1.5px solid #1E40AF;
  }
  .p-head {
    display: flex; align-items: center; justify-content: space-between;
    padding-bottom: 6px; border-bottom: 1px solid rgba(0,0,0,0.08);
  }
  .panel-left .p-title { font-size: 14.5px; font-weight: 700; color: #92400E; }
  .panel-right .p-title { font-size: 14.5px; font-weight: 700; color: #1E2761; }
  .pill-l { font-size: 10.5px; font-weight: 600; background: #FEF3C7; color: #92400E; border: 1px solid #F59E0B; padding: 2px 8px; border-radius: 12px; }
  .pill-r { font-size: 10.5px; font-weight: 600; background: #DBEAFE; color: #1E3A8A; border: 1px solid #2563EB; padding: 2px 8px; border-radius: 12px; }

  .item {
    background: #FFFFFF;
    border-radius: 7px;
    padding: 8px 11px;
    border-left: 3.5px solid #D97706;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
  }
  .panel-right .item { border-left-color: #1D4ED8; }
  .item-t { font-size: 12px; font-weight: 700; color: #111827; margin-bottom: 2px; }
  .item-d { font-size: 11px; line-height: 1.45; color: #374151; }

  .mid-col {
    display: flex; flex-direction: column; justify-content: space-around; align-items: center;
    padding: 36px 0 8px 0;
  }
  .mid-tag {
    background: #1E2761; color: #FFFFFF; font-size: 10.5px; font-weight: 700;
    padding: 5px 5px; border-radius: 6px; text-align: center; line-height: 1.25;
    width: 50px;
  }

  .bottom-box {
    background: #F8FAFC;
    border: 1.5px solid #0F5B78;
    border-radius: 10px;
    padding: 11px 15px 12px 15px;
  }
  .b-head {
    font-size: 13px; font-weight: 700; color: #0F5B78; margin-bottom: 8px;
  }
  .b-grid {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px;
  }
  .card {
    background: #FFFFFF; border: 1px solid #CBD5E1; border-top: 3px solid #0F5B78;
    border-radius: 7px; padding: 8px 10px;
  }
  .card.c2 { border-top-color: #B45309; }
  .card.c3 { border-top-color: #6D28D9; }
  .card.c4 { border-top-color: #C5221F; }
  .card-t { font-size: 11.5px; font-weight: 700; color: #111827; margin-bottom: 3px; }
  .card-d { font-size: 10.5px; line-height: 1.42; color: #374151; }
  .card-ref { font-size: 9.8px; color: #64748B; margin-top: 4px; font-weight: 600; }

  .footer {
    margin-top: 10px; display: flex; justify-content: space-between;
    font-size: 10.5px; color: #6B7280; border-top: 1px solid #E5E7EB; padding-top: 7px;
  }
</style>
</head>
<body>
  <div class="header">
    <div class="title">图 7：传统强化学习后训练（RLHF / 静态 RLVR）vs. 递归自我改进（RSI）——相似流水线下的范式与系统代差</div>
    <div class="subtitle">Why Identical-Looking Rollout–Reward–Update Pipelines Diverge into Fundamentally Different Learning &amp; Computing Paradigms</div>
  </div>

  <div class="shared-strip">
    <div class="shared-head">
      <div class="shared-title">表象同源层：两者共享高度相似的底层分布式执行骨架（导致业界常将离线 RLVR 误等同于 RSI）</div>
      <div class="shared-badge">共享引擎栈：veRL / AReaL / slime / SkyRL / vLLM / SGLang [19, 20, 48]</div>
    </div>
    <div class="pipe">
      <div class="pnode"><div class="pt">1. Prompt / 任务分发</div><div class="ps">采样批 B 进入调度队列</div></div>
      <div class="parrow">→</div>
      <div class="pnode"><div class="pt">2. Rollout 推理采样</div><div class="ps">vLLM / SGLang 并发生成 G 条轨迹</div></div>
      <div class="parrow">→</div>
      <div class="pnode"><div class="pt">3. Reward / 验证打分</div><div class="ps">裁判模型或可执行沙箱计算奖励</div></div>
      <div class="parrow">→</div>
      <div class="pnode"><div class="pt">4. Policy 参数更新</div><div class="ps">Megatron / FSDP2 执行 PPO / GRPO</div></div>
      <div class="parrow">→</div>
      <div class="pnode"><div class="pt">5. Weight Refit 同步</div><div class="ps">NCCL / UCX / RDMA 推送新权重</div></div>
    </div>
  </div>

  <div class="main-grid">
    <div class="panel panel-left">
      <div class="p-head">
        <div class="p-title">A. 传统 RL 后训练（RLHF / 静态离线 RLVR）</div>
        <div class="pill-l">L1 执行自主 · 有限视界</div>
      </div>
      <div class="item">
        <div class="item-t">1. 静态有限题库与 i.i.d. 假设</div>
        <div class="item-d">依赖人类预收集的固定 Prompt/题库（如数学竞赛、偏好标注集），能力上限受人类题库天花板约束，极易出现“刷榜饱和惯性” [47, 62]。</div>
      </div>
      <div class="item">
        <div class="item-t">2. 单层优化状态：仅更新权重 θ</div>
        <div class="item-d">脚手架 H、验证器 V、训练算法 U 与环境全局写死；后训练是一次性离线发布作业（Job），结束后系统停止演化。</div>
      </div>
      <div class="item">
        <div class="item-t">3. 静态奖励模型与强 KL 锚定</div>
        <div class="item-d">依赖冻结 RM 或固定规则脚本，靠强 KL 惩罚锁死在 SFT 基座附近防遗忘；长程优化易触发 Reward Hacking 与涌现失对齐 [65]。</div>
      </div>
      <div class="item">
        <div class="item-t">4. 短/中单轮响应与温和系统耦合</div>
        <div class="item-d">传统 RLHF 仅 0.5K–2K Tokens，离线 RLVR 虽达 8K–64K 单轮 CoT，但少有长时有状态沙箱与嵌套 GPU 实验，硬件需求较可控。</div>
      </div>
    </div>

    <div class="mid-col">
      <div class="mid-tag">任务<br>内生化</div>
      <div class="mid-tag">五元组<br>元递归</div>
      <div class="mid-tag">评估器<br>共演化</div>
      <div class="mid-tag">系统压力<br>数量级跃升</div>
    </div>

    <div class="panel panel-right">
      <div class="p-head">
        <div class="p-title">B. 递归自我改进（RSI：参数 + 代码 + 环境协同闭环）</div>
        <div class="pill-r">L2–L5 开放演化 · 跨代复利</div>
      </div>
      <div class="item">
        <div class="item-t">1. 体验时代：自生成课程与环境共演化</div>
        <div class="item-d">摆脱静态人类语料，进入 Silver &amp; Sutton 提出的“体验时代” [47]：零数据自博弈（AZR [8]）、合成千级环境（DeepSeek-V3.2 1,800+ [50]）与世界模型共演化。</div>
      </div>
      <div class="item">
        <div class="item-t">2. 五元组状态递归继承 S(t+1) = (θ, H, M, V, U)</div>
        <div class="item-d">快环演化代码/脚手架 H 与记忆归档 M，慢环经 RLVR 内化进权重 θ，高阶直接改写搜索策略 U 与组织拓扑（AIDE² [7]、ASGM [14]）。</div>
      </div>
      <div class="item">
        <div class="item-t">3. 动态防漂移锚定与评估器对抗共演化</div>
        <div class="item-d">采用“周期冻结 + 外部真值锚定 + 红军对抗回放”（RQGM [10]）与权限分离特权校验 [42]，辅以谱系树回滚治理 78.26% 非单调退化风险 [2]。</div>
      </div>
      <div class="item">
        <div class="item-t">4. 多轮有状态长周期 + 嵌套 GPU-in-Sandbox</div>
        <div class="item-d">轨迹跨多轮工具/代码编译/集群压测（小时至 8 天级），长度分布非平稳漂移 [66]，必须依托四池异构解耦与超节点内存语义互联。</div>
      </div>
    </div>
  </div>

  <div class="bottom-box">
    <div class="b-head">系统级压力放大实证：RSI 如何将传统 RL 后训练中的“边缘工程问题”引爆为四大一级体系结构瓶颈</div>
    <div class="b-grid">
      <div class="card">
        <div class="card-t">① Rollout 非平稳长尾漂移</div>
        <div class="card-d">多轮工具调用使 T_iter = max(T_rollout, T_train) 平衡点持续漂移，同步等待达 70%–90%；须动态 GPU 重配与 Partial Rollout。</div>
        <div class="card-ref">论据：HF 16 库 [48] · Libra [66] · APRIL [23]</div>
      </div>
      <div class="card c2">
        <div class="card-t">② 验证算力与内存墙反超</div>
        <div class="card-d">从轻量 RM（&lt;5%）暴增至百万 CPU 沙箱（250TB DRAM，静态利用率仅 8%）与嵌套 GPU 实测（占墙钟 63%–90%）。</div>
        <div class="card-ref">论据：Modal [61] · ETH [29] · VenusRL [15] · KernelEvolve [40]</div>
      </div>
      <div class="card c3">
        <div class="card-t">③ 18×–36× 带宽差与容错同步</div>
        <div class="card-d">千亿/万亿 MoE 跨机权重同步令静态 NCCL 停顿 27% 且故障无法重连，倒逼超节点一致域、UCX P2P 与稳定 VA 热切。</div>
        <div class="card-ref">论据：SemiAnalysis [53] · RobustRL [55] · SGLang #33522 [58]</div>
      </div>
      <div class="card c4">
        <div class="card-t">④ 训推数值漂移独立致崩</div>
        <div class="card-d">长周期闭环下，vLLM 与训练核微小偏移独立致 MoE 奖励在 280 步后崩塌（0.574→0.255），须批次不变内核与 Keep Routing。</div>
        <div class="card-ref">论据：VeXact [51] · Thinking Machines [49] · DeepSeek-V3.2 [50]</div>
      </div>
    </div>
  </div>

  <div class="footer">
    <div>注：综合 Silver &amp; Sutton (2025)、Hugging Face 16-RL-Libraries (2026)、DeepSeek-V3.2、VeXact、Libra、RobustRL 与 SemiAnalysis 实证数据绘制。</div>
    <div>RSI Academic Survey (2026) · Figure 7</div>
  </div>
</body>
</html>
"""

html_path = os.path.join(SCRATCH, "fig7.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(HTML)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
    page.goto(f"file://{html_path}", wait_until="networkidle")
    height = page.evaluate("document.body.scrollHeight")
    page.set_viewport_size({"width": 1400, "height": height})
    page.screenshot(path=OUT_PNG, full_page=True)
    browser.close()

print("Saved:", OUT_PNG, "height:", height)
