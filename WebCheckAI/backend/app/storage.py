"""
Reading Storage (SQLite)
========================
Lightweight SQLite-based storage for reading records.
Optimized for ARM A55 + 4GB RAM deployment.
"""

import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

# Database file path
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "db_readings.sqlite3")

_conn: Optional[sqlite3.Connection] = None


def _get_conn() -> sqlite3.Connection:
    """Get or create the SQLite connection (singleton)."""
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        _conn.row_factory = sqlite3.Row
        _conn.execute("PRAGMA journal_mode=WAL")  # Better concurrent read perf
        _conn.execute("PRAGMA synchronous=NORMAL")  # Balance safety vs speed
        _init_tables(_conn)
    return _conn


def _init_tables(conn: sqlite3.Connection) -> None:
    """Create tables if they don't exist."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id TEXT PRIMARY KEY,
            level INTEGER NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'unused',
            data TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_readings_level ON readings(level)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_readings_status ON readings(status)")
    conn.commit()


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """Convert a sqlite3.Row to a dictionary matching the expected format."""
    return {
        "id": row["id"],
        "level": row["level"],
        "title": row["title"],
        "status": row["status"],
        "data": json.loads(row["data"]),
        "createdAt": row["created_at"],
    }


def save_reading(reading_id: str, level: int, title: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Save a passed reading to the database with status 'unused'."""
    conn = _get_conn()
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT OR REPLACE INTO readings (id, level, title, status, data, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (reading_id, level, title, "unused", json.dumps(data, ensure_ascii=False), now),
    )
    conn.commit()
    return {"id": reading_id, "level": level, "title": title, "status": "unused", "data": data, "createdAt": now}


def get_readings(level: Optional[int] = None) -> List[Dict[str, Any]]:
    """Get all readings, optionally filtered by HSK level."""
    conn = _get_conn()
    if level is not None:
        rows = conn.execute("SELECT * FROM readings WHERE level = ? ORDER BY created_at DESC", (level,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM readings ORDER BY created_at DESC").fetchall()
    return [_row_to_dict(r) for r in rows]


def update_status(reading_id: str, status: str) -> Optional[Dict[str, Any]]:
    """Update the status of a reading."""
    conn = _get_conn()
    conn.execute("UPDATE readings SET status = ? WHERE id = ?", (status, reading_id))
    conn.commit()
    row = conn.execute("SELECT * FROM readings WHERE id = ?", (reading_id,)).fetchone()
    return _row_to_dict(row) if row else None


def delete_reading(reading_id: str) -> bool:
    """Delete a reading from the database."""
    conn = _get_conn()
    cursor = conn.execute("DELETE FROM readings WHERE id = ?", (reading_id,))
    conn.commit()
    return cursor.rowcount > 0


def get_stats() -> Dict[str, Any]:
    """Get counts per level and status."""
    conn = _get_conn()
    stats: Dict[int, Dict[str, int]] = {}
    for level in range(1, 6):
        row = conn.execute(
            "SELECT COUNT(*) as total, SUM(CASE WHEN status='unused' THEN 1 ELSE 0 END) as unused, SUM(CASE WHEN status='used' THEN 1 ELSE 0 END) as used FROM readings WHERE level = ?",
            (level,),
        ).fetchone()
        stats[level] = {"total": row["total"] or 0, "unused": row["unused"] or 0, "used": row["used"] or 0}
    return stats


def get_contents_by_level(level: int) -> List[str]:
    """Get all content strings for a given HSK level (for similarity check)."""
    conn = _get_conn()
    rows = conn.execute("SELECT data FROM readings WHERE level = ?", (level,)).fetchall()
    contents = []
    for row in rows:
        try:
            data = json.loads(row["data"])
            content = data.get("content", "")
            if content:
                contents.append(content)
        except (json.JSONDecodeError, TypeError):
            pass
    return contents
