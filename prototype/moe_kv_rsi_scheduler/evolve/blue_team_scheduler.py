"""Blue-Team MoE + KV Traffic Scheduler with EVOLVE-BLOCK mutation operators.

Implements TENT-inspired physical channel decoupling (NVLink for KB-scale
synchronous MoE Dispatch/Combine, GPUDirect RDMA slice spraying for MB-scale
KV Cache migration) and CUDA Green Contexts SM partitioning.
"""

from __future__ import annotations

import random
from dataclasses import replace

from specs.contract import ChannelPolicy, ScheduleConfig, TelemetryVector


CHANNEL_POLICIES: tuple[ChannelPolicy, ...] = (
    "shared_pcie",
    "nvlink_moe_rdma_kv",
    "adaptive_vl_qos",
)


def seed_baseline_schedule() -> ScheduleConfig:
    """Deliberately suboptimal Hermes-style interactive baseline before RSI."""
    return ScheduleConfig(
        candidate_id="blue_gen0_baseline",
        channel_policy="shared_pcie",
        moe_sm_ratio=0.55,
        kv_sm_ratio=0.35,
        double_buffer_stages=1,
        kv_slice_kb=2048,
        max_inflight_kv_slices=16,
        enable_system_fence=True,
        enable_balanced_cp_async=True,
        enable_green_context_isolation=False,
        max_regs_per_thread=192,
    )


def render_kernel_from_config(base_cuda_src: str, cfg: ScheduleConfig) -> str:
    """Materialize a candidate CUDA kernel inside EVOLVE-BLOCK-START/END."""
    start_tag = "// EVOLVE-BLOCK-START"
    end_tag = "// EVOLVE-BLOCK-END"
    s_idx = base_cuda_src.index(start_tag)
    e_idx = base_cuda_src.index(end_tag)

    fence_line = "        __threadfence_system();" if cfg.enable_system_fence else "        // [MUTATION OMITTED FENCE]"
    wait_line = "    cp_async_wait_group(0);" if cfg.enable_balanced_cp_async else "    // [MUTATION OMITTED WAIT]"

    evolved_body = f"""// EVOLVE-BLOCK-START
    // Candidate: {cfg.candidate_id} | policy={cfg.channel_policy} | stages={cfg.double_buffer_stages} | kv_slice_kb={cfg.kv_slice_kb}
    const int stages = {cfg.double_buffer_stages};
    const int tile_bytes = {min(8192, max(1024, cfg.kv_slice_kb * 16))};

    if (warp_id < 2) {{
        for (int s = 0; s < stages; ++s) {{
            cp_async_copy_tile(
                smem_buf + s * (tile_bytes / sizeof(float)),
                params.hidden_states + s * (tile_bytes / sizeof(float)),
                tile_bytes
            );
            cp_async_commit_group();
        }}
    }}

{wait_line}
    __syncthreads();

    if (warp_id >= 2 && tid < params.hidden_dim) {{
        float acc = smem_buf[tid];
        params.expert_out[tid] = acc;
    }}
    __syncthreads();

    if (tid == 0) {{
{fence_line}
        ring_ibgda_doorbell(params.ibgda_doorbell, static_cast<uint64_t>(params.num_tokens));
    }}
    """
    return base_cuda_src[:s_idx] + evolved_body + base_cuda_src[e_idx:]


def mutate_schedule(
    parent: ScheduleConfig,
    candidate_id: str,
    rng: random.Random,
    last_telemetry: TelemetryVector | None = None,
    inject_unsafe_prob: float = 0.08,
) -> ScheduleConfig:
    """Telemetry-guided Blue-team mutation operator (emulating LLM Diff + Meta-Scratchpad)."""
    cfg = replace(parent, candidate_id=candidate_id)

    # Telemetry-guided heuristic steering (mirrors Meta-Scratchpad PMU feedback)
    if last_telemetry is not None:
        if last_telemetry.pcie_hol_blocking_pct > 20.0:
            cfg = replace(
                cfg,
                channel_policy=rng.choice(["nvlink_moe_rdma_kv", "adaptive_vl_qos"]),
                kv_slice_kb=rng.choice([128, 256, 512]),
                enable_green_context_isolation=True,
            )
        if last_telemetry.register_spill_bytes > 0:
            cfg = replace(cfg, max_regs_per_thread=rng.choice([96, 112, 128]))
        if last_telemetry.warp_stall_barrier_pct > 18.0:
            cfg = replace(cfg, double_buffer_stages=rng.choice([2, 3, 4]))

    # Exploratory perturbation to escape non-convex local optima
    knob = rng.choice(
        ["channel", "sm_split", "kv_slice", "stages", "regs", "green_ctx", "inflight"]
    )
    if knob == "channel":
        cfg = replace(cfg, channel_policy=rng.choice(CHANNEL_POLICIES))
    elif knob == "sm_split":
        moe = round(min(0.86, max(0.45, cfg.moe_sm_ratio + rng.uniform(-0.08, 0.08))), 2)
        kv = round(min(0.96 - moe, max(0.08, 0.96 - moe)), 2)
        cfg = replace(cfg, moe_sm_ratio=moe, kv_sm_ratio=kv)
    elif knob == "kv_slice":
        cfg = replace(cfg, kv_slice_kb=rng.choice([64, 128, 256, 512, 1024, 2048]))
    elif knob == "stages":
        cfg = replace(cfg, double_buffer_stages=rng.choice([1, 2, 3, 4]))
    elif knob == "regs":
        cfg = replace(cfg, max_regs_per_thread=rng.choice([80, 96, 112, 128, 160, 192]))
    elif knob == "green_ctx":
        cfg = replace(cfg, enable_green_context_isolation=not cfg.enable_green_context_isolation)
    elif knob == "inflight":
        cfg = replace(cfg, max_inflight_kv_slices=rng.choice([4, 6, 8, 12, 16]))

    # Occasionally emit an aggressive/unsafe mutation to verify S0/S1 catches Heisenbugs
    if rng.random() < inject_unsafe_prob:
        if rng.random() < 0.5:
            cfg = replace(cfg, enable_system_fence=False)
        else:
            cfg = replace(cfg, enable_balanced_cp_async=False)

    return cfg


def crossover_schedules(
    parent_a: ScheduleConfig, parent_b: ScheduleConfig, candidate_id: str, rng: random.Random
) -> ScheduleConfig:
    """Cross-island crossover combining routing policy from A and SM/buffer layout from B."""
    moe = parent_a.moe_sm_ratio if rng.random() < 0.5 else parent_b.moe_sm_ratio
    kv = round(min(0.96 - moe, max(0.08, parent_b.kv_sm_ratio)), 2)
    return ScheduleConfig(
        candidate_id=candidate_id,
        channel_policy=parent_a.channel_policy if rng.random() < 0.5 else parent_b.channel_policy,
        moe_sm_ratio=moe,
        kv_sm_ratio=kv,
        double_buffer_stages=parent_b.double_buffer_stages,
        kv_slice_kb=parent_a.kv_slice_kb if rng.random() < 0.5 else parent_b.kv_slice_kb,
        max_inflight_kv_slices=parent_a.max_inflight_kv_slices,
        enable_system_fence=parent_a.enable_system_fence and parent_b.enable_system_fence,
        enable_balanced_cp_async=parent_a.enable_balanced_cp_async and parent_b.enable_balanced_cp_async,
        enable_green_context_isolation=(
            parent_a.enable_green_context_isolation or parent_b.enable_green_context_isolation
        ),
        max_regs_per_thread=min(parent_a.max_regs_per_thread, parent_b.max_regs_per_thread),
    )
