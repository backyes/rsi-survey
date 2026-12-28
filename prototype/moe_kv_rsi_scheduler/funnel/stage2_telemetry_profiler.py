"""Stage 2/3 (S2/S3): Dual-Traffic Stress Profiler & Telemetry-to-Insight Engine.

Models the physical contention between:
  - MoE Dispatch/Combine (KB-scale low-latency synchronous traffic via NVLink/IBGDA)
  - KV Cache Migration (MB-scale high-throughput async traffic via GPUDirect RDMA/NIXL)

Outputs a compressed TelemetryVector mimicking Nsight Compute (NCU) PMU + NIC
counters, ready to feed directly into the RSI Meta-Scratchpad.
"""

from __future__ import annotations

from specs.contract import (
    ParetoSLOContract,
    ScheduleConfig,
    TelemetryVector,
    TrafficWorkload,
    VerificationVerdict,
)


def run_stage2_telemetry_profiler(
    cfg: ScheduleConfig,
    workload: TrafficWorkload,
    contract: ParetoSLOContract,
) -> VerificationVerdict:
    """Profile dual-traffic execution and compress PMU/NIC counters into actionable diagnostics."""
    # 1. PCIe / NIC Head-of-Line blocking penalty (TENT-inspired channel decoupling)
    if cfg.channel_policy == "shared_pcie":
        pcie_hol_pct = min(65.0, 22.0 + 0.08 * workload.kv_burst_rate_gbps + 8.0 * (cfg.kv_slice_kb / 1024.0))
        nvlink_util = 38.0
        rdma_util = min(98.0, 55.0 + 0.14 * workload.kv_burst_rate_gbps)
    elif cfg.channel_policy == "nvlink_moe_rdma_kv":
        # MoE anchored to NVLink; KV sprayed across RDMA with bounded slice granularity
        slice_overhead = abs(cfg.kv_slice_kb - 256) / 256.0
        pcie_hol_pct = max(2.5, 4.5 + 3.2 * slice_overhead)
        nvlink_util = min(94.0, 68.0 + 10.0 * workload.moe_zipf_skew)
        rdma_util = min(96.0, 72.0 + 0.07 * workload.kv_burst_rate_gbps - 2.0 * slice_overhead)
    else:  # adaptive_vl_qos
        slice_overhead = abs(cfg.kv_slice_kb - 256) / 384.0
        pcie_hol_pct = max(1.5, 2.5 + 2.0 * slice_overhead)
        nvlink_util = min(96.0, 74.0 + 9.0 * workload.moe_zipf_skew)
        rdma_util = min(97.0, 78.0 + 0.06 * workload.kv_burst_rate_gbps - 1.5 * slice_overhead)

    # 2. CUDA Green Contexts SM isolation effect under stream preemption jitter
    sm_balance_err = abs(cfg.moe_sm_ratio - 0.76)
    isolation_penalty = 0.0 if cfg.enable_green_context_isolation else (14.0 * workload.stream_preemption_jitter)

    # 3. Warp specialization double-buffering & register spill (NCU PMU metrics)
    register_spill_bytes = max(0, (cfg.max_regs_per_thread - 128) * 16)
    stage_eff = {1: 26.0, 2: 14.0, 3: 7.5, 4: 9.0}.get(cfg.double_buffer_stages, 15.0)
    warp_stall_barrier_pct = round(stage_eff + 6.0 * (workload.moe_zipf_skew - 1.0) + isolation_penalty * 0.5, 2)

    # 4. Aggregate Goodput & P99 TTFT / TPOT
    base_goodput = 36000.0
    spill_factor = 1.0 - min(0.28, register_spill_bytes / 3500.0)
    hol_factor = 1.0 - min(0.55, pcie_hol_pct / 110.0)
    sm_factor = 1.0 - min(0.35, sm_balance_err * 1.4 + isolation_penalty / 100.0)
    stall_factor = 1.0 - min(0.35, warp_stall_barrier_pct / 120.0)
    goodput = round(base_goodput * spill_factor * hol_factor * sm_factor * stall_factor, 1)

    p99_ttft_ms = round(
        68.0
        + 0.45 * workload.kv_context_len_k
        + 2.4 * pcie_hol_pct
        + 0.6 * isolation_penalty
        + (18.0 if cfg.kv_slice_kb > 512 else 0.0),
        2,
    )
    p99_tpot_ms = round(
        11.5
        + 4.5 * (workload.moe_zipf_skew - 1.0)
        + 0.35 * warp_stall_barrier_pct
        + 0.28 * pcie_hol_pct
        + (register_spill_bytes / 220.0),
        2,
    )

    # 5. Telemetry-to-Insight compression (for Meta-Scratchpad)
    bottlenecks: list[str] = []
    if pcie_hol_pct > 15.0:
        bottlenecks.append(f"PCIe HoL blocking={pcie_hol_pct:.1f}% (decouple MoE->NVLink & shrink KV slice)")
    if register_spill_bytes > 0:
        bottlenecks.append(f"Register spill={register_spill_bytes}B (cap max_regs<=128)")
    if warp_stall_barrier_pct > 15.0:
        bottlenecks.append(f"Warp barrier stall={warp_stall_barrier_pct:.1f}% (increase cp.async stages & enable Green Contexts)")
    if not bottlenecks:
        bottlenecks.append("Balanced NVLink/RDMA overlap; near hardware Pareto frontier")

    telemetry = TelemetryVector(
        goodput_tok_s=goodput,
        p99_ttft_ms=p99_ttft_ms,
        p99_tpot_ms=p99_tpot_ms,
        warp_stall_barrier_pct=warp_stall_barrier_pct,
        register_spill_bytes=register_spill_bytes,
        nvlink_util_pct=round(nvlink_util, 1),
        rdma_nic_util_pct=round(rdma_util, 1),
        pcie_hol_blocking_pct=round(pcie_hol_pct, 1),
        bottleneck_summary="; ".join(bottlenecks),
    )

    verdict = VerificationVerdict(
        passed=True,
        failed_stage=None,
        reason="S2_S3_PASS",
        telemetry=telemetry,
    )
    verdict.pareto_score = contract.score(verdict)
    return verdict
