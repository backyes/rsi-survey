"""Automated unit & end-to-end verification tests for the MoE+KV RSI prototype.

Compatible with both standard-library `python3 -m unittest discover -s tests -v`
and `pytest -v`.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evolve.blue_team_scheduler import render_kernel_from_config, seed_baseline_schedule
from funnel.orchestrator import ConcurrentSafeRSIOrchestrator
from funnel.stage0_static_gate import run_stage0_static_gate
from funnel.stage1_sanitizer_gate import run_stage1_sanitizer_gate
from specs.contract import ScheduleConfig, TrafficWorkload


CUDA_KERNEL_PATH = ROOT / "kernels" / "moe_kv_overlap_kernel.cu"


class TestMoEKVRSIPipeline(unittest.TestCase):
    def test_stage0_rejects_immutable_region_tampering(self) -> None:
        base_src = CUDA_KERNEL_PATH.read_text(encoding="utf-8")
        tampered = base_src.replace("void moe_kv_overlap_persistent_kernel", "void hacked_kernel")
        verdict = run_stage0_static_gate(base_src, tampered, seed_baseline_schedule())
        self.assertFalse(verdict.passed)
        self.assertEqual(verdict.failed_stage, "S0_STATIC")
        self.assertIn("Separation of Powers", verdict.reason)

    def test_stage0_rejects_missing_system_fence_before_doorbell(self) -> None:
        base_src = CUDA_KERNEL_PATH.read_text(encoding="utf-8")
        unsafe_cfg = ScheduleConfig(
            candidate_id="unsafe_no_fence",
            enable_system_fence=False,
        )
        cand_src = render_kernel_from_config(base_src, unsafe_cfg)
        verdict = run_stage0_static_gate(base_src, cand_src, unsafe_cfg)
        self.assertFalse(verdict.passed)
        self.assertEqual(verdict.failed_stage, "S0_STATIC")
        self.assertIn("PTX-001", verdict.reason)

    def test_stage0_rejects_unbalanced_cp_async_barrier(self) -> None:
        base_src = CUDA_KERNEL_PATH.read_text(encoding="utf-8")
        unsafe_cfg = ScheduleConfig(
            candidate_id="unsafe_no_wait",
            enable_balanced_cp_async=False,
        )
        cand_src = render_kernel_from_config(base_src, unsafe_cfg)
        verdict = run_stage0_static_gate(base_src, cand_src, unsafe_cfg)
        self.assertFalse(verdict.passed)
        self.assertEqual(verdict.failed_stage, "S0_STATIC")
        self.assertIn("PTX-002", verdict.reason)

    def test_stage1_catches_high_jitter_shared_pcie_heisenbug(self) -> None:
        unisolated_cfg = ScheduleConfig(
            candidate_id="shared_pcie_unisolated",
            channel_policy="shared_pcie",
            enable_green_context_isolation=False,
            max_inflight_kv_slices=16,
        )
        harsh_workload = TrafficWorkload(
            workload_id="red_harsh_jitter",
            stream_preemption_jitter=0.85,
            concurrent_streams=24,
        )
        verdict = run_stage1_sanitizer_gate(unisolated_cfg, harsh_workload)
        self.assertFalse(verdict.passed)
        self.assertEqual(verdict.failed_stage, "S1_SANITIZER")
        self.assertGreater(verdict.race_errors, 0)

    def test_end_to_end_coevolution_improves_over_hermes_baseline(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rlvr_file = Path(td) / "trajectories.jsonl"
            orch = ConcurrentSafeRSIOrchestrator(base_cuda_path=CUDA_KERNEL_PATH, num_islands=3, seed=2026)
            summary = orch.run(generations=12, candidates_per_gen=6, rlvr_output_jsonl=rlvr_file)

            self.assertGreater(summary.best_score, summary.baseline_score)
            self.assertGreater(summary.best_goodput, 22000.0)
            self.assertIn(summary.best_config.channel_policy, ("nvlink_moe_rdma_kv", "adaptive_vl_qos"))
            self.assertTrue(summary.best_config.enable_system_fence)
            self.assertTrue(summary.best_config.enable_balanced_cp_async)
            self.assertTrue(summary.best_config.enable_green_context_isolation)
            self.assertGreater(summary.s0_rejected, 0)
            self.assertTrue(rlvr_file.exists())

            rows = [json.loads(line) for line in rlvr_file.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(len(rows), summary.rlvr_trajectories_exported)
            self.assertTrue(all(r["zero_race_verified"] is True for r in rows))


if __name__ == "__main__":
    unittest.main()
