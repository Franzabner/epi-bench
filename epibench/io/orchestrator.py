"""
orchestrator.py — SSH client for Orchestrator Pi SQLite queries.

Connects to the Orchestrator Pi over SSH, queries the telemetry
SQLite database, and returns power traces as PowerTrace objects.

Requires: paramiko (pip install epi-bench[ssh])

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

import io
import csv
from typing import Optional

import pandas as pd

from epibench.io.traces import PowerTrace


DEFAULT_HOST = "orchestrator.local"
DEFAULT_USER = "pi"
DEFAULT_DB_PATH = "/home/pi/factory/telemetry.db"
DEFAULT_TABLE = "epi_power_traces"


class OrchestratorClient:
    """
    SSH client for querying power traces from the Orchestrator Pi.

    The Orchestrator Pi logs epi-meter JSON telemetry to a SQLite
    database. This client SSHs in, runs a query, and returns
    the data as a PowerTrace.
    """

    def __init__(
        self,
        host: str = DEFAULT_HOST,
        user: str = DEFAULT_USER,
        db_path: str = DEFAULT_DB_PATH,
        table: str = DEFAULT_TABLE,
    ):
        self.host = host
        self.user = user
        self.db_path = db_path
        self.table = table

    def get_power_trace(
        self,
        start_utc: Optional[str] = None,
        end_utc: Optional[str] = None,
        last_minutes: Optional[int] = None,
    ) -> PowerTrace:
        """
        Query power trace data from the Orchestrator SQLite database.

        Args:
            start_utc: Start time (ISO format). Mutually exclusive with last_minutes.
            end_utc: End time (ISO format).
            last_minutes: Get the last N minutes of data.

        Returns:
            PowerTrace with queried data.
        """
        try:
            import paramiko
        except ImportError:
            raise ImportError(
                "paramiko is required for SSH access. "
                "Install with: pip install epi-bench[ssh]"
            )

        # Build SQL query
        if last_minutes:
            where = f"WHERE timestamp_utc >= datetime('now', '-{last_minutes} minutes')"
        elif start_utc and end_utc:
            where = f"WHERE timestamp_utc >= '{start_utc}' AND timestamp_utc <= '{end_utc}'"
        elif start_utc:
            where = f"WHERE timestamp_utc >= '{start_utc}'"
        else:
            where = "ORDER BY timestamp_ms DESC LIMIT 10000"

        sql = (
            f"SELECT timestamp_ms, node_id, watts_rms, volts_rms, "
            f"amps_rms, power_factor "
            f"FROM {self.table} {where};"
        )

        # Execute over SSH
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            client.connect(self.host, username=self.user)
            cmd = f'sqlite3 -csv -header {self.db_path} "{sql}"'
            _, stdout, stderr = client.exec_command(cmd)
            csv_data = stdout.read().decode("utf-8")
            err = stderr.read().decode("utf-8")
            if err:
                raise RuntimeError(f"SQLite error on Orchestrator: {err}")
        finally:
            client.close()

        # Parse CSV response into DataFrame
        if not csv_data.strip():
            return PowerTrace.from_dataframe(pd.DataFrame(columns=[
                "timestamp_ms", "node_id", "watts_rms",
                "volts_rms", "amps_rms", "power_factor",
            ]))

        df = pd.read_csv(io.StringIO(csv_data))
        return PowerTrace.from_dataframe(df)
