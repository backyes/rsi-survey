# GPU MoE + KV Cache Concurrency-Safe RSI Prototype (Section 4.9)

本目录是综述 **第 4.9 节《GPU 上 MoE 与 KV Cache 混合流量调度系统研发——Hermes 交互式 Agent vs. RSI 改造方案》** 对应的可运行工程脚手架原型，完整落地了 **五面解耦并发安全 RSI 架构（From Hermes Chat Loop → Concurrent-Safe RSI Platform）**。

## 架构与模块映射

| 架构协作面 | 目录与核心文件 | 关键机制 |
| :--- | :--- | :--- |
| **① 形式化契约与不变区层** | [`specs/moe_kv_protocol.tla`](specs/moe_kv_protocol.tla)<br>[`specs/ptx_invariants.yaml`](specs/ptx_invariants.yaml)<br>[`specs/contract.py`](specs/contract.py) | TLA+ 无死锁协议规约、`PTX-001/002/003` 内存可见性与屏障约束、`(Goodput, P99 TTFT/TPOT, 0 Race)` 多目标帕累托契约 |
| **② 红蓝双种群协同演化控制面** | [`evolve/blue_team_scheduler.py`](evolve/blue_team_scheduler.py)<br>[`evolve/red_team_fuzzer.py`](evolve/red_team_fuzzer.py)<br>[`evolve/island_archive.py`](evolve/island_archive.py) | 蓝军多岛 MAP-Elites 归档（类 TENT NVLink/RDMA 物理分流 + CUDA Green Contexts SM 切分 + 双缓冲）；红军 RQGM 冲突注入器（64K KV 突发 + 热点 MoE 倾斜 + Stream 抢占抖动） |
| **③ 四级刚性并发验证漏斗** | [`funnel/stage0_static_gate.py`](funnel/stage0_static_gate.py)<br>[`funnel/stage1_sanitizer_gate.py`](funnel/stage1_sanitizer_gate.py)<br>[`funnel/stage2_telemetry_profiler.py`](funnel/stage2_telemetry_profiler.py) | `S0` `EVOLVE-BLOCK` 不可变区守门 + PTX 同步扫描 → `S1` 零容忍 `compute-sanitizer` 消毒门禁（真机自动调用 CLI，无卡环境自动回退确定性竞态仿真）→ `S2/S3` 双流量硬件遥测剖析 |
| **④ 硬件遥测归因与元草稿本** | [`funnel/stage2_telemetry_profiler.py`](funnel/stage2_telemetry_profiler.py)<br>[`evolve/island_archive.py`](evolve/island_archive.py) | 将 PCIe 队头阻塞、Register Spill、Warp Barrier Stall 压缩为结构化瓶颈向量注入 `Meta-Scratchpad` 指导下一代定向变异 |
| **⑤ 双速 RLVR 轨迹导出面** | [`funnel/orchestrator.py`](funnel/orchestrator.py)<br>[`kernels/moe_kv_overlap_kernel.cu`](kernels/moe_kv_overlap_kernel.cu) | 快环分钟级演化配置与 CUDA Kernel，同时将经零竞态验证的正优势轨迹导出为 JSONL，无缝对接慢环 `veRL / VenusRL` 蒸馏训练 |

## 快速运行（零额外依赖）

```bash
cd prototype/moe_kv_rsi_scheduler

# 1. 运行红蓝协同演化闭环演示
python3 examples/run_coevolution_demo.py

# 2. 运行自动化测试（零外部依赖，亦兼容 pytest -v）
python3 -m unittest discover -s tests -v
```

## 迁移至真实多卡 GPU 集群（渐进式三步法）

1. **接通 S1 专用消毒算力池**：在配备 CUDA Toolkit 的 MIG/小卡池上，将编译后的 `.cubin`/测试二进制路径传入 `run_stage1_sanitizer_gate(..., compiled_binary=path)`，模块将自动拉起 `compute-sanitizer --tool racecheck|synccheck|memcheck|initcheck` 消化 10×–50× 消毒慢化。
2. **接通 S2 裸金属超节点压测**：在 `stage2_telemetry_profiler.py` 中替换为 Nsight Compute (`ncu --csv`) 与网卡 RDMA 计数器采集脚本，并开启超节点权重常驻热切与带外 GPU Reset 看门狗。
3. **接通慢环权重蒸馏**：将生成的 `artifacts/verified_rlvr_trajectories.jsonl` 定期喂入 `veRL / VenusRL` 异步 RLVR 流水线，固化团队专属系统优化基座模型。
