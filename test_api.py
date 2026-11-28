import http.client
import json
import socket
import tempfile
import threading
import unittest
from pathlib import Path

from app import LedgerAppState, make_handler


class _FakeSocket:
    """Wrap a socket so http.client.HTTPResponse can parse raw HTTP bytes."""

    def __init__(self, sock: socket.socket) -> None:
        self._sock = sock

    def makefile(self, mode: str, buffering: int = -1):
        return self._sock.makefile(mode, buffering)


class ApiHandlerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        tmp_path = Path(self.tmp.name)
        self.data_path = tmp_path / "data.jsonl"
        rows = [
            {"operation": "match", "inputs": ["PAY-1", 1000, [["pay1", 1000]]]},
            {"operation": "match", "inputs": ["PAY-2", 1000, []]},
            {"operation": "match", "inputs": ["PAY-3", 1000, [["pay3", 700]]]},
            {"operation": "match", "inputs": ["PAY-4", 1000, [["pay4", 1300]]]},
        ]
        self.data_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        self.db_path = tmp_path / "inv.db"
        self.state = LedgerAppState(data_path=self.data_path, db_path=self.db_path)
        self.handler_cls = make_handler(self.state, quiet=True)

    def tearDown(self):
        self.tmp.cleanup()

    def _raw_request(self, method: str, path: str, body_bytes: bytes | None = None, content_type: str = "application/json"):
        client_sock, server_sock = socket.socketpair()
        t = threading.Thread(
            target=lambda: self.handler_cls(server_sock, ("127.0.0.1", 0), None),
            daemon=True,
        )
        t.start()
        headers = [f"{method} {path} HTTP/1.1", "Host: 127.0.0.1", "Connection: close"]
        if body_bytes is not None:
            headers.append(f"Content-Type: {content_type}")
            headers.append(f"Content-Length: {len(body_bytes)}")
        req_bytes = ("\r\n".join(headers) + "\r\n\r\n").encode("utf-8") + (body_bytes or b"")
        client_sock.sendall(req_bytes)
        client_sock.shutdown(socket.SHUT_WR)

        resp = http.client.HTTPResponse(_FakeSocket(client_sock))
        resp.begin()
        payload = resp.read()
        status = resp.status
        resp.close()
        client_sock.close()
        server_sock.close()
        t.join(timeout=2)
        return status, payload

    def _request(self, method: str, path: str, body: dict | None = None):
        body_bytes = json.dumps(body).encode("utf-8") if body is not None else None
        status, payload = self._raw_request(method, path, body_bytes)
        return status, json.loads(payload.decode("utf-8"))

    def test_exceptions_list_detail_status_notes_and_analytics(self):
        status, data = self._request("GET", "/api/exceptions")
        self.assertEqual(status, 200)
        self.assertEqual(data["overview"]["total_records"], 4)
        self.assertEqual(data["overview"]["matched"], 1)
        self.assertEqual(data["overview"]["total_exceptions"], 3)
        self.assertEqual(len(data["items"]), 3)

        # Detail for PAY-2 via lowercase/hyphen variant
        status, detail = self._request("GET", "/api/exceptions/pay-2")
        self.assertEqual(status, 200)
        self.assertEqual(detail["detail"]["status"], "open")
        self.assertIsNone(detail["detail"]["updated_at"])

        # Reject invalid transition open -> resolved
        status, err = self._request("POST", "/api/exceptions/PAY-2/status", {"status": "resolved"})
        self.assertEqual(status, 400)
        self.assertIn("not allowed", err["error"].lower())

        # Valid transition open -> investigating
        status, res = self._request("POST", "/api/exceptions/PAY-2/status", {"status": "investigating"})
        self.assertEqual(status, 200)
        self.assertEqual(res["detail"]["status"], "investigating")
        self.assertEqual(res["overview"]["investigating"], 1)

        # Reject blank note and duplicate note
        status, err = self._request("POST", "/api/exceptions/PAY-2/notes", {"text": "   "})
        self.assertEqual(status, 400)
        status, res = self._request("POST", "/api/exceptions/PAY-2/notes", {"text": "Called bank"})
        self.assertEqual(status, 200)
        self.assertEqual(res["detail"]["note_count"], 1)
        status, err = self._request("POST", "/api/exceptions/PAY-2/notes", {"text": "Called bank"})
        self.assertEqual(status, 400)
        self.assertIn("duplicate", err["error"].lower())

        # Resolve and check analytics matches overview
        status, res = self._request("POST", "/api/exceptions/PAY-2/status", {"status": "resolved"})
        self.assertEqual(status, 200)
        status, analytics = self._request("GET", "/api/analytics")
        self.assertEqual(status, 200)
        self.assertEqual(analytics["overview"], res["overview"])
        self.assertEqual(analytics["kpis"]["resolved"], 1)
        self.assertEqual(analytics["kpis"]["unresolved"], 2)

        # Existing workbench route still returns 200 HTML
        status, html_bytes = self._raw_request("GET", "/")
        self.assertEqual(status, 200)
        html = html_bytes.decode("utf-8")
        self.assertIn("LedgerMatch", html)
        self.assertIn("Follow-up exceptions", html)

        # Static and new HTML routes return 200
        for route in ("/exceptions", "/insights", "/app.js", "/style.css"):
            st, body = self._raw_request("GET", route)
            self.assertEqual(st, 200, route)
            self.assertGreater(len(body), 100)

        # Filtered /api/exceptions query combines type + status
        st, filtered = self._request("GET", "/api/exceptions?type=missing&status=resolved")
        self.assertEqual(st, 200)
        self.assertEqual([i["ref"] for i in filtered["items"]], ["PAY2"])

        # Existing CSV POST / route still works
        form_body = b"events=A%2CA-01%2C1000&settled=S-01%2CA%2C1000&refunds=A%2C1000%2C0"
        st, post_html = self._raw_request(
            "POST", "/", form_body, content_type="application/x-www-form-urlencoded"
        )
        self.assertEqual(st, 200)
        self.assertIn("All payments", post_html.decode("utf-8"))

    def test_unknown_ref_and_malformed_json_return_clean_errors(self):
        status, err = self._request("GET", "/api/exceptions/NO-SUCH-REF")
        self.assertEqual(status, 404)
        self.assertIn("not found", err["error"].lower())

        status, payload = self._raw_request("POST", "/api/exceptions/PAY-2/status", b"{bad-json")
        self.assertEqual(status, 400)
        self.assertIn("malformed json", json.loads(payload.decode("utf-8"))["error"].lower())


if __name__ == "__main__":
    unittest.main()
