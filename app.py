"""LedgerMatch web application server.

Run from the repository root:
    python3 app.py [--port 8765]
"""

from __future__ import annotations

import csv
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from string import Template
from typing import Any
from urllib.parse import parse_qs

from product import TITLE
from reconciliation import (
    DEFAULT_PRESET_ID,
    PRESETS,
    compute_analytics,
    merge_investigations,
    parse_csv_inputs,
    reconcile_datasets,
)
from storage import DEFAULT_DB_PATH, InvestigationStore

ROOT = Path(__file__).resolve().parent
SUBTITLE = "Financial Reconciliation, Exception Investigation & Analytics"
MAX_BODY_BYTES = 256_000


def build_state_payload(
    store: InvestigationStore,
    *,
    error_message: str | None = None,
    override_workspace: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Build the complete synchronized application payload from real reconciliation data."""
    workspace = override_workspace or store.load_workspace()
    presets_meta = [
        {
            "id": preset["id"],
            "name": preset["name"],
            "description": preset["description"],
        }
        for preset in PRESETS.values()
    ]

    try:
        parsed_csv = parse_csv_inputs(workspace)
        reconciled = reconcile_datasets(parsed_csv)
    except (ValueError, csv.Error) as exc:
        return {
            "title": TITLE,
            "subtitle": SUBTITLE,
            "workspace": workspace,
            "presets": presets_meta,
            "error": error_message or str(exc),
            "payments": [],
            "exceptions": [],
            "refund_reviews": [],
            "analytics": compute_analytics([], {}, []),
        }

    store.sync_exceptions([item["ref"] for item in reconciled["exceptions"]])
    investigations_map = store.get_investigations_map()
    enriched_exceptions = merge_investigations(reconciled["exceptions"], investigations_map)
    analytics = compute_analytics(
        reconciled["payments"],
        investigations_map,
        reconciled["refund_reviews"],
    )

    return {
        "title": TITLE,
        "subtitle": SUBTITLE,
        "workspace": workspace,
        "presets": presets_meta,
        "error": error_message,
        "payments": reconciled["payments"],
        "exceptions": enriched_exceptions,
        "refund_reviews": reconciled["refund_reviews"],
        "analytics": analytics,
    }


def render_html_page(payload: dict[str, Any]) -> str:
    """Render index.html with safely embedded initial JSON state."""
    safe_json = json.dumps(payload).replace("</", "<\\/")
    error_banner = ""
    if payload.get("error"):
        error_banner = (
            '<div class="server-alert" role="alert">'
            f'<strong>Validation Error:</strong> {escape(str(payload["error"]))}'
            "</div>"
        )
    template = Template((ROOT / "index.html").read_text(encoding="utf-8"))
    return template.substitute(
        title=escape(TITLE),
        subtitle=escape(SUBTITLE),
        initial_state=safe_json,
        error_banner=error_banner,
    )


class LedgerMatchHandler(BaseHTTPRequestHandler):
    """HTTP request handler for static assets, classic POST /, and JSON APIs."""

    server_version = "LedgerMatch/2.0"

    @property
    def store(self) -> InvestigationStore:
        return self.server.store  # type: ignore[attr-defined]

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Keep console output clean unless debugging.
        return

    def _send_bytes(self, status: int, data: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self._send_bytes(status, encoded, "application/json; charset=utf-8")

    def _read_body(self) -> bytes:
        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Invalid Content-Length header.") from exc
        if not 0 <= size <= MAX_BODY_BYTES:
            raise OverflowError("Request payload exceeds maximum allowed size.")
        return self.rfile.read(size)

    def _read_json_body(self) -> dict[str, Any]:
        raw = self._read_body()
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Malformed JSON request body.") from exc
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object body.")
        return data

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/":
            payload = build_state_payload(self.store)
            html_bytes = render_html_page(payload).encode("utf-8")
            self._send_bytes(200, html_bytes, "text/html; charset=utf-8")
        elif path == "/style.css":
            self._send_bytes(200, (ROOT / "style.css").read_bytes(), "text/css; charset=utf-8")
        elif path == "/app.js":
            self._send_bytes(
                200,
                (ROOT / "app.js").read_bytes(),
                "application/javascript; charset=utf-8",
            )
        elif path == "/api/state":
            self._send_json(200, build_state_payload(self.store))
        elif path == "/api/health":
            self._send_json(200, {"status": "ok", "app": TITLE})
        else:
            self.send_error(404)

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/":
            try:
                raw = self._read_body().decode("utf-8")
                values = parse_qs(raw, keep_blank_values=True)
            except OverflowError:
                return self.send_error(413)
            except (ValueError, UnicodeDecodeError):
                return self.send_error(400)

            workspace = {
                "preset_id": "custom",
                "events": values.get("events", [""])[0],
                "settled": values.get("settled", [""])[0],
                "refunds": values.get("refunds", [""])[0],
            }
            try:
                parsed = parse_csv_inputs(workspace)
                reconcile_datasets(parsed)
                self.store.save_workspace(
                    preset_id="custom",
                    events_csv=workspace["events"],
                    settled_csv=workspace["settled"],
                    refunds_csv=workspace["refunds"],
                )
                payload = build_state_payload(self.store)
            except (ValueError, csv.Error) as exc:
                payload = build_state_payload(
                    self.store,
                    error_message=str(exc),
                    override_workspace=workspace,
                )
            html_bytes = render_html_page(payload).encode("utf-8")
            self._send_bytes(200, html_bytes, "text/html; charset=utf-8")
            return

        try:
            body = self._read_json_body()
        except OverflowError:
            self._send_json(413, {"error": "Payload too large."})
            return
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return

        if path == "/api/reconcile":
            workspace = {
                "preset_id": str(body.get("preset_id") or "custom"),
                "events": str(body.get("events", "")),
                "settled": str(body.get("settled", "")),
                "refunds": str(body.get("refunds", "")),
            }
            try:
                parsed = parse_csv_inputs(workspace)
                reconcile_datasets(parsed)
                self.store.save_workspace(
                    preset_id=workspace["preset_id"],
                    events_csv=workspace["events"],
                    settled_csv=workspace["settled"],
                    refunds_csv=workspace["refunds"],
                )
            except (ValueError, csv.Error) as exc:
                self._send_json(400, {"error": str(exc)})
                return
            self._send_json(200, build_state_payload(self.store))
            return

        if path == "/api/workspace/preset":
            preset_id = str(body.get("preset_id") or DEFAULT_PRESET_ID)
            preset = PRESETS.get(preset_id)
            if not preset:
                self._send_json(404, {"error": f"Unknown preset '{preset_id}'."})
                return
            self.store.save_workspace(
                preset_id=preset["id"],
                events_csv=preset["events"],
                settled_csv=preset["settled"],
                refunds_csv=preset["refunds"],
            )
            self._send_json(200, build_state_payload(self.store))
            return

        if path == "/api/exceptions/status":
            ref = str(body.get("ref", ""))
            status = str(body.get("status", ""))
            try:
                self.store.update_status(ref, status)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            self._send_json(200, build_state_payload(self.store))
            return

        if path == "/api/exceptions/notes":
            ref = str(body.get("ref", ""))
            note = str(body.get("note", ""))
            try:
                self.store.add_note(ref, note)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            self._send_json(200, build_state_payload(self.store))
            return

        self._send_json(404, {"error": "Endpoint not found."})


class LedgerMatchServer(HTTPServer):
    """HTTPServer subclass carrying the SQLite InvestigationStore instance."""

    def __init__(
        self,
        server_address: tuple[str, int],
        db_path: str | Path = DEFAULT_DB_PATH,
    ) -> None:
        self.store = InvestigationStore(db_path)
        super().__init__(server_address, LedgerMatchHandler)


def create_server(
    port: int = 8765,
    host: str = "127.0.0.1",
    db_path: str | Path = DEFAULT_DB_PATH,
) -> LedgerMatchServer:
    """Create a configured LedgerMatchServer instance."""
    return LedgerMatchServer((host, port), db_path=db_path)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run the LedgerMatch web server.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", type=str, default=str(DEFAULT_DB_PATH))
    args = parser.parse_args()
    server = create_server(port=args.port, db_path=args.db)
    print(f"{TITLE} is running at http://127.0.0.1:{args.port}. Press Ctrl+C to stop.", flush=True)
    server.serve_forever()
