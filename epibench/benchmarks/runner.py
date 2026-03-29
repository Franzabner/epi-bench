"""
runner.py — Benchmark suite runner.

Triggers the standardized benchmark suite on the Pi cluster
via SSH and collects results. Coordinates with the epi-meter
recording window.

Status: Skeleton — requires Pi cluster and distributed-llama
        to be operational.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from typing import Optional

from epibench.io.benchmarks import BenchmarkResult
from epibench.benchmarks.suites import DEFAULT_SUITES, BenchmarkSuite


class BenchmarkRunner:
    """
    Run standardized benchmarks on the Pi cluster.

    Connects to the Orchestrator Pi via SSH, triggers benchmark
    runs on the distributed-llama cluster, and collects results.
    """

    def __init__(
        self,
        host: str = "orchestrator.local",
        user: str = "pi",
        cluster_nodes: int = 4,
        inference_engine: str = "distributed-llama",
    ):
        self.host = host
        self.user = user
        self.cluster_nodes = cluster_nodes
        self.inference_engine = inference_engine

    def run(
        self,
        model: str,
        quantization: str = "Q4_K_M",
        surgery: str = "none (baseline)",
        suites: Optional[list[str]] = None,
    ) -> BenchmarkResult:
        """
        Run benchmark suites on the Pi cluster.

        Args:
            model: Model identifier (must be loaded on cluster).
            quantization: Quantization method.
            surgery: Surgery description.
            suites: List of suite names to run (default: all 3).

        Returns:
            BenchmarkResult with scores and token counts.
        """
        # TODO: Implement SSH-based benchmark execution
        # 1. SSH to Orchestrator
        # 2. Verify model is loaded (serving verifier)
        # 3. Run each benchmark suite
        # 4. Collect scores and token counts
        # 5. Return BenchmarkResult
        raise NotImplementedError(
            "Benchmark runner requires operational Pi cluster "
            "and distributed-llama (expected May 2026)"
        )

    def verify_model_loaded(self, model: str) -> bool:
        """Check if a model is loaded and serving on the cluster."""
        raise NotImplementedError("Pending Pi cluster availability")
