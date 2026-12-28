"""Multi-Island MAP-Elites Archive & Online Meta-Scratchpad (ShinkaEvolve-style).

Preserves diverse stepping stones across behavioral niches (SM partition bucket,
KV slice granularity bucket) across multiple semi-isolated islands to avoid
single-path local oscillations typical of interactive Agent loops.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from specs.contract import ScheduleConfig, VerificationVerdict


@dataclass
class ArchiveEntry:
    config: ScheduleConfig
    verdict: VerificationVerdict
    generation: int
    island_id: int


class MultiIslandArchive:
    """MAP-Elites multi-island archive with Pareto frontier & Meta-Scratchpad synthesis."""

    def __init__(self, num_islands: int = 3, seed: int = 7) -> None:
        self.num_islands = num_islands
        self.rng = random.Random(seed)
        self.islands: list[dict[tuple[int, int], ArchiveEntry]] = [
            {} for _ in range(num_islands)
        ]
        self.meta_scratchpad: list[str] = []

    @staticmethod
    def _behavior_niche(cfg: ScheduleConfig) -> tuple[int, int]:
        sm_bucket = 0 if cfg.moe_sm_ratio < 0.65 else (1 if cfg.moe_sm_ratio < 0.78 else 2)
        slice_bucket = 0 if cfg.kv_slice_kb <= 128 else (1 if cfg.kv_slice_kb <= 512 else 2)
        return (sm_bucket, slice_bucket)

    def register(self, island_id: int, cfg: ScheduleConfig, verdict: VerificationVerdict, generation: int) -> bool:
        """Insert candidate into its island niche if it improves over the incumbent."""
        if not verdict.passed or verdict.telemetry is None:
            self._append_scratchpad(
                f"[Gen {generation} REJECT {verdict.failed_stage}] {cfg.candidate_id}: {verdict.reason}"
            )
            return False

        niche = self._behavior_niche(cfg)
        island = self.islands[island_id % self.num_islands]
        incumbent = island.get(niche)
        if incumbent is None or verdict.pareto_score > incumbent.verdict.pareto_score:
            island[niche] = ArchiveEntry(cfg, verdict, generation, island_id)
            self._append_scratchpad(
                f"[Gen {generation} ACCEPT I{island_id}] {cfg.candidate_id} "
                f"score={verdict.pareto_score:.4f} goodput={verdict.telemetry.goodput_tok_s:.0f} "
                f"p99_tpot={verdict.telemetry.p99_tpot_ms:.1f}ms | {verdict.telemetry.bottleneck_summary}"
            )
            return True
        return False

    def sample_parent(self, island_id: int) -> ArchiveEntry:
        """Sample a high-fitness parent with exploration noise from the target island."""
        island = self.islands[island_id % self.num_islands]
        entries = list(island.values())
        if not entries:
            entries = self.all_entries()
        entries.sort(key=lambda e: e.verdict.pareto_score, reverse=True)
        top_k = entries[: max(1, min(3, len(entries)))]
        return self.rng.choice(top_k)

    def migrate_elites(self) -> None:
        """Ring migration of top elite from each island to the next island."""
        elites = []
        for idx in range(self.num_islands):
            vals = list(self.islands[idx].values())
            if vals:
                best = max(vals, key=lambda e: e.verdict.pareto_score)
                elites.append(((idx + 1) % self.num_islands, best))
        for dst_island, entry in elites:
            niche = self._behavior_niche(entry.config)
            inc = self.islands[dst_island].get(niche)
            if inc is None or entry.verdict.pareto_score > inc.verdict.pareto_score:
                self.islands[dst_island][niche] = ArchiveEntry(
                    entry.config, entry.verdict, entry.generation, dst_island
                )

    def all_entries(self) -> list[ArchiveEntry]:
        out: list[ArchiveEntry] = []
        for isl in self.islands:
            out.extend(isl.values())
        return out

    def pareto_frontier(self) -> list[ArchiveEntry]:
        """Compute non-dominated frontier over (maximize goodput, minimize p99_tpot_ms)."""
        entries = [e for e in self.all_entries() if e.verdict.telemetry is not None]
        frontier: list[ArchiveEntry] = []
        for a in entries:
            ta = a.verdict.telemetry
            assert ta is not None
            dominated = False
            for b in entries:
                tb = b.verdict.telemetry
                assert tb is not None
                if (
                    tb.goodput_tok_s >= ta.goodput_tok_s
                    and tb.p99_tpot_ms <= ta.p99_tpot_ms
                    and (tb.goodput_tok_s > ta.goodput_tok_s or tb.p99_tpot_ms < ta.p99_tpot_ms)
                ):
                    dominated = True
                    break
            if not dominated:
                frontier.append(a)
        frontier.sort(key=lambda e: e.verdict.pareto_score, reverse=True)
        return frontier

    def best_overall(self) -> ArchiveEntry | None:
        entries = self.all_entries()
        if not entries:
            return None
        return max(entries, key=lambda e: e.verdict.pareto_score)

    def _append_scratchpad(self, line: str) -> None:
        self.meta_scratchpad.append(line)
        if len(self.meta_scratchpad) > 24:
            self.meta_scratchpad = self.meta_scratchpad[-24:]
