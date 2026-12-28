"""Red-Team Adversarial Chaos Fuzzer (RQGM-inspired Co-Evolution).

Evolves extreme concurrent MoE + KV traffic conflict patterns designed to expose
head-of-line blocking, warp/stream races, and P99 tail latency spikes in the
Blue-team scheduler archive.
"""

from __future__ import annotations

import random
from dataclasses import replace

from specs.contract import TrafficWorkload


class RedTeamChaosFuzzer:
    """Maintains an evolving population of adversarial dual-traffic workloads."""

    def __init__(self, seed: int = 42) -> None:
        self.rng = random.Random(seed)
        self.archive: list[tuple[float, TrafficWorkload]] = [
            (
                0.5,
                TrafficWorkload(
                    workload_id="red_seed_burst64k",
                    kv_context_len_k=64,
                    kv_burst_rate_gbps=240.0,
                    moe_zipf_skew=1.35,
                    moe_msg_kb=16,
                    stream_preemption_jitter=0.45,
                    concurrent_streams=16,
                ),
            ),
            (
                0.5,
                TrafficWorkload(
                    workload_id="red_seed_skew_moe",
                    kv_context_len_k=32,
                    kv_burst_rate_gbps=200.0,
                    moe_zipf_skew=1.65,
                    moe_msg_kb=8,
                    stream_preemption_jitter=0.60,
                    concurrent_streams=24,
                ),
            ),
        ]
        self._counter = 0

    def sample_and_mutate(self) -> TrafficWorkload:
        """Select a high-potency adversarial parent and mutate toward harsher conflict."""
        self.archive.sort(key=lambda x: x[0], reverse=True)
        _, parent = self.archive[self.rng.randrange(0, min(3, len(self.archive)))]
        self._counter += 1
        return replace(
            parent,
            workload_id=f"red_chaos_{self._counter:04d}",
            kv_context_len_k=self.rng.choice([32, 64, 96, 128]),
            kv_burst_rate_gbps=round(min(360.0, max(120.0, parent.kv_burst_rate_gbps + self.rng.uniform(-30, 45))), 1),
            moe_zipf_skew=round(min(2.1, max(1.05, parent.moe_zipf_skew + self.rng.uniform(-0.1, 0.2))), 2),
            moe_msg_kb=self.rng.choice([4, 8, 16, 32]),
            stream_preemption_jitter=round(min(0.95, max(0.15, parent.stream_preemption_jitter + self.rng.uniform(-0.1, 0.2))), 2),
            concurrent_streams=self.rng.choice([12, 16, 24, 32]),
        )

    def record_attack_potency(self, workload: TrafficWorkload, potency_score: float) -> None:
        """Retain workloads that successfully stressed P99 latency or exposed concurrency bugs."""
        self.archive.append((potency_score, workload))
        self.archive.sort(key=lambda x: x[0], reverse=True)
        self.archive = self.archive[:8]
