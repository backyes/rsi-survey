#!/usr/bin/env python3
"""CLI Demo: Red-Blue Co-Evolutionary RSI for GPU MoE + KV Traffic Scheduling.

Demonstrates Section 4.9's 5-plane architecture end-to-end:
  1. Formal Spec & EVOLVE-BLOCK Contract
  2. Blue-Team Multi-Island Evolution vs. Red-Team Chaos Fuzzer
  3. 4-Stage Verification Funnel (S0 Static PTX -> S1 Sanitizer -> S2/S3 Telemetry)
  4. Online Meta-Scratchpad diagnostics
  5. Verified RLVR JSONL trajectory export for slow-loop veRL distillation
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from funnel.orchestrator import ConcurrentSafeRSIOrchestrator


def main() -> None:
    cuda_kernel = ROOT / "kernels" / "moe_kv_overlap_kernel.cu"
    rlvr_out = ROOT / "artifacts" / "verified_rlvr_trajectories.jsonl"

    orchestrator = ConcurrentSafeRSIOrchestrator(
        base_cuda_path=cuda_kernel,
        num_islands=3,
        seed=2026,
    )
    summary = orchestrator.run(
        generations=15,
        candidates_per_gen=6,
        rlvr_output_jsonl=rlvr_out,
    )

    print("=" * 76)
    print("GPU MoE + KV Cache Concurrency-Safe RSI Co-Evolution Summary (Section 4.9)")
    print("=" * 76)
    print(f"Generations / Candidates : {summary.generations} gens / {summary.total_candidates} candidates")
    print(f"Hard-Gate Rejections     : S0(Static PTX)={summary.s0_rejected}, S1(Sanitizer)={summary.s1_rejected}")
    print(f"Accepted Niche Upgrades  : {summary.accepted} (Pareto frontier size={summary.pareto_size})")
    print(f"Baseline -> Best Score   : {summary.baseline_score:.4f} -> {summary.best_score:.4f}")
    print(f"Best Goodput / P99 TPOT  : {summary.best_goodput:.1f} tok/s | {summary.best_p99_tpot_ms:.2f} ms (0 Races)")
    print(f"Winning Channel Policy   : {summary.best_config.channel_policy}")
    print(
        f"Winning Hardware Layout  : SM(MoE={summary.best_config.moe_sm_ratio}, KV={summary.best_config.kv_sm_ratio}), "
        f"GreenCtx={summary.best_config.enable_green_context_isolation}, "
        f"Stages={summary.best_config.double_buffer_stages}, "
        f"KV_Slice={summary.best_config.kv_slice_kb}KB, "
        f"MaxRegs={summary.best_config.max_regs_per_thread}"
    )
    print(f"RLVR Distillation Output : {rlvr_out} ({summary.rlvr_trajectories_exported} verified trajectories)")
    print("\n--- Latest Meta-Scratchpad Entries ---")
    for line in orchestrator.archive.meta_scratchpad[-6:]:
        print(" ", line)


if __name__ == "__main__":
    main()
