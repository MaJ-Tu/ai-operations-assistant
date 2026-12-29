
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Database location
DB_DIR = BASE_DIR / "data"
DB_PATH = DB_DIR / "metrics.db"


def init_db():
    """Create database and metrics table if they do not exist."""

    DB_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                cpu_load_5min REAL,
                cpu_utilization_percent REAL,
                memory_usage_percent REAL,
                disk_usage_percent REAL
            )
        """)


def save_metrics(report):
    """Save server metrics into SQLite database."""

    system = report["system"]
    memory = report["memory"]
    cpu = report["cpu"]

    disk_usage = (
        system["disk_used_gb"] / system["disk_total_gb"]
    ) * 100

    timestamp = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            INSERT INTO metrics (
                timestamp,
                cpu_load_5min,
                cpu_utilization_percent,
                memory_usage_percent,
                disk_usage_percent
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            timestamp,
            cpu["load_5min"],
            cpu["utilization_percent"],
            memory["usage_percent"],
            disk_usage
        ))


def get_metrics(limit=20):
    """Return the latest metrics, ordered from oldest to newest."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT *
            FROM metrics
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in reversed(rows)]

