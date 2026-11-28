"""SQLite persistence layer for exception investigation statuses and append-only notes."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from workflows import normalize_ref

SCHEMA_VERSION = 1
MAX_NOTE_LENGTH = 1000
ALLOWED_STATUSES = ("open", "investigating", "resolved")
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "open": {"investigating"},
    "investigating": {"resolved", "open"},
    "resolved": {"open"},
}


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


class InvestigationStore:
    """Thread-safe, atomic SQLite store for exception statuses and append-only history."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        if db_path is None:
            self.db_path = Path(__file__).resolve().with_name("investigations.db")
        else:
            self.db_path = Path(db_path)
        self.recovery_warning: str | None = None
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        return conn

    def _backup_corrupt_file(self) -> Path:
        bak_path = self.db_path.with_name(self.db_path.name + ".bak")
        if bak_path.exists():
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
            bak_path = self.db_path.with_name(f"{self.db_path.name}.{stamp}.bak")
        self.db_path.replace(bak_path)
        for suffix in ("-wal", "-shm", "-journal"):
            sidecar = self.db_path.with_name(self.db_path.name + suffix)
            if sidecar.exists():
                sidecar.unlink()
        return bak_path

    def _create_schema(self, conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS investigations (
                ref TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                note_count INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ref TEXT NOT NULL,
                ts TEXT NOT NULL,
                type TEXT NOT NULL,
                from_status TEXT,
                to_status TEXT,
                text TEXT
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_history_ref_id ON history(ref, id)")
        conn.execute(
            "INSERT OR IGNORE INTO meta(key, value) VALUES ('schema_version', ?)",
            (str(SCHEMA_VERSION),),
        )

    def _init_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if self.db_path.exists():
            conn: sqlite3.Connection | None = None
            try:
                conn = self._connect()
                check = conn.execute("PRAGMA quick_check").fetchone()
                if not check or check[0] != "ok":
                    raise sqlite3.DatabaseError("SQLite integrity check failed")
                tables = {
                    row[0]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                }
                if tables and not {"meta", "investigations", "history"}.issubset(tables):
                    raise sqlite3.DatabaseError("Unexpected schema in existing store")
                if "meta" in tables:
                    ver_row = conn.execute(
                        "SELECT value FROM meta WHERE key='schema_version'"
                    ).fetchone()
                    if ver_row is None:
                        raise sqlite3.DatabaseError("Missing schema_version")
                else:
                    conn.execute("BEGIN IMMEDIATE")
                    self._create_schema(conn)
                    conn.execute("COMMIT")
            except sqlite3.DatabaseError:
                if conn is not None:
                    conn.close()
                    conn = None
                bak_path = self._backup_corrupt_file()
                self.recovery_warning = (
                    f"Corrupt investigation store was backed up to {bak_path.name}; "
                    "started with a clean store."
                )
            finally:
                if conn is not None:
                    conn.close()

        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            self._create_schema(conn)
            conn.execute("COMMIT")
        finally:
            conn.close()

    def schema_version(self) -> int:
        conn = self._connect()
        try:
            row = conn.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()
            return int(row["value"]) if row else 0
        finally:
            conn.close()

    def list_investigations(self) -> dict[str, dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT ref, status, updated_at, note_count FROM investigations"
            ).fetchall()
            return {
                row["ref"]: {
                    "ref": row["ref"],
                    "status": row["status"],
                    "updated_at": row["updated_at"],
                    "note_count": row["note_count"],
                }
                for row in rows
            }
        finally:
            conn.close()

    def get_detail(self, ref: str) -> dict[str, Any]:
        norm_ref = normalize_ref(ref)
        conn = self._connect()
        try:
            inv = conn.execute(
                "SELECT ref, status, updated_at, note_count FROM investigations WHERE ref = ?",
                (norm_ref,),
            ).fetchone()
            events = conn.execute(
                "SELECT ts, type, from_status, to_status, text FROM history WHERE ref = ? ORDER BY id ASC",
                (norm_ref,),
            ).fetchall()
            return {
                "ref": norm_ref,
                "status": inv["status"] if inv else "open",
                "updated_at": inv["updated_at"] if inv else None,
                "note_count": inv["note_count"] if inv else 0,
                "history": [
                    {
                        "ts": ev["ts"],
                        "type": ev["type"],
                        "from": ev["from_status"],
                        "to": ev["to_status"],
                        "text": ev["text"],
                    }
                    for ev in events
                ],
            }
        finally:
            conn.close()

    def change_status(self, ref: str, new_status: str) -> dict[str, Any]:
        norm_ref = normalize_ref(ref)
        if not norm_ref:
            raise ValueError("Reference cannot be empty.")
        target_status = str(new_status).strip().lower()
        if target_status not in ALLOWED_STATUSES:
            raise ValueError(
                f"Invalid status '{new_status}'. Allowed statuses: {', '.join(ALLOWED_STATUSES)}."
            )

        ts = utc_now_iso()
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT status, note_count FROM investigations WHERE ref = ?",
                (norm_ref,),
            ).fetchone()
            current_status = row["status"] if row else "open"
            note_count = row["note_count"] if row else 0

            if target_status == current_status:
                raise ValueError(f"Status for {norm_ref} is already '{current_status}'.")
            if target_status not in ALLOWED_TRANSITIONS[current_status]:
                allowed = ", ".join(sorted(ALLOWED_TRANSITIONS[current_status]))
                raise ValueError(
                    f"Transition '{current_status} -> {target_status}' is not allowed. "
                    f"Allowed next status from '{current_status}': {allowed}."
                )

            conn.execute(
                """
                INSERT INTO investigations(ref, status, updated_at, note_count)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(ref) DO UPDATE SET
                    status = excluded.status,
                    updated_at = excluded.updated_at
                """,
                (norm_ref, target_status, ts, note_count),
            )
            conn.execute(
                """
                INSERT INTO history(ref, ts, type, from_status, to_status, text)
                VALUES (?, ?, 'status_change', ?, ?, NULL)
                """,
                (norm_ref, ts, current_status, target_status),
            )
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

        return self.get_detail(norm_ref)

    def add_note(self, ref: str, raw_text: str) -> dict[str, Any]:
        norm_ref = normalize_ref(ref)
        if not norm_ref:
            raise ValueError("Reference cannot be empty.")
        if not isinstance(raw_text, str):
            raise ValueError("Note text must be a string.")
        text = raw_text.strip()
        if not text:
            raise ValueError("Note cannot be blank or whitespace-only.")
        if len(text) > MAX_NOTE_LENGTH:
            raise ValueError(f"Note cannot exceed {MAX_NOTE_LENGTH} characters (got {len(text)}).")

        ts = utc_now_iso()
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            last_note = conn.execute(
                "SELECT text FROM history WHERE ref = ? AND type = 'note' ORDER BY id DESC LIMIT 1",
                (norm_ref,),
            ).fetchone()
            if last_note is not None and last_note["text"] == text:
                raise ValueError(
                    "Duplicate note rejected: this exact note was already submitted for this reference."
                )

            row = conn.execute(
                "SELECT status, note_count FROM investigations WHERE ref = ?",
                (norm_ref,),
            ).fetchone()
            current_status = row["status"] if row else "open"
            new_note_count = (row["note_count"] if row else 0) + 1

            conn.execute(
                """
                INSERT INTO investigations(ref, status, updated_at, note_count)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(ref) DO UPDATE SET
                    updated_at = excluded.updated_at,
                    note_count = excluded.note_count
                """,
                (norm_ref, current_status, ts, new_note_count),
            )
            conn.execute(
                """
                INSERT INTO history(ref, ts, type, from_status, to_status, text)
                VALUES (?, ?, 'note', NULL, NULL, ?)
                """,
                (norm_ref, ts, text),
            )
            conn.execute("COMMIT")
        except Exception:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

        return self.get_detail(norm_ref)

    def recent_activity(self, limit: int = 15) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT id, ref, ts, type, from_status, to_status, text
                FROM history
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [
                {
                    "id": row["id"],
                    "ref": row["ref"],
                    "ts": row["ts"],
                    "type": row["type"],
                    "from": row["from_status"],
                    "to": row["to_status"],
                    "text": row["text"],
                }
                for row in rows
            ]
        finally:
            conn.close()
