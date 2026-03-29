"""
power_timeline.py — Per-node power draw over time.

Plots the power draw of each cluster node during an inference
run. Useful for identifying power patterns, thermal throttling,
and per-node load distribution.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt

from epibench.io.traces import PowerTrace
from epibench.plotting.style import apply_yosoyai_theme, PALETTE, GOLD, TEXT_DIM


class PowerTimeline:
    """Generate per-node power timeline plots."""

    def __init__(self, theme: str = "dark"):
        if theme == "dark":
            apply_yosoyai_theme()

    def plot(
        self,
        trace: PowerTrace,
        title: str = "Cluster Power Draw Over Time",
        output: Optional[str | Path] = None,
        show: bool = False,
    ) -> None:
        """
        Plot per-node watts over time with cluster total.

        Args:
            trace: PowerTrace from epi-meter.
            title: Plot title.
            output: Output file path.
            show: Display interactively.
        """
        if trace.is_empty:
            raise ValueError("Power trace is empty.")

        df = trace.dataframe
        fig, ax = plt.subplots(figsize=(14, 7))

        # Plot per-node power
        for i, (node_id, group) in enumerate(df.groupby("node_id")):
            group = group.sort_values("timestamp_ms")
            time_s = group["timestamp_ms"] / 1000.0
            color = PALETTE[i % len(PALETTE)]
            ax.plot(time_s, group["watts_rms"], color=color,
                    linewidth=1, alpha=0.8, label=f"Node {node_id}")

        # Plot cluster total as thick line
        cluster = df.groupby("timestamp_ms")["watts_rms"].sum().reset_index()
        cluster = cluster.sort_values("timestamp_ms")
        time_s = cluster["timestamp_ms"] / 1000.0
        ax.plot(time_s, cluster["watts_rms"], color=GOLD,
                linewidth=2.5, alpha=0.9, label="Cluster Total")

        ax.set_xlabel("Time (seconds)")
        ax.set_ylabel("Power (watts)")
        ax.set_title(title)
        ax.legend(loc="upper right")

        # Summary annotation
        summary = (
            f"Avg: {trace.avg_watts:.1f}W | "
            f"Peak: {trace.peak_watts:.1f}W | "
            f"Duration: {trace.duration_seconds:.0f}s | "
            f"Energy: {trace.total_joules:.0f}J"
        )
        ax.annotate(
            summary, xy=(0.02, 0.02), xycoords="axes fraction",
            fontsize=9, color=TEXT_DIM, fontstyle="italic",
        )

        if output:
            fig.savefig(output)
        if show:
            plt.show()
        plt.close(fig)
