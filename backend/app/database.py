import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "resumeiq.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                created_at TEXT NOT NULL,
                match_score INTEGER NOT NULL,
                status TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
            """
        )


def save_analysis(analysis_id: str, filename: str, match_score: int, result: dict) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO analyses (id, filename, created_at, match_score, status, result_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                analysis_id,
                filename,
                datetime.now(timezone.utc).isoformat(),
                match_score,
                "completed",
                json.dumps(result),
            ),
        )


def list_analyses() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, filename, created_at, match_score, status "
            "FROM analyses ORDER BY created_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def get_analysis(analysis_id: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT result_json FROM analyses WHERE id = ?", (analysis_id,)
        ).fetchone()
    return json.loads(row["result_json"]) if row else None