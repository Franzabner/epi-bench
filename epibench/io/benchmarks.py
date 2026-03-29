"""
benchmarks.py — Benchmark result JSON reader/writer.

Reads and writes the standardized benchmark result format
used across all EPI research papers.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class BenchmarkResult:
    """Benchmark scores from a single evaluation run."""

    model: str = ""
    quantization: str = ""
    surgery: str = "none (baseline)"
    scores: dict = field(default_factory=dict)
    total_tokens: int = 0
    duration_seconds: float = 0.0
    hardware: str = ""
    timestamp_utc: str = ""
    metadata: dict = field(default_factory=dict)

    @classmethod
    def from_json(cls, path: Path | str) -> BenchmarkResult:
        """Load benchmark result from JSON file."""
        with open(path) as f:
            data = json.load(f)

        return cls(
            model=data.get("model", ""),
            quantization=data.get("quantization", ""),
            surgery=data.get("surgery", "none (baseline)"),
            scores=data.get("benchmarks", {}),
            total_tokens=data.get("total_tokens", 0),
            duration_seconds=data.get("duration_seconds", 0.0),
            hardware=data.get("hardware", ""),
            timestamp_utc=data.get("timestamp_utc", ""),
            metadata={
                k: v for k, v in data.items()
                if k not in {
                    "model", "quantization", "surgery", "benchmarks",
                    "total_tokens", "duration_seconds", "hardware",
                    "timestamp_utc",
                }
            },
        )

    def to_json(self, path: Path | str) -> None:
        """Save benchmark result to JSON file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "model": self.model,
            "quantization": self.quantization,
            "surgery": self.surgery,
            "benchmarks": self.scores,
            "total_tokens": self.total_tokens,
            "duration_seconds": self.duration_seconds,
            "hardware": self.hardware,
            "timestamp_utc": self.timestamp_utc,
        }
        data.update(self.metadata)

        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def get_score(self, benchmark_name: str, default: float = 0.0) -> float:
        """Get a specific benchmark score by name."""
        return self.scores.get(benchmark_name, default)
