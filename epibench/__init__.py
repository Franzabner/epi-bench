"""
epi-bench — Tooling for Energy Per Intelligence Research.

Calculate EPI, plot Pareto frontiers, log power traces, run benchmarks.
Shared tooling across all EPI research papers.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

__version__ = "0.1.0"
__author__ = "Francisco Abner"

from epibench.calculators.epi import EPICalculator, EPIResult
from epibench.io.traces import PowerTrace
from epibench.io.benchmarks import BenchmarkResult

__all__ = [
    "EPICalculator",
    "EPIResult",
    "PowerTrace",
    "BenchmarkResult",
]
