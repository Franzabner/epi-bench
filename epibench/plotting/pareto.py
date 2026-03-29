"""
pareto.py — Pareto frontier: accuracy vs joules/token.

Generates scatter plots with Pareto frontier overlay showing
the tradeoff between task accuracy and energy cost. Points on
the frontier represent optimal surgery configurations.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import matplotlib.pyplot as plt

from epibench.calculators.epi import EPIResult
from epibench.plotting.style import apply_yosoyai_theme, GOLD, GOLD_LIGHT, TEXT_DIM


class ParetoPlotter:
    """Generate Pareto frontier plots from EPI results."""

    def __init__(self, theme: str = "dark"):
        self.results: list[EPIResult] = []
        if theme == "dark":
            apply_yosoyai_theme()
        else:
            from epibench.plotting.style import apply_light_theme
            apply_light_theme()

    def add_result(self, result: EPIResult) -> None:
        """Add a single EPI result to the plot dataset."""
        self.results.append(result)

    def add_results_from_dir(self, directory: str | Path) -> None:
        """Load all EPI result JSON files from a directory."""
        directory = Path(directory)
        for json_file in sorted(directory.glob("**/epi_*.json")):
            try:
                result = EPIResult.from_json(json_file)
                self.results.append(result)
            except (KeyError, TypeError):
                continue

    def _find_pareto_frontier(
        self, x: list[float], y: list[float],
    ) -> list[int]:
        """
        Find indices of Pareto-optimal points.
        Optimal = higher x (accuracy) AND lower y (J/token).
        """
        points = list(zip(x, y, range(len(x))))
        # Sort by x descending (higher accuracy first)
        points.sort(key=lambda p: -p[0])

        frontier_indices = []
        min_y = float("inf")
        for px, py, idx in points:
            if py < min_y:
                frontier_indices.append(idx)
                min_y = py

        return sorted(frontier_indices)

    def plot(
        self,
        x: str = "accuracy_composite",
        y: str = "joules_per_token",
        labels: str = "surgery",
        title: str = "Pareto Frontier: Accuracy vs Energy Cost",
        output: Optional[str | Path] = None,
        show: bool = False,
    ) -> None:
        """
        Generate Pareto frontier scatter plot.

        Args:
            x: Attribute name for X axis (default: accuracy_composite).
            y: Attribute name for Y axis (default: joules_per_token).
            labels: Attribute name for point labels (default: surgery).
            title: Plot title.
            output: Output file path (PNG). None = don't save.
            show: If True, display plot interactively.
        """
        if not self.results:
            raise ValueError("No results to plot. Add results first.")

        x_vals = [getattr(r, x) for r in self.results]
        y_vals = [getattr(r, y) for r in self.results]
        label_vals = [getattr(r, labels) for r in self.results]

        fig, ax = plt.subplots(figsize=(12, 8))

        # Scatter all points
        ax.scatter(x_vals, y_vals, c=GOLD, s=80, zorder=5, edgecolors="white",
                   linewidths=0.5, alpha=0.9)

        # Labels
        for xi, yi, label in zip(x_vals, y_vals, label_vals):
            ax.annotate(
                label, (xi, yi),
                textcoords="offset points", xytext=(8, 8),
                fontsize=8, color=TEXT_DIM, alpha=0.8,
            )

        # Pareto frontier
        frontier_idx = self._find_pareto_frontier(x_vals, y_vals)
        if len(frontier_idx) > 1:
            fx = [x_vals[i] for i in frontier_idx]
            fy = [y_vals[i] for i in frontier_idx]
            ax.plot(fx, fy, color=GOLD_LIGHT, linewidth=2, linestyle="--",
                    alpha=0.7, label="Pareto frontier", zorder=4)

        ax.set_xlabel("Task Accuracy (composite)")
        ax.set_ylabel("Joules per Token")
        ax.set_title(title)
        ax.legend()

        # Lower-left is ideal (low energy, but we want high accuracy)
        # Add annotation
        ax.annotate(
            "← Better EPI (lower energy, higher accuracy)",
            xy=(0.95, 0.05), xycoords="axes fraction",
            fontsize=9, color=TEXT_DIM, ha="right",
            fontstyle="italic",
        )

        if output:
            fig.savefig(output)
        if show:
            plt.show()
        plt.close(fig)
