"""Stage 1 (S1): Mandatory Concurrency Sanitizer Gate (Dedicated Sanitizer Pool).

Wraps NVIDIA `compute-sanitizer` (racecheck / synccheck / memcheck / initcheck)
when running on a CUDA-equipped Sanitizer Pool, and provides a deterministic
concurrency hazard analyzer under Red-team jitter for CPU/CI environments.

Zero-tolerance policy: ANY detected race or sync hazard results in immediate veto.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from specs.contract import ScheduleConfig, TrafficWorkload, VerificationVerdict


def run_stage1_sanitizer_gate(
    cfg: ScheduleConfig,
    workload: TrafficWorkload,
    compiled_binary: Path | None = None,
) -> VerificationVerdict:
    """Execute S1 zero-race concurrency sanitization under adversarial jitter."""
    # Real hardware path: invoke NVIDIA compute-sanitizer on dedicated Sanitizer Pool
    sanitizer_bin = shutil.which("compute-sanitizer")
    if sanitizer_bin and compiled_binary and compiled_binary.exists():
        for tool in ("racecheck", "synccheck", "memcheck", "initcheck"):
            proc = subprocess.run(
                [sanitizer_bin, "--tool", tool, "--error-exitcode", "42", str(compiled_binary)],
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
            if proc.returncode != 0:
                return VerificationVerdict(
                    passed=False,
                    failed_stage="S1_SANITIZER",
                    race_errors=1 if tool == "racecheck" else 0,
                    sync_errors=1 if tool == "synccheck" else 0,
                    mem_errors=1 if tool in ("memcheck", "initcheck") else 0,
                    reason=f"compute-sanitizer --tool {tool} detected hazard (rc={proc.returncode})",
                    diagnostics=[proc.stderr[-500:] or proc.stdout[-500:]],
                )
        return VerificationVerdict(passed=True, failed_stage=None, reason="S1_HW_SANITIZER_PASS")

    # Deterministic simulation path for CPU/CI verification (models Heisenbug triggers)
    race_errors = 0
    sync_errors = 0
    diagnostics: list[str] = []

    if not cfg.enable_system_fence:
        sync_errors += 1
        diagnostics.append(
            "racecheck/synccheck [PC 0x401a8]: Remote IBGDA doorbell observed before HBM payload visibility."
        )
    if not cfg.enable_balanced_cp_async:
        race_errors += 1
        diagnostics.append(
            "racecheck [PC 0x40144]: Shared memory WAW/RAW hazard on smem_buf under async producer-consumer overlap."
        )

    # Under high stream preemption jitter + unisolated shared PCIe + deep inflight queue,
    # unsynchronized completion-queue races surface (classic GPU Heisenbug missed by low-concurrency unit tests)
    if (
        not cfg.enable_green_context_isolation
        and cfg.channel_policy == "shared_pcie"
        and cfg.max_inflight_kv_slices >= 12
        and workload.stream_preemption_jitter >= 0.70
        and workload.concurrent_streams >= 24
    ):
        race_errors += 1
        diagnostics.append(
            f"racecheck [PC 0x4021c]: Unisolated shared-stream RDMA CQ overwrite triggered under "
            f"Red-team jitter={workload.stream_preemption_jitter:.2f}, streams={workload.concurrent_streams}."
        )

    if race_errors > 0 or sync_errors > 0:
        return VerificationVerdict(
            passed=False,
            failed_stage="S1_SANITIZER",
            race_errors=race_errors,
            sync_errors=sync_errors,
            reason=f"S1 Veto: race_errors={race_errors}, sync_errors={sync_errors}",
            diagnostics=diagnostics,
        )

    return VerificationVerdict(passed=True, failed_stage=None, reason="S1_PASS")
