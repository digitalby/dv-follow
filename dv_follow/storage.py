import sqlite3
from datetime import datetime
from pathlib import Path

from .models import Case, StatusResult


class Storage:
    def __init__(self, db_path: str):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self) -> None:
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS status_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                confirmation_number TEXT NOT NULL,
                status_text TEXT NOT NULL,
                selected INTEGER NOT NULL,
                checked_at TEXT NOT NULL,
                screenshot_path TEXT
            )
        """)
        self.conn.commit()

    def save_result(self, result: StatusResult) -> None:
        self.conn.execute(
            """INSERT INTO status_checks
               (confirmation_number, status_text, selected, checked_at, screenshot_path)
               VALUES (?, ?, ?, ?, ?)""",
            (
                result.case.confirmation_number,
                result.status_text,
                int(result.selected),
                result.timestamp.isoformat(),
                result.screenshot_path,
            ),
        )
        self.conn.commit()

    def get_last_result(self, confirmation_number: str) -> dict | None:
        row = self.conn.execute(
            """SELECT * FROM status_checks
               WHERE confirmation_number = ?
               ORDER BY checked_at DESC LIMIT 1""",
            (confirmation_number,),
        ).fetchone()
        return dict(row) if row else None

    def has_changed(self, result: StatusResult) -> bool:
        last = self.get_last_result(result.case.confirmation_number)
        if last is None:
            return True
        return last["status_text"] != result.status_text

    def get_history(self, confirmation_number: str) -> list[dict]:
        rows = self.conn.execute(
            """SELECT * FROM status_checks
               WHERE confirmation_number = ?
               ORDER BY checked_at DESC""",
            (confirmation_number,),
        ).fetchall()
        return [dict(r) for r in rows]

    def close(self) -> None:
        self.conn.close()
