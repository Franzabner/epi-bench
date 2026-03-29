"""
test_epi_calculator.py — Tests for the core EPI calculation.

Verifies EPI = J/T ÷ A with known values.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

import pytest
import pandas as pd

from epibench.calculators.epi import EPICalculator, EPIResult
from epibench.calculators.composite import CompositeScorer
from epibench.io.traces import PowerTrace
from epibench.io.benchmarks import BenchmarkResult


def make_trace(watts: float, duration_s: float, nodes: int = 4) -> PowerTrace:
    """Create a synthetic power trace for testing."""
    samples_per_node = int(duration_s)  # 1 sample per second
    rows = []
    for t in range(samples_per_node):
        for n in range(nodes):
            rows.append({
                "timestamp_ms": t * 1000,
                "node_id": n,
                "watts_rms": watts,
                "volts_rms": 120.0,
                "amps_rms": watts / 120.0,
                "power_factor": 1.0,
            })
    return PowerTrace(dataframe=pd.DataFrame(rows))


def make_benchmark(
    mmlu: float = 0.6,
    arc: float = 0.5,
    hellaswag: float = 0.7,
    tokens: int = 1000,
) -> BenchmarkResult:
    """Create a synthetic benchmark result for testing."""
    return BenchmarkResult(
        model="test-model",
        scores={
            "mmlu_5shot": mmlu,
            "arc_challenge_25shot": arc,
            "hellaswag_10shot": hellaswag,
        },
        total_tokens=tokens,
    )


def test_basic_epi():
    """EPI = J/T ÷ A with known values."""
    # 10W per node × 4 nodes × 100s = 4000 J total
    # 1000 tokens → J/T = 4.0
    # Accuracy composite = (0.6 + 0.5 + 0.7) / 3 = 0.6
    # EPI = 4.0 / 0.6 = 6.667
    trace = make_trace(watts=10.0, duration_s=100, nodes=4)
    bench = make_benchmark(mmlu=0.6, arc=0.5, hellaswag=0.7, tokens=1000)

    calc = EPICalculator()
    result = calc.calculate(trace, bench, model="test")

    assert result.joules_per_token == pytest.approx(4.0, rel=0.05)
    assert result.accuracy_composite == pytest.approx(0.6, rel=0.01)
    assert result.epi == pytest.approx(6.667, rel=0.05)


def test_zero_tokens_raises():
    """Zero tokens should raise ValueError."""
    trace = make_trace(watts=10.0, duration_s=10)
    bench = make_benchmark(tokens=0)

    calc = EPICalculator()
    with pytest.raises(ValueError, match="zero tokens"):
        calc.calculate(trace, bench)


def test_zero_accuracy_raises():
    """Zero accuracy should raise ValueError."""
    trace = make_trace(watts=10.0, duration_s=10)
    bench = make_benchmark(mmlu=0.0, arc=0.0, hellaswag=0.0, tokens=100)

    calc = EPICalculator()
    with pytest.raises(ValueError, match="zero accuracy"):
        calc.calculate(trace, bench)


def test_custom_weights():
    """Custom benchmark weights change the composite accuracy."""
    bench = make_benchmark(mmlu=1.0, arc=0.0, hellaswag=0.0, tokens=100)

    # Equal weights: accuracy = 0.333
    default_scorer = CompositeScorer()
    assert default_scorer.score(bench) == pytest.approx(1 / 3, rel=0.01)

    # MMLU only: accuracy = 1.0
    mmlu_scorer = CompositeScorer(weights={"mmlu": 1.0, "arc_challenge": 0.0, "hellaswag": 0.0})
    assert mmlu_scorer.score(bench) == pytest.approx(1.0, rel=0.01)


def test_lower_epi_is_better():
    """Model with same energy but higher accuracy has lower (better) EPI."""
    trace = make_trace(watts=10.0, duration_s=100, nodes=4)

    bench_good = make_benchmark(mmlu=0.8, arc=0.8, hellaswag=0.8, tokens=1000)
    bench_bad = make_benchmark(mmlu=0.4, arc=0.4, hellaswag=0.4, tokens=1000)

    calc = EPICalculator()
    result_good = calc.calculate(trace, bench_good)
    result_bad = calc.calculate(trace, bench_bad)

    assert result_good.epi < result_bad.epi


def test_result_json_roundtrip(tmp_path):
    """EPIResult can be saved to JSON and loaded back."""
    trace = make_trace(watts=10.0, duration_s=100)
    bench = make_benchmark(tokens=1000)

    calc = EPICalculator()
    result = calc.calculate(trace, bench, model="test")

    json_path = tmp_path / "test_result.json"
    result.to_json(json_path)
    loaded = EPIResult.from_json(json_path)

    assert loaded.epi == pytest.approx(result.epi, rel=0.001)
    assert loaded.model == result.model
