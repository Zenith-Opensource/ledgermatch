"""Local LedgerMatch HTTP server: thin routing and serialization layer."""

from __future__ import annotations

import csv
import json
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import StringIO
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, unquote, urlparse

from analytics_core import build_analytics
from exceptions_core import (
    compute_overview,
    enrich_with_investigations,
    filter_and_sort_records,
    load_match_records,
)
from investigation_store import InvestigationStore
from product import FIELDS, PROMPT, TITLE, evaluate
from workflows import normalize_ref

ROOT = Path(__file__).resolve().parent
MAX_JSON_BODY = 64_000


class LedgerAppState:
    """Holds dataset path and investigation store with mtime-based dataset caching."""

    def __init__(self, data_path: Path | None = None, db_path: Path | None = None) -> None:
        self.data_path = data_path or (ROOT / "data.jsonl")
        self.store = InvestigationStore(db_path or (ROOT / "investigations.db"))
        self._cached_sig: tuple[int, int] | None = None
        self._cached_records: list[dict] = []

    def records(self) -> list[dict]:
        stat = self.data_path.stat()
        sig = (stat.st_mtime_ns, stat.st_size)
        if sig != self._cached_sig:
            self._cached_records = load_match_records(self.data_path)
            self._cached_sig = sig
        return self._cached_records


def render_workbench(values: dict[str, str]) -> str:
    """Render the existing CSV reconciliation workbench in index.html."""
    inputs = []
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        inputs.append(
            f'<label for="{key}">{escape(label)}</label><small>{escape(hint)}</small>'
            f'<textarea id="{key}" name="{key}" rows="{min(6, max(2, example.count(chr(10)) + 1))}" required>{escape(value)}</textarea>'
        )
    try:
        datasets = {}
        for key, label, _, example in FIELDS:
            rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
            if not rows or len(rows) > 200 or any(not row or any(not v.strip() for v in row) for row in rows):
                raise ValueError(f"{label}: enter 1 to 200 complete rows.")
            datasets[key] = rows
        tables = evaluate(datasets)
        result = ""
        for title, headers, rows in tables:
            result += (
                "<section><h2>"
                + escape(title)
                + '</h2><div class="scroll"><table><thead><tr>'
                + "".join('<th scope="col">' + escape(h) + "</th>" for h in headers)
                + "</tr></thead><tbody>"
            )
            for row in rows:
                result += "<tr>" + "".join("<td>" + escape(str(v)) + "</td>" for v in row) + "</tr>"
            result += "</tbody></table></div>" + ("" if rows else "<p>No items to show.</p>") + "</section>"
    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>' + escape(str(e)) + "</p></section>"
    return Template((ROOT / "index.html").read_text(encoding="utf-8")).substitute(
        title=TITLE,
        prompt=PROMPT,
        fields="".join(inputs),
        result=result,
    )


def make_handler(state: LedgerAppState, *, quiet: bool = False):
    """Build a BaseHTTPRequestHandler bound to a specific LedgerAppState."""

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            if not quiet:
                super().log_message(format, *args)

        def respond(self, data: bytes, content_type: str, status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def respond_json(self, payload: dict, status: int = 200) -> None:
            data = json.dumps(payload).encode("utf-8")
            self.respond(data, "application/json; charset=utf-8", status=status)

        def _read_json_body(self) -> dict | None:
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self.respond_json({"error": "Invalid Content-Length header."}, status=400)
                return None
            if not 0 <= size <= MAX_JSON_BODY:
                self.respond_json({"error": "Request body too large."}, status=413)
                return None
            try:
                raw = self.rfile.read(size).decode("utf-8")
                data = json.loads(raw) if raw else {}
            except (UnicodeError, json.JSONDecodeError):
                self.respond_json({"error": "Malformed JSON payload."}, status=400)
                return None
            if not isinstance(data, dict):
                self.respond_json({"error": "JSON body must be an object."}, status=400)
                return None
            return data

        def _find_enriched_record(self, raw_ref: str) -> tuple[dict | None, dict[str, dict], dict[str, int]]:
            norm_ref = normalize_ref(raw_ref)
            records = state.records()
            investigations = state.store.list_investigations()
            overview = compute_overview(records, investigations)
            enriched = enrich_with_investigations(records, investigations)
            match_item = next((item for item in enriched if item["ref"] == norm_ref), None)
            return match_item, investigations, overview

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            query = parse_qs(parsed.query, keep_blank_values=True)

            if path == "/style.css":
                self.respond((ROOT / "style.css").read_bytes(), "text/css; charset=utf-8")
            elif path == "/app.js":
                self.respond((ROOT / "app.js").read_bytes(), "application/javascript; charset=utf-8")
            elif path == "/":
                self.respond(render_workbench({}).encode("utf-8"), "text/html; charset=utf-8")
            elif path == "/exceptions":
                self.respond((ROOT / "exceptions.html").read_bytes(), "text/html; charset=utf-8")
            elif path == "/insights":
                self.respond((ROOT / "insights.html").read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/exceptions":
                records = state.records()
                investigations = state.store.list_investigations()
                overview = compute_overview(records, investigations)
                enriched = enrich_with_investigations(records, investigations)
                items = filter_and_sort_records(
                    enriched,
                    q=query.get("q", [""])[0],
                    category=query.get("type", ["all"])[0],
                    status=query.get("status", ["all"])[0],
                    sort_by=query.get("sort", ["difference"])[0],
                    sort_dir=query.get("dir", ["desc"])[0],
                    include_matched=query.get("include_matched", [""])[0].lower() in ("1", "true", "yes"),
                )
                self.respond_json(
                    {
                        "overview": overview,
                        "items": items,
                        "total_items": len(items),
                        "total_records": len(records),
                        "warning": state.store.recovery_warning,
                    }
                )
            elif path == "/api/analytics":
                records = state.records()
                investigations = state.store.list_investigations()
                recent = state.store.recent_activity(limit=15)
                payload = build_analytics(
                    records,
                    investigations,
                    recent,
                    warning=state.store.recovery_warning,
                )
                self.respond_json(payload)
            elif path.startswith("/api/exceptions/"):
                ref_part = unquote(path[len("/api/exceptions/") :]).strip("/")
                if not ref_part or "/" in ref_part:
                    self.respond_json({"error": "Invalid exception reference path."}, status=404)
                    return
                item, _, _ = self._find_enriched_record(ref_part)
                detail = state.store.get_detail(ref_part)
                if item is None and not detail["history"]:
                    self.respond_json({"error": f"Reference '{ref_part}' not found."}, status=404)
                    return
                self.respond_json(
                    {
                        "record": item,
                        "detail": detail,
                        "is_reclassified": bool(item and item["category"] == "matched" and detail["history"]),
                        "warning": state.store.recovery_warning,
                    }
                )
            else:
                if path.startswith("/api/"):
                    self.respond_json({"error": "Endpoint not found."}, status=404)
                else:
                    self.send_error(404)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/":
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 <= size <= MAX_JSON_BODY:
                        return self.send_error(413)
                    values = parse_qs(self.rfile.read(size).decode("utf-8"), keep_blank_values=True)
                except (ValueError, UnicodeError):
                    return self.send_error(400)
                self.respond(
                    render_workbench({key: v[0] for key, v in values.items()}).encode("utf-8"),
                    "text/html; charset=utf-8",
                )
                return

            if path.startswith("/api/exceptions/"):
                tail = path[len("/api/exceptions/") :]
                parts = [unquote(p) for p in tail.split("/") if p]
                if len(parts) != 2 or parts[1] not in ("status", "notes"):
                    self.respond_json({"error": "Endpoint not found."}, status=404)
                    return
                raw_ref, action = parts
                body = self._read_json_body()
                if body is None:
                    return

                item, _, _ = self._find_enriched_record(raw_ref)
                existing_detail = state.store.get_detail(raw_ref)
                if item is None and not existing_detail["history"]:
                    self.respond_json({"error": f"Reference '{raw_ref}' not found."}, status=404)
                    return

                try:
                    if action == "status":
                        if "status" not in body:
                            raise ValueError("Missing 'status' field.")
                        detail = state.store.change_status(raw_ref, body["status"])
                    else:
                        if "text" not in body:
                            raise ValueError("Missing 'text' field.")
                        detail = state.store.add_note(raw_ref, body["text"])
                except ValueError as exc:
                    self.respond_json({"error": str(exc)}, status=400)
                    return

                updated_item, _, overview = self._find_enriched_record(raw_ref)
                self.respond_json(
                    {
                        "record": updated_item,
                        "detail": detail,
                        "overview": overview,
                        "is_reclassified": bool(
                            updated_item and updated_item["category"] == "matched" and detail["history"]
                        ),
                    }
                )
                return

            if path.startswith("/api/"):
                self.respond_json({"error": "Endpoint not found."}, status=404)
            else:
                self.send_error(404)

    return Handler


def create_server(
    port: int = 8765,
    *,
    data_path: Path | None = None,
    db_path: Path | None = None,
    quiet: bool = False,
) -> HTTPServer:
    state = LedgerAppState(data_path=data_path, db_path=db_path)
    return HTTPServer(("127.0.0.1", port), make_handler(state, quiet=quiet))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    port = parser.parse_args().port
    server = create_server(port=port)
    print(f"{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.", flush=True)
    server.serve_forever()
