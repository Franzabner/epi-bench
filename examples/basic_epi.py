"""
basic_epi.py — Calculate EPI from sample data.

This example demonstrates the core EPI calculation workflow
using synthetic placeholder data. Replace with real epi-meter
traces and benchmark results when available.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

import pandas as pd
from epibench import EPICalculator, PowerTrace, BenchmarkResult


def main():
    # --- Create synthetic power trace ---
    # Simulates 4 Pi nodes drawing ~12W each for 300 seconds
    rows = []
    for t_ms in range(0, 300_000, 1000):  # 1 sample per second
        for node in range(4):
            rows.append({
                "timestamp_ms": t_ms,
                "node_id": node,
                "watts_rms": 11.5 + node * 0.5,  # 11.5, 12.0, 12.5, 13.0 W
                "volts_rms": 121.3,
                "amps_rms": (11.5 + node * 0.5) / 121.3,
                "power_factor": 0.997,
            })

    trace = PowerTrace(dataframe=pd.DataFrame(rows))

    print(f"Power Trace:")
    print(f"  Duration:  {trace.duration_seconds:.0f} s")
    print(f"  Avg Power: {trace.avg_watts:.1f} W (cluster)")
    print(f"  Peak Power:{trace.peak_watts:.1f} W (cluster)")
    print(f"  Channels:  {trace.num_channels}")
    print(f"  Samples:   {trace.num_samples}")
    print()

    # --- Create synthetic benchmark result ---
    benchmark = BenchmarkResult(
        model="qwen3-30b-a3b",
        quantization="Q4_K_M",
        surgery="none (baseline)",
        scores={
            "mmlu_5shot": 0.62,
            "arc_challenge_25shot": 0.55,
            "hellaswag_10shot": 0.71,
        },
        total_tokens=5000,
        duration_seconds=300.0,
        hardware="4x Pi 5 16GB (distributed-llama)",
    )

    print(f"Benchmark Result:")
    print(f"  Model:     {benchmark.model}")
    print(f"  Tokens:    {benchmark.total_tokens}")
    for name, score in benchmark.scores.items():
        print(f"  {name}: {score:.3f}")
    print()

    # --- Calculate EPI ---
    calc = EPICalculator()
    result = calc.calculate(
        trace, benchmark,
        model=benchmark.model,
        quantization=benchmark.quantization,
    )

    print(f"EPI Result:")
    print(f"  EPI:          {result.epi:.6f}  (lower is better)")
    print(f"  J/Token:      {result.joules_per_token:.6f}")
    print(f"  Accuracy:     {result.accuracy_composite:.4f}")
    print(f"  Total Energy: {result.total_joules:.2f} J")
    print(f"  Total kWh:    {result.kwh:.6f}")
    print()

    # --- Save result ---
    output_path = "example_epi_result.json"
    result.to_json(output_path)
    print(f"Result saved to: {output_path}")


if __name__ == "__main__":
    main()
