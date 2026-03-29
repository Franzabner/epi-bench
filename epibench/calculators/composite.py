"""
composite.py — Composite accuracy scoring with configurable weights.

Combines multiple benchmark scores into a single accuracy value
for the EPI denominator.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from typing import Optional

from epibench.io.benchmarks import BenchmarkResult


DEFAULT_WEIGHTS = {
    "mmlu": 1 / 3,
    "arc_challenge": 1 / 3,
    "hellaswag": 1 / 3,
}

# Mapping from benchmark suite names to score keys
SUITE_KEY_MAP = {
    "mmlu": "mmlu_5shot",
    "arc_challenge": "arc_challenge_25shot",
    "hellaswag": "hellaswag_10shot",
}


class CompositeScorer:
    """
    Weighted composite accuracy scorer.

    Default: equal weighting (1/3 each for MMLU, ARC-Challenge, HellaSwag).
    Custom weights can be provided for domain-specific analysis.
    """

    def __init__(self, weights: Optional[dict[str, float]] = None):
        self.weights = weights or DEFAULT_WEIGHTS.copy()

        # Normalize weights to sum to 1.0
        total = sum(self.weights.values())
        if total > 0:
            self.weights = {k: v / total for k, v in self.weights.items()}

    def score(self, benchmark: BenchmarkResult) -> float:
        """
        Calculate weighted composite accuracy score.

        Args:
            benchmark: BenchmarkResult with individual scores.

        Returns:
            Composite accuracy in [0, 1].
        """
        composite = 0.0
        for suite_name, weight in self.weights.items():
            score_key = SUITE_KEY_MAP.get(suite_name, suite_name)
            score = benchmark.scores.get(score_key, 0.0)
            composite += weight * score

        return composite
