"""SQLite persistence layer for LedgerMatch exception investigations and workspace state."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Any

from reconciliation import DEFAULT_PRESET_ID, PRESETS, VALID_STATUSES
from workflows import normalize_ref

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "ledgermatch.db"
MAX_NOTE_LENGTH = 1000


def _utc_now() -> str:
    """Return a clean ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class InvestigationStore:
    """Persistent store for exception investigation statuses, notes, and history."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS investigations (
                    ref TEXT PRIMARY KEY,
                    status TEXT NOT NULL CHECK (status IN ('open', 'investigating', 'resolved')),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS investigation_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ref TEXT NOT NULL REFERENCES investigations(ref) ON DELETE CASCADE,
                    note TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS investigation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ref TEXT NOT NULL REFERENCES investigations(ref) ON DELETE CASCADE,
                    event_type TEXT NOT NULL,
                    from_status TEXT,
                    to_status TEXT,
                    detail TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS workspace_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    preset_id TEXT NOT NULL,
                    events_csv TEXT NOT NULL,
                    settled_csv TEXT NOT NULL,
                    refunds_csv TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )

    def load_workspace(self) -> dict[str, str]:
        """Return saved workspace CSV inputs, initializing with the default preset if empty."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT preset_id, events_csv, settled_csv, refunds_csv FROM workspace_state WHERE id = 1"
            ).fetchone()
            if row:
                return {
                    "preset_id": row["preset_id"],
                    "events": row["events_csv"],
                    "settled": row["settled_csv"],
                    "refunds": row["refunds_csv"],
                }

        preset = PRESETS[DEFAULT_PRESET_ID]
        self.save_workspace(
            preset_id=preset["id"],
            events_csv=preset["events"],
            settled_csv=preset["settled"],
            refunds_csv=preset["refunds"],
        )
        return {
            "preset_id": preset["id"],
            "events": preset["events"],
            "settled": preset["settled"],
            "refunds": preset["refunds"],
        }

    def save_workspace(
        self,
        *,
        preset_id: str,
        events_csv: str,
        settled_csv: str,
        refunds_csv: str,
    ) -> None:
        """Persist the active workspace CSV inputs across reloads and restarts."""
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO workspace_state (id, preset_id, events_csv, settled_csv, refunds_csv, updated_at)
                VALUES (1, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    preset_id = excluded.preset_id,
                    events_csv = excluded.events_csv,
                    settled_csv = excluded.settled_csv,
                    refunds_csv = excluded.refunds_csv,
                    updated_at = excluded.updated_at
                """,
                (preset_id, events_csv, settled_csv, refunds_csv, now),
            )

    def sync_exceptions(self, exception_refs: list[str]) -> None:
        """Ensure every current exception reference has an investigation record (default 'open')."""
        normalized = list(dict.fromkeys(normalize_ref(r) for r in exception_refs if str(r).strip()))
        if not normalized:
            return
        now = _utc_now()
        with self._connect() as conn:
            for ref in normalized:
                existing = conn.execute(
                    "SELECT ref FROM investigations WHERE ref = ?",
                    (ref,),
                ).fetchone()
                if existing is None:
                    conn.execute(
                        "INSERT INTO investigations (ref, status, created_at, updated_at) VALUES (?, 'open', ?, ?)",
                        (ref, now, now),
                    )
                    conn.execute(
                        """
                        INSERT INTO investigation_history (ref, event_type, from_status, to_status, detail, created_at)
                        VALUES (?, 'created', NULL, 'open', 'Exception detected and opened for investigation', ?)
                        """,
                        (ref, now),
                    )

    def get_investigations_map(self) -> dict[str, dict[str, Any]]:
        """Return all persisted investigation records keyed by normalized reference."""
        with self._connect() as conn:
            inv_rows = conn.execute(
                "SELECT ref, status, created_at, updated_at FROM investigations"
            ).fetchall()
            note_rows = conn.execute(
                "SELECT id, ref, note, created_at FROM investigation_notes ORDER BY id ASC"
            ).fetchall()
            hist_rows = conn.execute(
                """
                SELECT id, ref, event_type, from_status, to_status, detail, created_at
                FROM investigation_history ORDER BY id ASC
                """
            ).fetchall()

        result: dict[str, dict[str, Any]] = {}
        for row in inv_rows:
            result[row["ref"]] = {
                "ref": row["ref"],
                "status": row["status"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "notes": [],
                "history": [],
            }

        for row in note_rows:
            if row["ref"] in result:
                result[row["ref"]]["notes"].append({
                    "id": row["id"],
                    "note": row["note"],
                    "created_at": row["created_at"],
                })

        for row in hist_rows:
            if row["ref"] in result:
                result[row["ref"]]["history"].append({
                    "id": row["id"],
                    "event_type": row["event_type"],
                    "from_status": row["from_status"],
                    "to_status": row["to_status"],
                    "detail": row["detail"],
                    "created_at": row["created_at"],
                })

        return result

    def update_status(self, ref: str, new_status: str) -> dict[str, Any]:
        """Validate and persist a status change while preserving investigation history."""
        norm_ref = normalize_ref(ref)
        if not norm_ref:
            raise ValueError("Reference ID is required.")
        cleaned_status = str(new_status).strip().lower()
        if cleaned_status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{new_status}'. Expected one of: {', '.join(VALID_STATUSES)}."
            )

        now = _utc_now()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT status FROM investigations WHERE ref = ?",
                (norm_ref,),
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO investigations (ref, status, created_at, updated_at) VALUES (?, ?, ?, ?)",
                    (norm_ref, cleaned_status, now, now),
                )
                conn.execute(
                    """
                    INSERT INTO investigation_history (ref, event_type, from_status, to_status, detail, created_at)
                    VALUES (?, 'created', NULL, ?, ?, ?)
                    """,
                    (norm_ref, cleaned_status, f"Investigation initialized with status '{cleaned_status}'", now),
                )
            else:
                prev_status = row["status"]
                if prev_status == cleaned_status:
                    return self.get_investigations_map()[norm_ref]
                conn.execute(
                    "UPDATE investigations SET status = ?, updated_at = ? WHERE ref = ?",
                    (cleaned_status, now, norm_ref),
                )
                conn.execute(
                    """
                    INSERT INTO investigation_history (ref, event_type, from_status, to_status, detail, created_at)
                    VALUES (?, 'status_change', ?, ?, ?, ?)
                    """,
                    (
                        norm_ref,
                        prev_status,
                        cleaned_status,
                        f"Status changed from {prev_status.title()} to {cleaned_status.title()}",
                        now,
                    ),
                )
        return self.get_investigations_map()[norm_ref]

    def add_note(self, ref: str, note_text: str) -> dict[str, Any]:
        """Validate and persist an investigation note linked to a reference."""
        norm_ref = normalize_ref(ref)
        if not norm_ref:
            raise ValueError("Reference ID is required.")
        cleaned_note = " ".join(str(note_text).strip().split())
        if not cleaned_note:
            raise ValueError("Investigation note cannot be empty.")
        if len(cleaned_note) > MAX_NOTE_LENGTH:
            raise ValueError(f"Investigation note must be {MAX_NOTE_LENGTH} characters or fewer.")

        now = _utc_now()
        with self._connect() as conn:
            existing_inv = conn.execute(
                "SELECT status FROM investigations WHERE ref = ?",
                (norm_ref,),
            ).fetchone()
            if existing_inv is None:
                conn.execute(
                    "INSERT INTO investigations (ref, status, created_at, updated_at) VALUES (?, 'open', ?, ?)",
                    (norm_ref, now, now),
                )
                conn.execute(
                    """
                    INSERT INTO investigation_history (ref, event_type, from_status, to_status, detail, created_at)
                    VALUES (?, 'created', NULL, 'open', 'Exception opened for investigation', ?)
                    """,
                    (norm_ref, now),
                )

            dup = conn.execute(
                "SELECT id FROM investigation_notes WHERE ref = ? AND note = ?",
                (norm_ref, cleaned_note),
            ).fetchone()
            if dup is not None:
                raise ValueError("This exact note has already been added for this reference.")

            conn.execute(
                "INSERT INTO investigation_notes (ref, note, created_at) VALUES (?, ?, ?)",
                (norm_ref, cleaned_note, now),
            )
            conn.execute(
                "UPDATE investigations SET updated_at = ? WHERE ref = ?",
                (now, norm_ref),
            )
            conn.execute(
                """
                INSERT INTO investigation_history (ref, event_type, from_status, to_status, detail, created_at)
                VALUES (?, 'note_added', NULL, NULL, ?, ?)
                """,
                (norm_ref, f"Note recorded: {cleaned_note}", now),
            )
        return self.get_investigations_map()[norm_ref]
