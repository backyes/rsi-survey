"""Formal Spec & Pareto SLO Contract definitions (Layer 1).

Maps Section 4.9's Spec & Invariant Layer into typed Python contracts shared
across the Blue-team scheduler, Red-team fuzzer, 4-stage verification funnel,
and multi-island MAP-Elites archive.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


ChannelPolicy = Literal["shared_pcie", "nvlink_moe_rdma_kv", "adaptive_vl_qos"]


@dataclass(frozen=True)
class ScheduleConfig:
    """Candidate scheduling & kernel configuration mutated by the Blue-team RSI loop."""

    candidate_id: str
    # Physical channel routing policy (TENT-inspired NVLink/RDMA decoupling)
    channel_policy: ChannelPolicy = "nvlink_moe_rdma_kv"
    # CUDA Green Contexts SM spatial partitioning
    moe_sm_ratio: float = 0.72
    kv_sm_ratio: float = 0.24
    # Warp specialization & double-buffering parameters
    double_buffer_stages: int = 3
    kv_slice_kb: int = 256
    max_inflight_kv_slices: int = 8
    # Concurrency safety knobs (mutations that disable these MUST be caught by S0/S1)
    enable_system_fence: bool = True
    enable_balanced_cp_async: bool = True
    enable_green_context_isolation: bool = True
    # Register cap per thread to avoid register spill on persistent MoE kernels
    max_regs_per_thread: int = 128


@dataclass(frozen=True)
class TrafficWorkload:
    """Adversarial mixed MoE + KV traffic scenario evolved by the Red-team fuzzer."""

    workload_id: str
    kv_context_len_k: int = 32         # 8K..128K context KV transfer burst
    kv_burst_rate_gbps: float = 180.0  # Aggregate RDMA KV migration pressure
    moe_zipf_skew: float = 1.15        # Hotspot expert imbalance (1.0=uniform, >1.5=severe hotspot)
    moe_msg_kb: int = 16               # KB-scale fine-grained Dispatch/Combine packets
    stream_preemption_jitter: float = 0.25  # 0.0..1.0 randomized stream/warp timing jitter
    concurrent_streams: int = 16


@dataclass
class TelemetryVector:
    """Structured hardware PMU + NIC diagnostic vector (Telemetry-to-Insight)."""

    goodput_tok_s: float
    p99_ttft_ms: float
    p99_tpot_ms: float
    warp_stall_barrier_pct: float
    register_spill_bytes: int
    nvlink_util_pct: float
    rdma_nic_util_pct: float
    pcie_hol_blocking_pct: float
    bottleneck_summary: str


@dataclass
class VerificationVerdict:
    """Outcome of the 4-stage concurrency verification funnel (S0 -> S1 -> S2 -> S3)."""

    passed: bool
    failed_stage: str | None
    race_errors: int = 0
    sync_errors: int = 0
    mem_errors: int = 0
    reason: str = "OK"
    telemetry: TelemetryVector | None = None
    pareto_score: float = 0.0
    diagnostics: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ParetoSLOContract:
    """Hard correctness & SLO boundaries enforced by the privileged verifier."""

    max_race_errors: int = 0
    max_sync_errors: int = 0
    max_p99_ttft_ms: float = 180.0
    max_p99_tpot_ms: float = 28.0
    min_goodput_tok_s: float = 18000.0

    def score(self, verdict: VerificationVerdict) -> float:
        """Compute scalarized Pareto utility ONLY when zero-race hard gate passes."""
        if not verdict.passed or verdict.telemetry is None:
            return 0.0
        if verdict.race_errors > self.max_race_errors or verdict.sync_errors > self.max_sync_errors:
            return 0.0
        t = verdict.telemetry
        # Reward high Goodput while penalizing P99 TTFT/TPOT tail violations
        goodput_norm = t.goodput_tok_s / 30000.0
        ttft_penalty = max(0.0, (t.p99_ttft_ms - self.max_p99_ttft_ms) / self.max_p99_ttft_ms)
        tpot_penalty = max(0.0, (t.p99_tpot_ms - self.max_p99_tpot_ms) / self.max_p99_tpot_ms)
        latency_bonus = 0.35 * (1.0 / (1.0 + t.p99_tpot_ms / 20.0)) + 0.25 * (1.0 / (1.0 + t.p99_ttft_ms / 120.0))
        return max(0.0, round(goodput_norm + latency_bonus - 0.8 * (ttft_penalty + tpot_penalty), 4))
