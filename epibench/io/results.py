"""
results.py — EPI results logger and query interface.

Logs EPI results to a local SQLite database and exports to
the standardized JSON format for publication.

Author: Francisco Abner, YOSO-YAi LLC
License: MIT
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path
from typing import Optional

from epibench.calculators.epi import EPIResult


class ResultsLogger:
    """
    Log and query EPI results.

    Stores results in a local SQLite database for querying
    and exports to JSON for publication in paper repos.
    """

    def __init__(self, database_path: str | Path = "epi_results.db"):
        self.db_path = Path(database_path)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the results database."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model TEXT NOT NULL,
                    quantization TEXT,
                    surgery TEXT,
                    hardware TEXT,
                    epi REAL NOT NULL,
                    joules_per_token REAL,
                    accuracy_composite REAL,
                    total_joules REAL,
                    total_tokens INTEGER,
                    avg_watts REAL,
                    peak_watts REAL,
                    duration_seconds REAL,
                    kwh REAL,
                    tags TEXT,
                    result_json TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def log(self, result: EPIResult, tags: Optional[list[str]] = None) -> int:
        """
        Log an EPI result to the database.

        Args:
            result: EPIResult to log.
            tags: Optional list of string tags for filtering.

        Returns:
            Row ID of the inserted result.
        """
        tags_str = ",".join(tags) if tags else ""
        result_json = json.dumps(asdict(result), indent=2)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO results
                    (model, quantization, surgery, hardware, epi,
                     joules_per_token, accuracy_composite, total_joules,
                     total_tokens, avg_watts, peak_watts, duration_seconds,
                     kwh, tags, result_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.model, result.quantization, result.surgery,
                    result.hardware, result.epi, result.joules_per_token,
                    result.accuracy_composite, result.total_joules,
                    result.total_tokens, result.avg_watts, result.peak_watts,
                    result.duration_seconds, result.kwh, tags_str, result_json,
                ),
            )
            return cursor.lastrowid

    def query(
        self,
        model: Optional[str] = None,
        tags: Optional[list[str]] = None,
    ) -> list[EPIResult]:
        """Query results by model name and/or tags."""
        sql = "SELECT result_json FROM results WHERE 1=1"
        params = []

        if model:
            sql += " AND model = ?"
            params.append(model)
        if tags:
            for tag in tags:
                sql += " AND tags LIKE ?"
                params.append(f"%{tag}%")

        sql += " ORDER BY epi ASC"

        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(sql, params).fetchall()

        results = []
        for (result_json,) in rows:
            data = json.loads(result_json)
            results.append(EPIResult(**data))
        return results

    def best_epi(self, model: Optional[str] = None) -> Optional[EPIResult]:
        """Get the result with the lowest (best) EPI."""
        results = self.query(model=model)
        return results[0] if results else None

    def export_json(self, result: EPIResult, path: str | Path) -> None:
        """Export a result to the standardized JSON format."""
        result.to_json(path)
