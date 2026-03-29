"""
suites.py — Benchmark suite definitions.

Defines the standardized benchmark suites used across all
EPI research papers: MMLU, ARC-Challenge, HellaSwag.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from dataclasses import dataclass


@dataclass
class BenchmarkSuite:
    """Definition of a benchmark suite."""
    name: str           # Machine-readable name
    display_name: str   # Human-readable name
    shots: int          # Number of few-shot examples
    measures: str       # What it evaluates
    score_key: str      # Key in benchmark JSON


# Standard EPI benchmark suites
MMLU = BenchmarkSuite(
    name="mmlu_5shot",
    display_name="MMLU (5-shot)",
    shots=5,
    measures="Broad knowledge across 57 academic domains",
    score_key="mmlu_5shot",
)

ARC_CHALLENGE = BenchmarkSuite(
    name="arc_challenge_25shot",
    display_name="ARC-Challenge (25-shot)",
    shots=25,
    measures="Grade-school science reasoning",
    score_key="arc_challenge_25shot",
)

HELLASWAG = BenchmarkSuite(
    name="hellaswag_10shot",
    display_name="HellaSwag (10-shot)",
    shots=10,
    measures="Commonsense natural language inference",
    score_key="hellaswag_10shot",
)

# Default suite set
DEFAULT_SUITES = [MMLU, ARC_CHALLENGE, HELLASWAG]
