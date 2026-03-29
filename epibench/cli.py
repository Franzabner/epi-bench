"""
cli.py — Command-line interface for epi-bench.

Provides commands for calculating EPI, generating plots,
monitoring the epi-meter, and validating submissions.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from epibench import __version__


def cmd_calculate(args: argparse.Namespace) -> None:
    """Calculate EPI from power trace and benchmark files."""
    from epibench import EPICalculator, PowerTrace, BenchmarkResult

    trace = PowerTrace.from_csv(args.trace)
    benchmark = BenchmarkResult.from_json(args.benchmark)

    calc = EPICalculator()
    result = calc.calculate(
        trace, benchmark,
        model=args.model or benchmark.model,
        quantization=args.quantization or benchmark.quantization,
        surgery=args.surgery or benchmark.surgery,
        hardware=args.hardware,
    )

    print(f"EPI:          {result.epi:.6f}")
    print(f"J/Token:      {result.joules_per_token:.6f}")
    print(f"Accuracy:     {result.accuracy_composite:.4f}")
    print(f"Total Energy: {result.total_joules:.2f} J ({result.kwh:.6f} kWh)")
    print(f"Total Tokens: {result.total_tokens}")
    print(f"Avg Power:    {result.avg_watts:.2f} W")
    print(f"Peak Power:   {result.peak_watts:.2f} W")
    print(f"Duration:     {result.duration_seconds:.1f} s")

    if args.output:
        result.to_json(args.output)
        print(f"\nResult saved to: {args.output}")


def cmd_validate(args: argparse.Namespace) -> None:
    """Validate a community submission directory."""
    submission_dir = Path(args.submission)

    checks = {
        "Power trace CSV": list(submission_dir.glob("power_trace_*.csv")),
        "Benchmark JSON": list(submission_dir.glob("benchmark_*.json")),
        "EPI result JSON": list(submission_dir.glob("epi_*.json")),
        "README": list(submission_dir.glob("README*")),
    }

    all_pass = True
    for name, files in checks.items():
        if files:
            print(f"  PASS  {name}: {len(files)} file(s) found")
        else:
            print(f"  FAIL  {name}: not found")
            all_pass = False

    if all_pass:
        print("\n  Ready for submission.")
    else:
        print("\n  Submission incomplete. See format requirements in README.")
        sys.exit(1)


def cmd_version(args: argparse.Namespace) -> None:
    """Print version."""
    print(f"epi-bench {__version__}")


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="epi-bench",
        description="Tooling for Energy Per Intelligence Research",
    )
    parser.add_argument("--version", action="store_true", help="Show version")

    subparsers = parser.add_subparsers(dest="command")

    # calculate
    calc_parser = subparsers.add_parser("calculate", help="Calculate EPI")
    calc_parser.add_argument("--trace", required=True, help="Power trace CSV")
    calc_parser.add_argument("--benchmark", required=True, help="Benchmark JSON")
    calc_parser.add_argument("--model", help="Model name")
    calc_parser.add_argument("--quantization", help="Quantization method")
    calc_parser.add_argument("--surgery", default="none (baseline)")
    calc_parser.add_argument("--hardware", default="4x Pi 5 16GB (distributed-llama)")
    calc_parser.add_argument("--output", help="Output JSON path")

    # validate
    val_parser = subparsers.add_parser("validate", help="Validate submission")
    val_parser.add_argument("--submission", required=True, help="Submission directory")

    # Parse and dispatch
    args = parser.parse_args()

    if args.version:
        cmd_version(args)
    elif args.command == "calculate":
        cmd_calculate(args)
    elif args.command == "validate":
        cmd_validate(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
