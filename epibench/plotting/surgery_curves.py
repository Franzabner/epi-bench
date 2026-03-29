"""
surgery_curves.py — EPI vs surgery parameter plots.

Plots EPI as a function of a surgery parameter (e.g., number of
experts dropped, percentage of heads pruned, quantization bits).
Identifies the knee point — the optimal surgery depth.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np

from epibench.calculators.epi import EPIResult
from epibench.plotting.style import apply_yosoyai_theme, GOLD, GOLD_LIGHT, TEXT_DIM


class SurgeryCurve:
    """Plot EPI vs surgery parameter to find optimal operating point."""

    def __init__(self, theme: str = "dark"):
        self.results: list[EPIResult] = []
        if theme == "dark":
            apply_yosoyai_theme()

    def add_result(self, result: EPIResult, param_value: float) -> None:
        """Add result with its surgery parameter value."""
        result.metadata["surgery_param"] = param_value
        self.results.append(result)

    def plot(
        self,
        param_name: str = "Surgery Parameter",
        title: str = "EPI vs Surgery Depth",
        output: Optional[str | Path] = None,
        show: bool = False,
    ) -> None:
        """
        Plot EPI curve vs surgery parameter.

        Identifies the minimum EPI point (optimal surgery depth).
        """
        if not self.results:
            raise ValueError("No results to plot.")

        # Sort by surgery parameter
        sorted_results = sorted(
            self.results,
            key=lambda r: r.metadata.get("surgery_param", 0),
        )

        x_vals = [r.metadata.get("surgery_param", 0) for r in sorted_results]
        epi_vals = [r.epi for r in sorted_results]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10),
                                        height_ratios=[2, 1], sharex=True)

        # Top: EPI curve
        ax1.plot(x_vals, epi_vals, color=GOLD, linewidth=2, marker="o",
                 markersize=8, markeredgecolor="white", markeredgewidth=0.5)

        # Mark minimum EPI
        min_idx = int(np.argmin(epi_vals))
        ax1.scatter([x_vals[min_idx]], [epi_vals[min_idx]],
                    color="white", s=150, zorder=10, edgecolors=GOLD,
                    linewidths=2, label=f"Best EPI: {epi_vals[min_idx]:.4f}")

        ax1.set_ylabel("EPI (lower is better)")
        ax1.set_title(title)
        ax1.legend()

        # Bottom: Accuracy and J/Token on same axis (dual y)
        acc_vals = [r.accuracy_composite for r in sorted_results]
        jpt_vals = [r.joules_per_token for r in sorted_results]

        ax2.plot(x_vals, acc_vals, color="#5B9BD5", linewidth=1.5,
                 marker="s", markersize=5, label="Accuracy")
        ax2.set_ylabel("Accuracy", color="#5B9BD5")

        ax2b = ax2.twinx()
        ax2b.plot(x_vals, jpt_vals, color="#E87D4F", linewidth=1.5,
                  marker="^", markersize=5, label="J/Token")
        ax2b.set_ylabel("J/Token", color="#E87D4F")

        ax2.set_xlabel(param_name)

        # Combined legend
        lines1, labels1 = ax2.get_legend_handles_labels()
        lines2, labels2 = ax2b.get_legend_handles_labels()
        ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper right")

        fig.tight_layout()

        if output:
            fig.savefig(output)
        if show:
            plt.show()
        plt.close(fig)
