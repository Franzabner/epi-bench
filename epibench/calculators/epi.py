"""
epi.py — Core EPI calculation.

EPI = Joules per Token / Task Accuracy

This is the canonical implementation used across all EPI research papers.
Paper-specific scripts import from here.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional
import json
from pathlib import Path

from epibench.calculators.composite import CompositeScorer
from epibench.calculators.energy import integrate_energy
from epibench.io.traces import PowerTrace
from epibench.io.benchmarks import BenchmarkResult


@dataclass
class EPIResult:
    """Complete EPI calculation result."""

    # Core metric
    epi: float                      # J/T ÷ A (lower is better)
    joules_per_token: float         # Energy numerator
    accuracy_composite: float       # Accuracy denominator

    # Energy details
    total_joules: float
    total_tokens: int
    avg_watts: float
    peak_watts: float
    duration_seconds: float
    kwh: float

    # Context
    model: str = ""
    quantization: str = ""
    surgery: str = "none (baseline)"
    hardware: str = "4x Pi 5 16GB (distributed-llama)"

    # Detailed scores
    benchmarks: dict = field(default_factory=dict)
    metadata: dict = field(default_factory=dict)

    def to_json(self, path: Path | str) -> None:
        """Save result to JSON file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(asdict(self), f, indent=2)

    @classmethod
    def from_json(cls, path: Path | str) -> EPIResult:
        """Load result from JSON file."""
        with open(path) as f:
            data = json.load(f)
        return cls(**data)


class EPICalculator:
    """
    Calculate Energy Per Intelligence from power traces and benchmarks.

    EPI = J/T ÷ A

    Where:
        J/T = total_joules / total_tokens
        A   = composite accuracy score (0–1)
    """

    def __init__(self, scorer: Optional[CompositeScorer] = None):
        self.scorer = scorer or CompositeScorer()

    def calculate(
        self,
        trace: PowerTrace,
        benchmark: BenchmarkResult,
        model: str = "",
        quantization: str = "",
        surgery: str = "none (baseline)",
        hardware: str = "4x Pi 5 16GB (distributed-llama)",
        metadata: Optional[dict] = None,
    ) -> EPIResult:
        """
        Calculate EPI from a power trace and benchmark result.

        Args:
            trace: Power trace from epi-meter.
            benchmark: Benchmark scores from evaluation run.
            model: Model identifier.
            quantization: Quantization method.
            surgery: Surgery description.
            hardware: Hardware description.
            metadata: Additional run metadata.

        Returns:
            EPIResult with all computed values.

        Raises:
            ValueError: If tokens is zero or accuracy is zero.
        """
        # Energy integration
        energy = integrate_energy(trace)
        total_joules = energy["total_joules"]

        # Tokens
        total_tokens = benchmark.total_tokens
        if total_tokens == 0:
            raise ValueError("Cannot calculate EPI: zero tokens generated")

        # Joules per token
        jpt = total_joules / total_tokens

        # Composite accuracy
        accuracy = self.scorer.score(benchmark)
        if accuracy == 0:
            raise ValueError("Cannot calculate EPI: zero accuracy")

        # EPI
        epi = jpt / accuracy

        return EPIResult(
            epi=epi,
            joules_per_token=jpt,
            accuracy_composite=accuracy,
            total_joules=total_joules,
            total_tokens=total_tokens,
            avg_watts=energy["avg_watts"],
            peak_watts=energy["peak_watts"],
            duration_seconds=energy["duration_seconds"],
            kwh=total_joules / 3_600_000,
            model=model,
            quantization=quantization,
            surgery=surgery,
            hardware=hardware,
            benchmarks=benchmark.scores,
            metadata=metadata or {},
        )
