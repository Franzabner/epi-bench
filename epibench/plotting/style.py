"""
style.py — YOSO-YAi dark theme for all epi-bench plots.

Provides consistent visual identity across all EPI research
publications. Dark background, gold accents, high contrast.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

import matplotlib.pyplot as plt
import matplotlib as mpl


# YOSO-YAi Brand Colors
GOLD = "#C9A84C"
GOLD_LIGHT = "#D4B85C"
GOLD_DARK = "#8B7D3C"
BLACK = "#0A0A0A"
DARK_BG = "#1A1A1A"
PANEL = "#252525"
GRID = "#333333"
TEXT = "#E0E0E0"
TEXT_DIM = "#999999"
WHITE = "#FFFFFF"

# Color palette for multi-series plots
PALETTE = [
    GOLD,       # Primary
    "#E87D4F",  # Warm accent
    "#5B9BD5",  # Cool accent
    "#70AD47",  # Green accent
    "#D4574E",  # Red accent
    "#9B59B6",  # Purple accent
    "#F39C12",  # Orange accent
    "#1ABC9C",  # Teal accent
]


def apply_yosoyai_theme() -> None:
    """
    Apply the YOSO-YAi dark theme to all matplotlib plots.

    Call once at the start of a plotting script. All subsequent
    plots will use the dark theme with gold accents.
    """
    plt.rcParams.update({
        # Figure
        "figure.facecolor": BLACK,
        "figure.edgecolor": BLACK,
        "figure.figsize": (12, 8),
        "figure.dpi": 150,

        # Axes
        "axes.facecolor": DARK_BG,
        "axes.edgecolor": GRID,
        "axes.labelcolor": TEXT,
        "axes.titlesize": 14,
        "axes.labelsize": 12,
        "axes.titleweight": "bold",
        "axes.grid": True,
        "axes.prop_cycle": mpl.cycler(color=PALETTE),

        # Grid
        "grid.color": GRID,
        "grid.alpha": 0.5,
        "grid.linewidth": 0.5,

        # Text
        "text.color": TEXT,
        "font.family": "sans-serif",
        "font.size": 11,

        # Ticks
        "xtick.color": TEXT_DIM,
        "ytick.color": TEXT_DIM,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,

        # Legend
        "legend.facecolor": PANEL,
        "legend.edgecolor": GRID,
        "legend.fontsize": 10,
        "legend.labelcolor": TEXT,

        # Savefig
        "savefig.facecolor": BLACK,
        "savefig.edgecolor": BLACK,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def apply_light_theme() -> None:
    """Apply a light theme suitable for print publications."""
    plt.rcParams.update({
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "axes.edgecolor": "#CCCCCC",
        "axes.labelcolor": BLACK,
        "text.color": BLACK,
        "xtick.color": BLACK,
        "ytick.color": BLACK,
        "grid.color": "#EEEEEE",
        "legend.facecolor": WHITE,
        "legend.edgecolor": "#CCCCCC",
        "legend.labelcolor": BLACK,
        "axes.prop_cycle": mpl.cycler(color=[
            "#2C3E50", "#E74C3C", "#3498DB", "#2ECC71",
            "#F39C12", "#9B59B6", "#1ABC9C", "#E67E22",
        ]),
    })
