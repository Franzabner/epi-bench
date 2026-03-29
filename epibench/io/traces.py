"""
traces.py — Power trace CSV reader/writer.

Reads the standardized epi-meter power trace CSV format and provides
structured access to per-node, per-timestamp power data.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import pandas as pd


CSV_COLUMNS = [
    "timestamp_ms",
    "node_id",
    "watts_rms",
    "volts_rms",
    "amps_rms",
    "power_factor",
]


@dataclass
class PowerTrace:
    """
    Structured representation of an epi-meter power trace.

    Holds per-node, per-timestamp power measurements loaded
    from the standardized CSV format.
    """

    dataframe: pd.DataFrame
    source_path: Optional[str] = None

    @classmethod
    def from_csv(cls, path: Path | str) -> PowerTrace:
        """Load power trace from CSV file."""
        path = Path(path)
        df = pd.read_csv(
            path,
            dtype={
                "timestamp_ms": int,
                "node_id": int,
                "watts_rms": float,
                "volts_rms": float,
                "amps_rms": float,
                "power_factor": float,
            },
        )
        # Validate columns
        missing = set(CSV_COLUMNS) - set(df.columns)
        if missing:
            raise ValueError(f"Power trace CSV missing columns: {missing}")

        return cls(dataframe=df, source_path=str(path))

    @classmethod
    def from_dataframe(cls, df: pd.DataFrame) -> PowerTrace:
        """Create PowerTrace from an existing DataFrame."""
        return cls(dataframe=df)

    def to_csv(self, path: Path | str) -> None:
        """Export power trace to CSV file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.dataframe.to_csv(path, index=False, float_format="%.3f")

    @property
    def is_empty(self) -> bool:
        return len(self.dataframe) == 0

    @property
    def num_samples(self) -> int:
        return len(self.dataframe)

    @property
    def num_channels(self) -> int:
        if self.is_empty:
            return 0
        return self.dataframe["node_id"].nunique()

    @property
    def duration_seconds(self) -> float:
        if self.is_empty:
            return 0.0
        return (
            self.dataframe["timestamp_ms"].max()
            - self.dataframe["timestamp_ms"].min()
        ) / 1000.0

    @property
    def total_joules(self) -> float:
        """Quick energy estimate (sum of watts * sample interval)."""
        from epibench.calculators.energy import integrate_energy
        return integrate_energy(self)["total_joules"]

    @property
    def avg_watts(self) -> float:
        if self.is_empty:
            return 0.0
        cluster = self.dataframe.groupby("timestamp_ms")["watts_rms"].sum()
        return float(cluster.mean())

    @property
    def peak_watts(self) -> float:
        if self.is_empty:
            return 0.0
        cluster = self.dataframe.groupby("timestamp_ms")["watts_rms"].sum()
        return float(cluster.max())

    @property
    def per_node_joules(self) -> dict[int, float]:
        from epibench.calculators.energy import integrate_energy
        return integrate_energy(self)["per_node_joules"]
