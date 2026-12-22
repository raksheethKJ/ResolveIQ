
import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = os.getenv(
    "RESOLVEIQ_DB",
    str(Path(__file__).resolve().parent.parent / "resolveiq.db")
)


@contextmanager
def get_connection():
    conn = sqlite3.connect(
        DB_PATH,
        check_same_thread=False
    )

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def init_db():
    with get_connection() as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            priority TEXT NOT NULL,
            assigned_team TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            resolution_note TEXT
        )
        """)

        conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tickets_status
        ON tickets(status)
        """)

        conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_tickets_priority
        ON tickets(priority)
        """)
