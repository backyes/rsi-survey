"""End-to-End 5-Plane Red-Blue Co-Evolutionary RSI Orchestrator.

Connects:
  Plane 1: Spec & Invariant Contract (specs/)
  Plane 2: Blue-Team Multi-Island Evolution & Red-Team Chaos Fuzzer (evolve/)
  Plane 3: 4-Stage Concurrency Verification Funnel S0 -> S1 -> S2/S3 (funnel/)
  Plane 4: Telemetry-to-Insight Meta-Scratchpad (evolve/island_archive.py)
  Plane 5: Dual-Speed RLVR Trajectory Exporter (JSONL ready for veRL slow-loop)
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path

from evolve.blue_team_scheduler import (
    crossover_schedules,
    mutate_schedule,
    render_kernel_from_config,
    seed_baseline_schedule,
)
from evolve.island_archive import MultiIslandArchive
from evolve.red_team_fuzzer import RedTeamChaosFuzzer
from funnel.stage0_static_gate import run_stage0_static_gate
from funnel.stage1_sanitizer_gate import run_stage1_sanitizer_gate
from funnel.stage2_telemetry_profiler import run_stage2_telemetry_profiler
from specs.contract import ParetoSLOContract, ScheduleConfig, TrafficWorkload, VerificationVerdict


@dataclass
class RunSummary:
    generations: int
    total_candidates: int
    s0_rejected: int
    s1_rejected: int
    accepted: int
    baseline_score: float
    best_score: float
    best_goodput: float
    best_p99_tpot_ms: float
    best_config: ScheduleConfig
    pareto_size: int
    rlvr_trajectories_exported: int


class ConcurrentSafeRSIOrchestrator:
    """Runs unattended Red-Blue co-evolution over the 4-stage verification funnel."""

    def __init__(
        self,
        base_cuda_path: Path,
        num_islands: int = 3,
        seed: int = 2026,
        contract: ParetoSLOContract | None = None,
    ) -> None:
        self.base_cuda_src = base_cuda_path.read_text(encoding="utf-8")
        self.contract = contract or ParetoSLOContract()
        self.archive = MultiIslandArchive(num_islands=num_islands, seed=seed)
        self.red_fuzzer = RedTeamChaosFuzzer(seed=seed + 1)
        self.rng = random.Random(seed + 2)
        self.rlvr_trajectories: list[dict] = []

    def evaluate_candidate(
        self, cfg: ScheduleConfig, workload: TrafficWorkload
    ) -> VerificationVerdict:
        """Execute strict S0 -> S1 -> S2/S3 verification cascade."""
        cuda_src = render_kernel_from_config(self.base_cuda_src, cfg)

        # Stage 0: Static PTX barrier & EVOLVE-BLOCK immutability gate
        v0 = run_stage0_static_gate(self.base_cuda_src, cuda_src, cfg)
        if not v0.passed:
            return v0

        # Stage 1: Mandatory zero-race concurrency sanitizer gate
        v1 = run_stage1_sanitizer_gate(cfg, workload)
        if not v1.passed:
            return v1

        # Stage 2/3: Dual-traffic stress profiling & PMU telemetry compression
        return run_stage2_telemetry_profiler(cfg, workload, self.contract)

    def run(
        self,
        generations: int = 12,
        candidates_per_gen: int = 6,
        rlvr_output_jsonl: Path | None = None,
    ) -> RunSummary:
        """Execute the full Red-Blue co-evolution loop."""
        # Evaluate Hermes-style baseline seed across all islands
        baseline_cfg = seed_baseline_schedule()
        seed_workload = self.red_fuzzer.archive[0][1]
        base_verdict = self.evaluate_candidate(baseline_cfg, seed_workload)
        for isl in range(self.archive.num_islands):
            self.archive.register(isl, baseline_cfg, base_verdict, generation=0)

        s0_rej = 0
        s1_rej = 0
        accepted = 0
        total = 0

        for gen in range(1, generations + 1):
            # Red team evolves a harsher adversarial MoE + KV conflict workload
            workload = self.red_fuzzer.sample_and_mutate()

            for c_idx in range(candidates_per_gen):
                total += 1
                island_id = c_idx % self.archive.num_islands
                parent_entry = self.archive.sample_parent(island_id)
                cand_id = f"blue_g{gen:02d}_i{island_id}_c{c_idx}"

                if gen > 2 and self.rng.random() < 0.25:
                    mate_entry = self.archive.sample_parent((island_id + 1) % self.archive.num_islands)
                    cand_cfg = crossover_schedules(parent_entry.config, mate_entry.config, cand_id, self.rng)
                else:
                    cand_cfg = mutate_schedule(
                        parent_entry.config,
                        cand_id,
                        self.rng,
                        last_telemetry=parent_entry.verdict.telemetry,
                    )

                verdict = self.evaluate_candidate(cand_cfg, workload)
                if verdict.failed_stage == "S0_STATIC":
                    s0_rej += 1
                elif verdict.failed_stage == "S1_SANITIZER":
                    s1_rej += 1

                # Score Red-team attack potency (higher if it exposed a race or degraded P99)
                if not verdict.passed and verdict.failed_stage == "S1_SANITIZER":
                    potency = 2.0
                elif verdict.telemetry is not None:
                    potency = verdict.telemetry.p99_tpot_ms / 30.0
                else:
                    potency = 0.2
                self.red_fuzzer.record_attack_potency(workload, potency)

                improved = self.archive.register(island_id, cand_cfg, verdict, generation=gen)
                if improved and verdict.telemetry is not None:
                    accepted += 1
                    # Record verified positive-advantage trajectory for slow-loop veRL distillation
                    self.rlvr_trajectories.append(
                        {
                            "generation": gen,
                            "island": island_id,
                            "parent_id": parent_entry.config.candidate_id,
                            "candidate_id": cand_cfg.candidate_id,
                            "workload": asdict(workload),
                            "config": asdict(cand_cfg),
                            "reward": verdict.pareto_score,
                            "telemetry": asdict(verdict.telemetry),
                            "zero_race_verified": True,
                        }
                    )

            # Periodic cross-island elite migration
            if gen % 3 == 0:
                self.archive.migrate_elites()

        if rlvr_output_jsonl is not None:
            rlvr_output_jsonl.parent.mkdir(parents=True, exist_ok=True)
            with rlvr_output_jsonl.open("w", encoding="utf-8") as f:
                for row in self.rlvr_trajectories:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")

        best = self.archive.best_overall()
        assert best is not None and best.verdict.telemetry is not None
        return RunSummary(
            generations=generations,
            total_candidates=total,
            s0_rejected=s0_rej,
            s1_rejected=s1_rej,
            accepted=accepted,
            baseline_score=base_verdict.pareto_score,
            best_score=best.verdict.pareto_score,
            best_goodput=best.verdict.telemetry.goodput_tok_s,
            best_p99_tpot_ms=best.verdict.telemetry.p99_tpot_ms,
            best_config=best.config,
            pareto_size=len(self.archive.pareto_frontier()),
            rlvr_trajectories_exported=len(self.rlvr_trajectories),
        )
