"""
epi_bars.py — EPI comparison bar charts.

Generates bar charts comparing EPI values across models
or surgery configurations. Sorted by EPI (best first).

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np

from epibench.calculators.epi import EPIResult
from epibench.plotting.style import apply_yosoyai_theme, GOLD, GOLD_DARK, TEXT_DIM


class EPIBarChart:
    """Generate EPI comparison bar charts."""

    def __init__(self, theme: str = "dark"):
        self.results: list[EPIResult] = []
        if theme == "dark":
            apply_yosoyai_theme()

    def add_result(self, result: EPIResult) -> None:
        self.results.append(result)

    def add_results_from_dir(self, directory: str | Path) -> None:
        directory = Path(directory)
        for json_file in sorted(directory.glob("**/epi_*.json")):
            try:
                self.results.append(EPIResult.from_json(json_file))
            except (KeyError, TypeError):
                continue

    def plot(
        self,
        sort_by: str = "epi",
        title: str = "EPI Comparison",
        output: Optional[str | Path] = None,
        show: bool = False,
    ) -> None:
        """Generate sorted bar chart of EPI values."""
        if not self.results:
            raise ValueError("No results to plot.")

        # Sort by EPI (lowest/best first)
        sorted_results = sorted(self.results, key=lambda r: getattr(r, sort_by))

        labels = [f"{r.model}\n{r.surgery}" for r in sorted_results]
        epi_vals = [r.epi for r in sorted_results]
        jpt_vals = [r.joules_per_token for r in sorted_results]
        acc_vals = [r.accuracy_composite for r in sorted_results]

        fig, ax = plt.subplots(figsize=(max(10, len(labels) * 1.5), 8))

        x = np.arange(len(labels))
        bars = ax.bar(x, epi_vals, color=GOLD, edgecolor=GOLD_DARK, linewidth=0.5)

        # Annotate each bar with J/T and accuracy
        for i, (bar, jpt, acc) in enumerate(zip(bars, jpt_vals, acc_vals)):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(epi_vals) * 0.02,
                f"J/T={jpt:.3f}\nA={acc:.3f}",
                ha="center", va="bottom", fontsize=8, color=TEXT_DIM,
            )

        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9)
        ax.set_ylabel("EPI (lower is better)")
        ax.set_title(title)

        if output:
            fig.savefig(output)
        if show:
            plt.show()
        plt.close(fig)
