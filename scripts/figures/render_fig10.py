#!/usr/bin/env python3
"""Render Figure 10: Huawei Ascend CANNBot-RSI Architecture, Core Data Flows & 7-Repo Ecosystem."""

import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

OUT_PATH = pathlib.Path("/home/antigravity/backyes/rsi-survey/survey/figures/fig10_cannbot_rsi_architecture.png")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1440px;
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
    margin-bottom: 13px;
  }
  .title { font-size: 19.5px; font-weight: 800; color: #1E2761; letter-spacing: 0.2px; }
  .subtitle { font-size: 11.2px; color: #64748B; margin-top: 3px; }
  .badge-top {
    background: #991B1B; color: #FFFFFF; font-size: 10.2px; font-weight: 700;
    padding: 4px 11px; border-radius: 999px; white-space: nowrap;
  }

  .top-grid {
    display: grid;
    grid-template-columns: 1.48fr 1fr;
    gap: 13px;
    margin-bottom: 13px;
  }
  .panel {
    border: 1.4px solid #CBD5E1;
    border-radius: 10px;
    background: #F8FAFC;
    padding: 11px 13px;
  }
  .panel-h {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    padding-bottom: 5px;
    border-bottom: 1px solid #E2E8F0;
  }
  .panel-title { font-size: 12.5px; font-weight: 800; color: #1E2761; }
  .tag-pill {
    font-size: 9.2px; font-weight: 700; padding: 2px 7px; border-radius: 999px;
    background: #E0E7FF; color: #1E3A8A;
  }
  .tag-green { background: #DCFCE7; color: #166534; }
  .tag-amber { background: #FEF3C7; color: #92400E; }
  .tag-red   { background: #FEE2E2; color: #991B1B; }

  /* Acyclic 4-tier stack */
  .tier {
    border: 1.2px solid #CBD5E1;
    border-radius: 7px;
    padding: 7px 10px;
    margin-bottom: 7px;
    background: #FFFFFF;
  }
  .tier:last-child { margin-bottom: 0; }
  .tier-head {
    display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;
  }
  .tier-name { font-size: 10.8px; font-weight: 800; color: #0F172A; }
  .tier-path { font-size: 9.4px; font-family: "DejaVu Sans Mono", monospace; color: #475569; background: #F1F5F9; padding: 1px 6px; border-radius: 4px; }
  .t-cli  { border-left: 4px solid #64748B; }
  .t-dom  { border-left: 4px solid #B91C1C; background: #FFFDFD; }
  .t-core { border-left: 4px solid #0369A1; }
  .t-ifc  { border-left: 4px solid #1E2761; background: #F5F7FF; }

  .dom-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 7px; margin-top: 4px;
  }
  .dom-card {
    border-radius: 6px; padding: 6px 8px; border: 1px solid #E2E8F0;
  }
  .d-meta { background: #FEF3C7; border-color: #FCD34D; }
  .d-harn { background: #E0F2FE; border-color: #7DD3FC; }
  .d-art  { background: #DCFCE7; border-color: #86EFAC; }
  .dom-t { font-size: 10.2px; font-weight: 800; color: #0F172A; margin-bottom: 2px; display: flex; justify-content: space-between; align-items: center; }
  .dom-p { font-size: 9.3px; color: #334155; line-height: 1.38; }

  .mid-split {
    display: grid; grid-template-columns: 0.92fr 1.38fr; gap: 8px; margin-top: 4px;
  }
  .sub-box {
    background: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px 8px;
  }
  .sub-t { font-size: 10px; font-weight: 800; color: #0369A1; margin-bottom: 3px; }
  .comp-chips { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 3px; }
  .chip {
    font-size: 8.9px; padding: 2px 6px; border-radius: 4px; border: 1px solid #CBD5E1;
    background: #FFFFFF; color: #1E293B; font-weight: 600;
  }
  .chip-hi { background: #DBEAFE; border-color: #93C5FD; color: #1E3A8A; }

  .dep-arrow {
    text-align: center; font-size: 9.4px; font-weight: 700; color: #475569;
    margin: -3px 0 4px 0; letter-spacing: 0.2px;
  }

  /* Ecosystem right column */
  .eco-hub {
    background: linear-gradient(135deg, #1E2761, #0F4C81);
    color: #FFFFFF; border-radius: 8px; padding: 8px 11px; margin-bottom: 8px;
  }
  .eco-hub-t { font-size: 11.5px; font-weight: 800; }
  .eco-hub-p { font-size: 9.5px; opacity: 0.92; margin-top: 2px; line-height: 1.36; }
  .eco-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 7px;
  }
  .eco-card {
    background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px 8px;
  }
  .eco-name { font-size: 10.2px; font-weight: 800; color: #1E2761; display: flex; justify-content: space-between; }
  .eco-stat { font-size: 8.6px; color: #64748B; font-weight: 700; }
  .eco-desc { font-size: 9.2px; color: #334155; line-height: 1.36; margin-top: 2px; }
  .eco-role { font-size: 8.7px; color: #0369A1; font-weight: 700; margin-top: 3px; }

  /* Middle Band: Dual Data Flows */
  .flows-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 13px; margin-bottom: 12px;
  }
  .flow-panel {
    border: 1.4px solid #CBD5E1; border-radius: 10px; padding: 10px 12px; background: #FFFFFF;
  }
  .fp-art  { border-top: 3.5px solid #15803D; }
  .fp-know { border-top: 3.5px solid #0369A1; }
  .step-row {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin-top: 7px;
  }
  .step-box {
    background: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px 7px; position: relative;
  }
  .step-n {
    font-size: 8.6px; font-weight: 800; color: #FFFFFF; background: #15803D;
    display: inline-block; padding: 1px 5px; border-radius: 4px; margin-bottom: 3px;
  }
  .sn-blue { background: #0369A1; }
  .sn-dark { background: #1E2761; }
  .step-t { font-size: 9.8px; font-weight: 800; color: #0F172A; line-height: 1.25; }
  .step-d { font-size: 8.9px; color: #475569; line-height: 1.34; margin-top: 2px; }
  .flow-note {
    margin-top: 7px; padding: 5px 8px; border-radius: 5px; font-size: 9.2px; line-height: 1.38;
  }
  .fn-green { background: #F0FDF4; border: 1px solid #BBF7D0; color: #166534; }
  .fn-blue  { background: #EFF6FF; border: 1px solid #BFDBFE; color: #1E3A8A; }

  /* Bottom Bar: Hardware Matrix + Phase Transparency */
  .bottom-grid {
    display: grid; grid-template-columns: 1.35fr 1fr; gap: 13px;
  }
  .hw-table {
    width: 100%; border-collapse: collapse; font-size: 9.3px; margin-top: 4px;
  }
  .hw-table th {
    background: #1E2761; color: #FFFFFF; padding: 4px 7px; text-align: left; font-weight: 700;
  }
  .hw-table td {
    padding: 4px 7px; border-bottom: 1px solid #E2E8F0; color: #1E293B; background: #FFFFFF;
  }
  .hw-table tr:nth-child(even) td { background: #F8FAFC; }
  .st-ok { color: #15803D; font-weight: 800; }
  .st-hw { color: #0369A1; font-weight: 800; }

  .phase-list { list-style: none; display: flex; flex-direction: column; gap: 5px; margin-top: 4px; }
  .phase-item {
    background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px; padding: 5px 8px;
    font-size: 9.2px; line-height: 1.36; color: #334155;
  }
  .phase-item strong { color: #0F172A; }

  .footer {
    margin-top: 10px; padding-top: 6px; border-top: 1px solid #E2E8F0;
    display: flex; justify-content: space-between; font-size: 9.2px; color: #64748B;
  }
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">华为昇腾 CANNBot-RSI 软件架构、无环依赖契约、双核数据流与 7 仓生态全景</div>
      <div class="subtitle">基于 gitcode.com/cann/cannbot-rsi（2026.12）与 CANNBot 仓群源码解析：Artifact / Harness / Meta 三层演进与零 NPU 锁前置漏斗</div>
    </div>
    <div class="badge-top">Huawei Ascend CANN · OSL v2.0</div>
  </div>

  <!-- TOP BAND -->
  <div class="top-grid">
    <!-- Left: 4-tier acyclic architecture -->
    <div class="panel">
      <div class="panel-h">
        <div class="panel-title">A. 四层严格无环依赖软件架构（Strict Acyclic Dependency Contract）</div>
        <span class="tag-pill">interface ← components/evolution ← domains ← cli</span>
      </div>

      <div class="tier t-cli">
        <div class="tier-head">
          <div class="tier-name">L4 · 统一装配与运行入口（CLI &amp; Examples）</div>
          <span class="tier-path">src/rsi/cli/ · examples/ · tests/run_ut.sh</span>
        </div>
        <div class="dom-p">最外层依赖注入装配器：将领域实现与底层组件注册至 <b>ComponentRegistry</b>；CI 门禁 <b>PR-pipeline_cannbot-rsi.yml (JOB_ut)</b> 统一驱动全仓纯 CPU 单元测试（py_compile + ascend_kernel 37 UTs + knowledge 43 UTs + workflow-orchestrator UTs）。</div>
      </div>

      <div class="dep-arrow">▼ 仅允许单向向下依赖（domains/meta 严禁向上或同层循环调用） ▼</div>

      <div class="tier t-dom">
        <div class="tier-head">
          <div class="tier-name">L3 · 三层递归演进领域层（Three-Layer Recursive Evolution Domains）</div>
          <span class="tier-path">src/rsi/domains/{meta, harness, artifact}/</span>
        </div>
        <div class="dom-grid">
          <div class="dom-card d-meta">
            <div class="dom-t"><span>Meta-RSI</span><span class="tag-pill tag-amber">Phase 3</span></div>
            <div class="dom-p"><b>domains/meta/</b>：优化搜索策略、记忆筛选规则与评估机制本身；严格遵循向下调用原则，防止循环自修改失稳。</div>
          </div>
          <div class="dom-card d-harn">
            <div class="dom-t"><span>Harness-RSI</span><span class="tag-pill tag-green">Knowledge 已落地</span></div>
            <div class="dom-p"><b>domains/harness/</b>：演化 Agent 资产——<b>knowledge-rsi</b>（主张提炼 + 双见证复验，已落地）、<b>workflow-rsi</b> 与 <b>skill-rsi</b>（Phase 3）。</div>
          </div>
          <div class="dom-card d-art">
            <div class="dom-t"><span>Artifact-RSI</span><span class="tag-pill tag-green">Kernel 已落地</span></div>
            <div class="dom-p"><b>domains/artifact/ascend_kernel/</b>：面向昇腾算子交付物的零 NPU 锁工具集（dsl_lint / isa_audit / verdict_gate / Skill），支持版本化晋升。</div>
          </div>
        </div>
      </div>

      <div class="dep-arrow">▼ 经 ComponentRegistry 消费协议（依赖倒置，解耦领域与内核） ▼</div>

      <div class="tier t-core">
        <div class="tier-head">
          <div class="tier-name">L2 · 迭代控制内核 与 五大域无关核心组件</div>
          <span class="tier-path">src/rsi/evolution/ · src/rsi/components/ · harness_core/</span>
        </div>
        <div class="mid-split">
          <div class="sub-box">
            <div class="sub-t">控制内核 evolution/（Phase 1 已落地）</div>
            <div class="dom-p">· 批次调度（Batch Scheduling）<br>· 预算护栏（Token/轮次/超时 Budgets）<br>· 故障断点恢复（Crash Recovery）<br>· <b>评估集冻结（Suite Freeze）</b>防过拟合</div>
          </div>
          <div class="sub-box">
            <div class="sub-t">核心组件 components/（Phase 2 统合；编排器已落地）</div>
            <div class="comp-chips">
              <span class="chip chip-hi">workflow（IR + YAML DAG 编排/回滚建议）</span>
              <span class="chip">sandbox（CPU/远端 NPU 可重放隔离）</span>
              <span class="chip">strategy（Generator / Selector）</span>
              <span class="chip">memory（本地摘要 + 外部适配 + 召回快照）</span>
              <span class="chip chip-hi">versioning（Git 隔离区 + CAS ReferenceStore）</span>
            </div>
          </div>
        </div>
      </div>

      <div class="dep-arrow">▼ 零内部依赖契约基座 ▼</div>

      <div class="tier t-ifc">
        <div class="tier-head">
          <div class="tier-name">L1 · 契约与注册表基座（Contract Layer — Zero Internal Dependencies）</div>
          <span class="tier-path">src/rsi/interface/（Phase 1 已落地）</span>
        </div>
        <div class="dom-p">定义跨层抽象协议（Protocols）、不可变迭代数据模型与全局 <b>ComponentRegistry</b>；确保上层控制内核与下层领域工具在无硬编码耦合的前提下实现插件化装配与确定性回放。</div>
      </div>
    </div>

    <!-- Right: 7-Repo CANNBot Ecosystem -->
    <div class="panel">
      <div class="panel-h">
        <div class="panel-title">B. CANNBot 七仓 Infra Agent 生态协同版图</div>
        <span class="tag-pill tag-red">2026 昇腾开源大会</span>
      </div>
      <div class="eco-hub">
        <div class="eco-hub-t">cannbot-rsi · 递归自演进中枢（Evolution Spine）</div>
        <div class="eco-hub-p">驱动全仓群 workflow / skill / knowledge / operator 闭环演进，衔接静态验证、双见证精炼与版本晋升（37 Stars · 43 Members · 2026.12 孵化启动）。</div>
      </div>
      <div class="eco-grid">
        <div class="eco-card">
          <div class="eco-name"><span>cannbot</span><span class="eco-stat">1348★ · 434 Commits</span></div>
          <div class="eco-desc">应用入口与 11 个官方插件（AscendC/Triton/TileLang/PyPTO/HCCL）及 <b>harness/workflow-orchestrator</b>。</div>
          <div class="eco-role">角色：执行载体 &amp; 编排组件源</div>
        </div>
        <div class="eco-card">
          <div class="eco-name"><span>cannbot-skills</span><span class="eco-stat">2985★ · 1443 Forks</span></div>
          <div class="eco-desc">Plugin → Agent → Skill 三层能力仓；提供算子/图模式/Runtime 领域知识与工程模板。</div>
          <div class="eco-role">角色：Skill-RSI 演化目标资产</div>
        </div>
        <div class="eco-card">
          <div class="eco-name"><span>cannbot-knowledge</span><span class="eco-stat">600★ · OKF v0.2</span></div>
          <div class="eco-desc">11 项 Skill + 只读 MCP Server；内置 <b>refinery.md</b> 去中心双见证知识精炼规约。</div>
          <div class="eco-role">角色：Knowledge-RSI 知识底座</div>
        </div>
        <div class="eco-card">
          <div class="eco-name"><span>cannbot-dsl</span><span class="eco-stat">667★ · v0.8.5</span></div>
          <div class="eco-desc">Agent 亲和 Python DSL（@cbd.kernel SIMD/SIMT）；已落地 DeepSeek V4.1 &amp; Kimi K3 算子。</div>
          <div class="eco-role">角色：Artifact-RSI 算子载体</div>
        </div>
        <div class="eco-card">
          <div class="eco-name"><span>cann-bench</span><span class="eco-stat">734★ · arXiv:2612.04382</span></div>
          <div class="eco-desc">Season 2 60 算子 / 6000 用例（20 公开+80 隐藏）；HAP 硬件极限评分（0.2/0.3/0.5）防作弊。</div>
          <div class="eco-role">角色：真机 NPU 性能裁决 Oracle</div>
        </div>
        <div class="eco-card">
          <div class="eco-name"><span>cannbot-sentry</span><span class="eco-stat">102 Commits · TS</span></div>
          <div class="eco-desc">零侵入观测 <b>insight</b>、网关旁路抓包 <b>cpx</b>、执行与声明对账及动态 A/B 评测 <b>sift</b>。</div>
          <div class="eco-role">角色：轨迹采集与审计遥测</div>
        </div>
      </div>
    </div>
  </div>

  <!-- MIDDLE BAND: DUAL CORE DATA FLOWS -->
  <div class="flows-grid">
    <!-- Flow A: Artifact-RSI Ascend Kernel -->
    <div class="flow-panel fp-art">
      <div class="panel-h">
        <div class="panel-title">C. 核心数据流 1：Artifact-RSI 零 NPU 锁算子前置漏斗（ascend_kernel）</div>
        <span class="tag-pill tag-green">纯 CPU 过滤 → 稀缺 NPU 实测</span>
      </div>
      <div class="step-row">
        <div class="step-box">
          <span class="step-n">1. 候选注入</span>
          <div class="step-t">sources &amp; overlay_importer</div>
          <div class="step-d">拉取候选 AscendC / CANNBot-DSL / Triton 补丁并挂载至 Git 隔离工作区。</div>
        </div>
        <div class="step-box">
          <span class="step-n">2. 片上存储静态查</span>
          <div class="step-t">dsl_lint（硬件参数化）</div>
          <div class="step-d">950PR/DT 默认 UB 248KB / L0C 256KB；910B 预设 192KB / 128KB，支持 --mem-limits-kb。</div>
        </div>
        <div class="step-box">
          <span class="step-n">3. 指令级审计</span>
          <div class="step-t">isa_audit &amp; perf Skill</div>
          <div class="step-d">面向 dav-3510 / elf64-hiipu 二进制开展 ISA 流水与 npu-isa-perf-audit 反模式审查。</div>
        </div>
        <div class="step-box">
          <span class="step-n sn-dark">4. 硬门禁与晋升</span>
          <div class="step-t">verdict_gate → NPU</div>
          <div class="step-d">纯 CPU 拒绝违规/越界候选；仅绿灯候选解锁远端 NPU / cann-bench HAP 与 CAS 晋升。</div>
        </div>
      </div>
      <div class="flow-note fn-green">
        <b>算力系统意义</b>：将原本占用昂贵 NPU 锁卡的编译试错与 UB/L0C 溢出错排前移至通用 x86_64/aarch64 CPU，呼应本综述第 2–3 章“异构算力漏斗”原则。
      </div>
    </div>

    <!-- Flow B: Harness-RSI Knowledge-RSI -->
    <div class="flow-panel fp-know">
      <div class="panel-h">
        <div class="panel-title">D. 核心数据流 2：Harness-RSI 双见证知识自演进闭环（knowledge-rsi）</div>
        <span class="tag-pill">纯标准库 · 43 UTs · 0 第三方依赖</span>
      </div>
      <div class="step-row">
        <div class="step-box">
          <span class="step-n sn-blue">1. 失败观测</span>
          <div class="step-t">Replay 暴露精度边界</div>
          <div class="step-d">默认 ceil(n/8) 在 2⁵⁴+1 处浮点丢失；产出 SHA-256 内容寻址原始观测 .obs。</div>
        </div>
        <div class="step-box">
          <span class="step-n sn-blue">2. 规则提炼</span>
          <div class="step-t">refinement.py 提案</div>
          <div class="step-d">KnowledgeCycle.step(replay, propose, verify) 自动推断整数公式 (n+7)//8 切换阈值。</div>
        </div>
        <div class="step-box">
          <span class="step-n sn-blue">3. 双见证复验</span>
          <div class="step-t">evaluator.py 独立核验</div>
          <div class="step-d">两独立账号绑定〈卡哈希/程序哈希/环境指纹/判据〉独立复跑，作者禁自证；反证优先停用。</div>
        </div>
        <div class="step-box">
          <span class="step-n sn-dark">4. 无退化晋升</span>
          <div class="step-t">状态机确立 → OKF 卡</div>
          <div class="step-d">unverified→single→established；须修 ≥1 错且零退化；留出集准确率 <b>4/8 → 6/8 → 8/8</b>。</div>
        </div>
      </div>
      <div class="flow-note fn-blue">
        <b>治理机制耦合</b>：直接落地 cannbot-knowledge <b>refinery.md</b> 四公理（出处/过境/现算记录/双见证），杜绝 Agent 幻觉知识污染共享记忆库。
      </div>
    </div>
  </div>

  <!-- BOTTOM BAND: HARDWARE MATRIX + ROADMAP HONESTY -->
  <div class="bottom-grid">
    <div class="panel">
      <div class="panel-h">
        <div class="panel-title">E. 昇腾多代硬件平台与片上存储参数化支持矩阵</div>
        <span class="tag-pill">Hardware-Aware Static Verification</span>
      </div>
      <table class="hw-table">
        <thead>
          <tr>
            <th>目标平台</th>
            <th>架构 / 运行时</th>
            <th>状态</th>
            <th>片上存储约束与验证范围</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><b>Ascend 950PR / 950DT</b></td>
            <td>dav-3510 / elf64-hiipu</td>
            <td class="st-ok">Full Support</td>
            <td>完整 ascend_kernel 管线：dsl_lint 默认 UB 248KB / L0C 256KB + isa_audit + verdict_gate</td>
          </tr>
          <tr>
            <td><b>Atlas A3 / Ascend 910B</b></td>
            <td>Ascend910 (aarch64 / CANN 9.2.0)</td>
            <td class="st-hw">Hardware Verified</td>
            <td>dsl_lint 预设 UB 192KB / L0C 128KB；A3 实机 CANN 9.2.0 探针 + 37/37 kernel UTs &amp; knowledge-rsi 通过</td>
          </tr>
          <tr>
            <td><b>Generic CPU Host</b></td>
            <td>Linux x86_64 / aarch64 · Py 3.10+</td>
            <td class="st-ok">Full Support</td>
            <td>零 NPU 锁静态校验、knowledge-rsi 闭环、workflow-orchestrator 与全量纯 CPU 单元测试</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="panel">
      <div class="panel-h">
        <div class="panel-title">F. 工程成熟度客观界定（已落地 vs. 规划中）</div>
        <span class="tag-pill tag-amber">Phase 1 Active Incubation</span>
      </div>
      <ul class="phase-list">
        <li class="phase-item"><b>Phase 1（已落地 / 进行中）</b>：双语文档与 OAT 合规治理、<b>interface/</b> 契约层、<b>evolution/</b> 控制内核、<b>ascend_kernel/</b>（37 UTs）、<b>knowledge-rsi</b>（43 UTs）、<b>workflow-orchestrator</b>（YAML DAG + 回滚建议）与统一 CI 入口 <b>tests/run_ut.sh</b>。</li>
        <li class="phase-item"><b>Phase 2（规划中）</b>：统一 <b>src/rsi/components/</b> 五大域无关实现与 <b>src/rsi/cli/</b> 装配入口，补齐 minimal/artifact 端到端样例与集成测试。</li>
        <li class="phase-item"><b>Phase 3（规划中）</b>：补全 <b>workflow-rsi</b>、<b>skill-rsi</b> 与 <b>domains/meta/</b>（Meta-RSI 搜索/记忆/评估元优化），并衔接远端 NPU 集群弹性调度。</li>
      </ul>
    </div>
  </div>

  <div class="footer">
    <span>信源锚定：gitcode.com/cann/cannbot-rsi（master, 2026.12）· cann/cannbot · cann/cannbot-knowledge (refinery.md) · cann/cann-bench (arXiv:2612.04382) · 2026 昇腾开源软件大会</span>
    <span>RSI Academic Survey (2026) · Figure 10</span>
  </div>
</body>
</html>
"""

def main():
    tmp_html = pathlib.Path("/tmp/fig10.html")
    tmp_raw = pathlib.Path("/tmp/fig10_raw.png")
    tmp_html.write_text(HTML, encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page.goto(f"file://{tmp_html}")
        page.wait_for_timeout(300)
        h = page.evaluate("document.body.scrollHeight")
        page.set_viewport_size({"width": 1440, "height": h})
        page.screenshot(path=str(tmp_raw), full_page=True)
        browser.close()
    img = Image.open(tmp_raw).convert("RGB")
    if img.width > 1800:
        img = img.resize((1800, int(img.height * 1800 / img.width)), Image.Resampling.LANCZOS)
    q = img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q.save(OUT_PATH, format="PNG", optimize=True)
    print(f"Rendered {OUT_PATH}: {img.width}x{img.height}, {OUT_PATH.stat().st_size // 1024} KB")

if __name__ == "__main__":
    main()
