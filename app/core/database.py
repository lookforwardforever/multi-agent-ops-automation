from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Database:
    """Small SQLite wrapper for jobs and agent logs."""

    def __init__(self, path: str):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self.migrate()

    def migrate(self) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    goal TEXT NOT NULL,
                    context TEXT NOT NULL,
                    dry_run INTEGER NOT NULL DEFAULT 1,
                    status TEXT NOT NULL,
                    result TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    agent TEXT NOT NULL,
                    level TEXT NOT NULL,
                    message TEXT NOT NULL,
                    data TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(job_id) REFERENCES jobs(id)
                )
                """
            )

    def create_job(self, job_id: str, goal: str, context: dict[str, Any], dry_run: bool) -> None:
        now = utc_now()
        with self._lock, self._conn:
            self._conn.execute(
                "INSERT INTO jobs(id, goal, context, dry_run, status, result, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (job_id, goal, json.dumps(context, ensure_ascii=False), 1 if dry_run else 0, "queued", "{}", now, now),
            )

    def update_job(self, job_id: str, *, status: str | None = None, result: dict[str, Any] | None = None) -> None:
        fields: list[str] = []
        values: list[Any] = []
        if status is not None:
            fields.append("status = ?")
            values.append(status)
        if result is not None:
            fields.append("result = ?")
            values.append(json.dumps(result, ensure_ascii=False))
        fields.append("updated_at = ?")
        values.append(utc_now())
        values.append(job_id)
        with self._lock, self._conn:
            self._conn.execute(f"UPDATE jobs SET {', '.join(fields)} WHERE id = ?", values)

    def append_log(self, job_id: str, agent: str, message: str, data: dict[str, Any] | None = None, level: str = "info") -> None:
        with self._lock, self._conn:
            self._conn.execute(
                "INSERT INTO logs(job_id, agent, level, message, data, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (job_id, agent, level, message, json.dumps(data or {}, ensure_ascii=False), utc_now()),
            )

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if not row:
            return None
        return self._row_to_job(row)

    def list_jobs(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [self._row_to_job(row) for row in rows]

    def get_logs(self, job_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM logs WHERE job_id = ? ORDER BY id ASC", (job_id,)).fetchall()
        logs: list[dict[str, Any]] = []
        for row in rows:
            item = dict(row)
            item["data"] = json.loads(item.get("data") or "{}")
            logs.append(item)
        return logs

    @staticmethod
    def _row_to_job(row: sqlite3.Row) -> dict[str, Any]:
        item = dict(row)
        item["context"] = json.loads(item.get("context") or "{}")
        item["result"] = json.loads(item.get("result") or "{}")
        item["dry_run"] = bool(item["dry_run"])
        return item
