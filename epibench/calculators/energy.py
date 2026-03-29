"""
energy.py — Energy integration from power traces.

Integrates instantaneous power readings over time to calculate
total energy consumption in joules. Uses trapezoidal integration
for accuracy between sample points.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from epibench.io.traces import PowerTrace


def integrate_energy(trace: PowerTrace) -> dict:
    """
    Integrate power over time to calculate total energy.

    Uses trapezoidal integration across all nodes.
    E = integral(P(t) dt) for each node, summed.

    Args:
        trace: Power trace with timestamped per-node watts.

    Returns:
        Dict with:
            total_joules: Total energy in joules (all nodes)
            per_node_joules: Dict of node_id -> joules
            avg_watts: Average power across all nodes
            peak_watts: Maximum instantaneous total power
            duration_seconds: Total trace duration
    """
    if trace.is_empty:
        return {
            "total_joules": 0.0,
            "per_node_joules": {},
            "avg_watts": 0.0,
            "peak_watts": 0.0,
            "duration_seconds": 0.0,
        }

    df = trace.dataframe

    # Group by node for per-node energy calculation
    per_node_joules = {}
    for node_id, group in df.groupby("node_id"):
        group = group.sort_values("timestamp_ms")
        times_s = group["timestamp_ms"].values / 1000.0
        watts = group["watts_rms"].values

        # Trapezoidal integration: E = sum((t[i+1] - t[i]) * (P[i] + P[i+1]) / 2)
        if len(times_s) > 1:
            dt = times_s[1:] - times_s[:-1]
            avg_power = (watts[1:] + watts[:-1]) / 2.0
            joules = float((dt * avg_power).sum())
        else:
            joules = 0.0

        per_node_joules[int(node_id)] = joules

    total_joules = sum(per_node_joules.values())

    # Duration
    duration_seconds = (df["timestamp_ms"].max() - df["timestamp_ms"].min()) / 1000.0

    # Average and peak power (cluster-wide per timestamp)
    cluster_power = df.groupby("timestamp_ms")["watts_rms"].sum()
    avg_watts = float(cluster_power.mean()) if len(cluster_power) > 0 else 0.0
    peak_watts = float(cluster_power.max()) if len(cluster_power) > 0 else 0.0

    return {
        "total_joules": total_joules,
        "per_node_joules": per_node_joules,
        "avg_watts": avg_watts,
        "peak_watts": peak_watts,
        "duration_seconds": duration_seconds,
    }
