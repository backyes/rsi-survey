"""Stage 0 (S0): Static PTX/CUDA Barrier Scanner & Immutable-Region Gate.

Enforces:
  1. Separation of Powers: Candidate mutations MUST NOT alter code outside
     `// EVOLVE-BLOCK-START` ... `// EVOLVE-BLOCK-END`.
  2. PTX-001: `__threadfence_system()` MUST precede `ring_ibgda_doorbell(...)`.
  3. PTX-002: `cp_async_commit_group()` MUST be paired with `cp_async_wait_group(...)`.
  4. PTX-003: CUDA Green Contexts SM partition ratios stay within hardware bounds.
"""

from __future__ import annotations

import re
from specs.contract import ScheduleConfig, VerificationVerdict


def _extract_immutable_parts(src: str) -> tuple[str, str]:
    start_tag = "// EVOLVE-BLOCK-START"
    end_tag = "// EVOLVE-BLOCK-END"
    if start_tag not in src or end_tag not in src:
        raise ValueError("Missing EVOLVE-BLOCK-START / EVOLVE-BLOCK-END markers")
    s_idx = src.index(start_tag)
    e_idx = src.index(end_tag)
    if e_idx <= s_idx:
        raise ValueError("Malformed EVOLVE-BLOCK marker order")
    return src[:s_idx], src[e_idx + len(end_tag) :]


def run_stage0_static_gate(
    base_cuda_src: str, candidate_cuda_src: str, cfg: ScheduleConfig
) -> VerificationVerdict:
    """Fast millisecond-scale static gate rejecting illegal or unsafe mutations."""
    diagnostics: list[str] = []

    # 1. Immutable-zone integrity check (Separation of Powers)
    try:
        base_head, base_tail = _extract_immutable_parts(base_cuda_src)
        cand_head, cand_tail = _extract_immutable_parts(candidate_cuda_src)
    except ValueError as exc:
        return VerificationVerdict(
            passed=False, failed_stage="S0_STATIC", reason=str(exc)
        )

    if base_head != cand_head or base_tail != cand_tail:
        return VerificationVerdict(
            passed=False,
            failed_stage="S0_STATIC",
            reason="Immutable region outside EVOLVE-BLOCK was modified (Separation of Powers violation)",
        )

    # Extract EVOLVE-BLOCK body so forward declarations outside the kernel are not falsely matched
    evolved_body = candidate_cuda_src[
        candidate_cuda_src.index("// EVOLVE-BLOCK-START") : candidate_cuda_src.index("// EVOLVE-BLOCK-END")
    ]

    # 2. PTX-001: System-scope memory fence before IBGDA doorbell write
    doorbell_match = re.search(r"ring_ibgda_doorbell\s*\(", evolved_body)
    if doorbell_match:
        prefix = evolved_body[: doorbell_match.start()]
        if "__threadfence_system()" not in prefix:
            diagnostics.append("PTX-001 VIOLATION: Missing __threadfence_system() before ring_ibgda_doorbell")
            return VerificationVerdict(
                passed=False,
                failed_stage="S0_STATIC",
                sync_errors=1,
                reason="PTX-001: Missing __threadfence_system() before IBGDA doorbell",
                diagnostics=diagnostics,
            )

    # 3. PTX-002: Balanced cp.async commit/wait barriers
    if "cp_async_commit_group()" in evolved_body and "cp_async_wait_group(" not in evolved_body:
        diagnostics.append("PTX-002 VIOLATION: Unmatched cp_async_commit_group without cp_async_wait_group")
        return VerificationVerdict(
            passed=False,
            failed_stage="S0_STATIC",
            sync_errors=1,
            reason="PTX-002: Unmatched cp.async barrier",
            diagnostics=diagnostics,
        )

    # 4. PTX-003: Valid Green Context SM partitioning
    if not (0.35 <= cfg.moe_sm_ratio <= 0.90) or cfg.kv_sm_ratio < 0.05:
        return VerificationVerdict(
            passed=False,
            failed_stage="S0_STATIC",
            reason=f"PTX-003: Invalid SM ratios moe={cfg.moe_sm_ratio}, kv={cfg.kv_sm_ratio}",
        )
    if cfg.moe_sm_ratio + cfg.kv_sm_ratio > 1.0001:
        return VerificationVerdict(
            passed=False,
            failed_stage="S0_STATIC",
            reason=f"PTX-003: Oversubscribed SM partition sum={cfg.moe_sm_ratio + cfg.kv_sm_ratio:.2f}",
        )

    return VerificationVerdict(passed=True, failed_stage=None, reason="S0_PASS")
