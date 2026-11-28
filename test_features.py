"""Comprehensive tests for LedgerMatch Exception Center, Analytics Dashboard,
SQLite persistence, HTTP handler APIs, and regression preservation.
"""

from __future__ import annotations

from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlencode

from app import LedgerMatchHandler
import product
from reconciliation import (
    PRESETS,
    compute_analytics,
    filter_exceptions,
    format_inr,
    merge_investigations,
    parse_csv_inputs,
    reconcile_datasets,
)
from storage import InvestigationStore
import workflows


class _DummyServer:
    def __init__(self, store: InvestigationStore) -> None:
        self.store = store


def invoke_handler(
    store: InvestigationStore,
    method: str,
    path: str,
    *,
    body: bytes = b"",
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, str], bytes]:
    """Dispatch a GET/POST request directly through LedgerMatchHandler without sockets."""
    handler = LedgerMatchHandler.__new__(LedgerMatchHandler)
    handler.server = _DummyServer(store)
    handler.path = path
    handler.command = method
    handler.request_version = "HTTP/1.1"
    handler.headers = {"Content-Length": str(len(body)), **(headers or {})}
    handler.rfile = BytesIO(body)
    out = BytesIO()
    handler.wfile = out
    handler._headers_buffer = []

    recorded_status = 200
    recorded_headers: dict[str, str] = {}

    def send_response(code: int, message: str | None = None) -> None:
        nonlocal recorded_status
        recorded_status = code

    def send_header(keyword: str, value: str) -> None:
        recorded_headers[keyword] = value

    def end_headers() -> None:
        return None

    def send_error(code: int, message: str | None = None, explain: str | None = None) -> None:
        nonlocal recorded_status
        recorded_status = code

    handler.send_response = send_response  # type: ignore[method-assign]
    handler.send_header = send_header  # type: ignore[method-assign]
    handler.end_headers = end_headers  # type: ignore[method-assign]
    handler.send_error = send_error  # type: ignore[method-assign]

    if method == "GET":
        handler.do_GET()
    elif method == "POST":
        handler.do_POST()
    else:
        raise ValueError(f"Unsupported method: {method}")

    return recorded_status, recorded_headers, out.getvalue()


class CurrencyFormattingTests(unittest.TestCase):
    def test_format_inr_indian_grouping_and_paise(self) -> None:
        self.assertEqual(format_inr(0), "₹0.00")
        self.assertEqual(format_inr(100), "₹1.00")
        self.assertEqual(format_inr(105), "₹1.05")
        self.assertEqual(format_inr(10000000), "₹1,00,000.00")
        self.assertEqual(format_inr(1234567890), "₹1,23,45,678.90")
        self.assertEqual(format_inr(-250050), "-₹2,500.50")


class ExceptionClassificationAndAnalyticsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sample = {
            "events": [
                ["pay-1", "e1", "10000"],
                ["pay-1", "e1", "10000"],  # duplicate event_id -> net=10000
                ["pay-2", "e2", "20000"],  # missing settlement
                ["pay-3", "e3", "15000"],  # short settlement (settled 12000)
                ["pay-4", "e4", "8000"],   # excess settlement (settled 9500)
            ],
            "settled": [
                ["s1", "PAY1", "10000"],
                ["s2", " pay-3 ", "12000"],
                ["s3", "PAY-4", "9500"],
            ],
            "refunds": [
                ["pay-1", "10000", "0"],
                ["pay-3", "15000", "20000"],  # invalid refund
            ],
        }

    def test_classification_categories_and_deduplication(self) -> None:
        result = reconcile_datasets(self.sample)
        by_ref = {p["ref"]: p for p in result["payments"]}

        self.assertEqual(by_ref["PAY1"]["category"], "matched")
        self.assertEqual(by_ref["PAY1"]["expected"], 10000)
        self.assertEqual(by_ref["PAY1"]["duplicates_removed"], 1)
        self.assertFalse(by_ref["PAY1"]["is_exception"])

        self.assertEqual(by_ref["PAY2"]["category"], "missing")
        self.assertEqual(by_ref["PAY2"]["settled"], 0)
        self.assertEqual(by_ref["PAY2"]["discrepancy"], 20000)

        self.assertEqual(by_ref["PAY3"]["category"], "short")
        self.assertEqual(by_ref["PAY3"]["discrepancy"], 3000)

        self.assertEqual(by_ref["PAY4"]["category"], "excess")
        self.assertEqual(by_ref["PAY4"]["discrepancy"], 1500)

        exception_refs = {e["ref"] for e in result["exceptions"]}
        self.assertEqual(exception_refs, {"PAY2", "PAY3", "PAY4"})
        self.assertNotIn("PAY1", exception_refs)

    def test_analytics_calculations_and_insights(self) -> None:
        result = reconcile_datasets(self.sample)
        analytics = compute_analytics(
            result["payments"],
            investigations_map={
                "PAY2": {"status": "open", "notes": [], "history": []},
                "PAY3": {"status": "investigating", "notes": [], "history": []},
                "PAY4": {"status": "resolved", "notes": [], "history": []},
            },
            refund_reviews=result["refund_reviews"],
        )
        kpis = analytics["kpis"]
        overview = analytics["overview"]

        self.assertEqual(kpis["total_transactions"], 4)
        self.assertEqual(kpis["matched_transactions"], 1)
        self.assertEqual(kpis["exception_transactions"], 3)
        self.assertEqual(kpis["success_rate"], 25.0)
        self.assertEqual(kpis["exception_rate"], 75.0)
        self.assertEqual(kpis["total_expected"], 53000)
        self.assertEqual(kpis["total_settled"], 31500)
        self.assertEqual(kpis["total_missing_amount"], 20000)
        self.assertEqual(kpis["total_shortfall"], 3000)
        self.assertEqual(kpis["total_excess"], 1500)
        self.assertEqual(kpis["net_variance"], -21500)
        self.assertEqual(kpis["duplicates_filtered"], 1)

        self.assertEqual(overview["open_exceptions"], 1)
        self.assertEqual(overview["investigating_exceptions"], 1)
        self.assertEqual(overview["resolved_exceptions"], 1)
        self.assertEqual(overview["unresolved_exceptions"], 2)

        insight_ids = {i["id"] for i in analytics["insights"]}
        self.assertIn("largest_single_exception", insight_ids)
        self.assertIn("duplicates_prevented", insight_ids)
        self.assertIn("invalid_refunds_detected", insight_ids)
        largest_insight = next(i for i in analytics["insights"] if i["id"] == "largest_single_exception")
        self.assertEqual(largest_insight["ref"], "PAY2")

    def test_empty_dataset_safe_calculations(self) -> None:
        analytics = compute_analytics([], {}, [])
        kpis = analytics["kpis"]
        self.assertEqual(kpis["total_transactions"], 0)
        self.assertEqual(kpis["success_rate"], 0.0)
        self.assertEqual(kpis["total_shortfall"], 0)
        self.assertEqual(kpis["total_excess"], 0)
        self.assertEqual(analytics["insights"][0]["id"], "empty_dataset")

    def test_zero_settlements_batch_allowed_and_marked_missing(self) -> None:
        parsed = parse_csv_inputs({
            "events": "P-10,E-1,5000",
            "settled": "",
            "refunds": "",
        })
        result = reconcile_datasets(parsed)
        self.assertEqual(len(result["exceptions"]), 1)
        self.assertEqual(result["exceptions"][0]["category"], "missing")
        self.assertEqual(result["exceptions"][0]["discrepancy"], 5000)

    def test_duplicate_settlement_line_id_and_zero_capture_rejected(self) -> None:
        with self.assertRaises(ValueError):
            reconcile_datasets({
                "events": [["P1", "E1", "1000"]],
                "settled": [["S1", "P1", "500"], ["S1", "P1", "500"]],
                "refunds": [],
            })
        with self.assertRaises(ValueError):
            reconcile_datasets({
                "events": [["P1", "E1", "1000"]],
                "settled": [["S1", "P1", "1000"]],
                "refunds": [["P1", "0", "0"]],
            })

    def test_filter_exceptions_combined_search_type_status_and_sort(self) -> None:
        result = reconcile_datasets(self.sample)
        merged = merge_investigations(
            result["exceptions"],
            {
                "PAY2": {"status": "open", "updated_at": "2026-11-28T10:00:00Z"},
                "PAY3": {"status": "open", "updated_at": "2026-11-28T11:00:00Z"},
                "PAY4": {"status": "resolved", "updated_at": "2026-11-28T12:00:00Z"},
            },
        )

        open_short = filter_exceptions(merged, query="pay", exc_type="short", status="open")
        self.assertEqual([e["ref"] for e in open_short], ["PAY3"])

        by_updated_desc = filter_exceptions(merged, sort_by="updated_desc")
        self.assertEqual([e["ref"] for e in by_updated_desc], ["PAY4", "PAY3", "PAY2"])

        by_discrepancy_asc = filter_exceptions(merged, sort_by="discrepancy_asc")
        self.assertEqual([e["ref"] for e in by_discrepancy_asc], ["PAY4", "PAY3", "PAY2"])

        by_ref = filter_exceptions(merged, sort_by="ref_asc")
        self.assertEqual([e["ref"] for e in by_ref], ["PAY2", "PAY3", "PAY4"])

        no_match = filter_exceptions(merged, query="NONEXISTENT")
        self.assertEqual(no_match, [])


class PersistenceAndValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test.db"

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_status_notes_history_and_persistence_across_reload(self) -> None:
        store = InvestigationStore(self.db_path)
        store.sync_exceptions(["ord-103", "ORD103", "ord-104"])
        inv_map = store.get_investigations_map()
        # No duplicate investigation record for normalized ORD103
        self.assertEqual(set(inv_map.keys()), {"ORD103", "ORD104"})
        self.assertEqual(inv_map["ORD103"]["status"], "open")

        store.update_status("ord-103", "investigating")
        store.add_note("ORD103", "  Settlement   amount needs verification.  ")
        store.update_status("ORD103", "resolved")

        # Re-open store from disk to verify persistence after restart
        reloaded = InvestigationStore(self.db_path)
        reloaded_map = reloaded.get_investigations_map()
        ord103 = reloaded_map["ORD103"]
        self.assertEqual(ord103["status"], "resolved")
        self.assertEqual(len(ord103["notes"]), 1)
        self.assertEqual(ord103["notes"][0]["note"], "Settlement amount needs verification.")
        self.assertEqual(
            [h["event_type"] for h in ord103["history"]],
            ["created", "status_change", "note_added", "status_change"],
        )

    def test_invalid_status_empty_note_and_duplicate_note_rejected(self) -> None:
        store = InvestigationStore(self.db_path)
        store.sync_exceptions(["PAY-1"])

        with self.assertRaises(ValueError):
            store.update_status("PAY-1", "matched")

        with self.assertRaises(ValueError):
            store.add_note("PAY-1", "   \n\t  ")

        store.add_note("PAY-1", "Waiting for settlement confirmation.")
        with self.assertRaises(ValueError):
            store.add_note("PAY-1", "Waiting for settlement confirmation.")


class HttpHandlerIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "http_test.db"
        self.store = InvestigationStore(self.db_path)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def _post_json(self, path: str, payload: dict) -> tuple[int, dict]:
        status, _, raw = invoke_handler(
            self.store,
            "POST",
            path,
            body=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        return status, json.loads(raw.decode("utf-8"))

    def test_full_api_flow_and_reload_persistence(self) -> None:
        status, _, html_raw = invoke_handler(self.store, "GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("Exception Investigation Center", html_raw.decode("utf-8"))

        status, _, state_raw = invoke_handler(self.store, "GET", "/api/state")
        self.assertEqual(status, 200)
        initial = json.loads(state_raw.decode("utf-8"))
        self.assertGreater(initial["analytics"]["kpis"]["total_transactions"], 0)

        target_ref = initial["exceptions"][0]["ref"]
        orig_category = initial["exceptions"][0]["category"]

        status, updated = self._post_json(
            "/api/exceptions/status",
            {"ref": target_ref, "status": "investigating"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(updated["analytics"]["overview"]["investigating_exceptions"], 1)

        status, updated = self._post_json(
            "/api/exceptions/notes",
            {"ref": target_ref, "note": "Checked settlement batch reference."},
        )
        self.assertEqual(status, 200)

        # Validation rejections
        bad_status, _ = self._post_json("/api/exceptions/status", {"ref": target_ref, "status": "bogus"})
        self.assertEqual(bad_status, 400)
        bad_note, _ = self._post_json("/api/exceptions/notes", {"ref": target_ref, "note": "   "})
        self.assertEqual(bad_note, 400)

        # Resolving does NOT alter original reconciliation category
        status, updated = self._post_json("/api/exceptions/status", {"ref": target_ref, "status": "resolved"})
        self.assertEqual(status, 200)
        exc_obj = next(e for e in updated["exceptions"] if e["ref"] == target_ref)
        self.assertEqual(exc_obj["status"], "resolved")
        self.assertEqual(exc_obj["category"], orig_category)

        # Preset switching + custom reconciliation
        status, preset_res = self._post_json("/api/workspace/preset", {"preset_id": "high_exception"})
        self.assertEqual(status, 200)
        self.assertEqual(preset_res["analytics"]["kpis"]["total_transactions"], 6)

        status, _ = self._post_json("/api/workspace/preset", {"preset_id": "unknown"})
        self.assertEqual(status, 404)

        # Classic POST / form submission also works
        form_data = urlencode({
            "events": PRESETS["campus_starter"]["events"],
            "settled": PRESETS["campus_starter"]["settled"],
            "refunds": PRESETS["campus_starter"]["refunds"],
        }).encode("utf-8")
        status, _, _ = invoke_handler(self.store, "POST", "/", body=form_data)
        self.assertEqual(status, 200)

        # Re-instantiate store from same DB path and verify workspace + notes survive
        restarted_store = InvestigationStore(self.db_path)
        _, _, restarted_raw = invoke_handler(restarted_store, "GET", "/api/state")
        restarted = json.loads(restarted_raw.decode("utf-8"))
        self.assertEqual(restarted["analytics"]["kpis"]["total_transactions"], 2)
        store_after = restarted_store.get_investigations_map()
        self.assertEqual(store_after[target_ref]["status"], "resolved")
        self.assertEqual(store_after[target_ref]["notes"][0]["note"], "Checked settlement batch reference.")


class ProductAndWorkflowRegressionTests(unittest.TestCase):
    def test_product_evaluate_starter_preserved(self) -> None:
        datasets = {
            "events": [["A", "A-01", "1000"], ["A", "A-01", "1000"], ["B", "B-01", "1000"]],
            "settled": [["S-01", "A", "500"], ["S-02", "A", "500"], ["S-03", "B", "900"]],
            "refunds": [["A", "1000", "0"], ["B", "1000", "200"]],
        }
        tables = product.evaluate(datasets)
        self.assertEqual(len(tables), 3)
        self.assertEqual(tables[0][0], "Follow-up exceptions")
        self.assertEqual(tables[0][2], [("B", 1000, 900, 100, "short")])
        self.assertEqual(tables[1][2], [("A", 1000, 1000, 0, "matched"), ("B", 1000, 900, 100, "short")])
        self.assertEqual(tables[2][2], [("A", "captured"), ("B", "partial")])

    def test_workflow_boundary_regressions(self) -> None:
        self.assertEqual(workflows.net([]), 0)
        self.assertEqual(workflows.state(100, 0), "captured")
        self.assertEqual(workflows.state(100, 100), "refunded")
        self.assertEqual(workflows.state(100, 101), "invalid")
        self.assertEqual(workflows.normalize_ref("  ord-2026-01 "), "ORD202601")
        self.assertEqual(workflows.match("ord-1", 500, [(" ORD1 ", 500)]), "matched")


if __name__ == "__main__":
    unittest.main()
