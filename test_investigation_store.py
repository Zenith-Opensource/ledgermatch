import tempfile
import unittest
from pathlib import Path

from exceptions_core import compute_overview, enrich_with_investigations, reconcile_records
from investigation_store import MAX_NOTE_LENGTH, SCHEMA_VERSION, InvestigationStore


class InvestigationStoreTests(unittest.TestCase):
    def test_status_transitions_valid_and_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = InvestigationStore(Path(tmp) / "inv.db")
            self.assertEqual(store.schema_version(), SCHEMA_VERSION)
            self.assertIsNone(store.recovery_warning)

            # Default is open with no record written yet
            self.assertEqual(store.list_investigations(), {})
            self.assertEqual(store.get_detail("pay-1")["status"], "open")

            # Cannot jump directly open -> resolved
            with self.assertRaises(ValueError):
                store.change_status("pay-1", "resolved")

            # Unknown status rejected
            with self.assertRaises(ValueError):
                store.change_status("pay-1", "closed")

            # Valid: open -> investigating -> resolved -> open -> investigating -> open
            d1 = store.change_status("pay-1", "investigating")
            self.assertEqual(d1["status"], "investigating")

            d2 = store.change_status("PAY1", "resolved")
            self.assertEqual(d2["status"], "resolved")

            # Cannot go resolved -> investigating directly
            with self.assertRaises(ValueError):
                store.change_status("pay-1", "investigating")

            d3 = store.change_status(" pay-1 ", "open")
            self.assertEqual(d3["status"], "open")
            d4 = store.change_status("pay-1", "investigating")
            self.assertEqual(d4["status"], "investigating")
            d5 = store.change_status("pay-1", "open")
            self.assertEqual(d5["status"], "open")

            self.assertEqual(len(d5["history"]), 5)
            self.assertEqual(
                [(h["from"], h["to"]) for h in d5["history"]],
                [
                    ("open", "investigating"),
                    ("investigating", "resolved"),
                    ("resolved", "open"),
                    ("open", "investigating"),
                    ("investigating", "open"),
                ],
            )

    def test_notes_validation_duplicate_and_history_ordering(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = InvestigationStore(Path(tmp) / "inv.db")

            with self.assertRaises(ValueError):
                store.add_note("PAY-9", "")
            with self.assertRaises(ValueError):
                store.add_note("PAY-9", "   \n\t  ")
            with self.assertRaises(ValueError):
                store.add_note("PAY-9", "x" * (MAX_NOTE_LENGTH + 1))

            d1 = store.add_note("Pay-9", "  Checked bank UTR  ")
            self.assertEqual(d1["note_count"], 1)
            self.assertEqual(d1["history"][0]["text"], "Checked bank UTR")
            self.assertTrue(d1["history"][0]["ts"].endswith("Z"))

            # Duplicate consecutive note rejected even with different casing/hyphens on ref
            with self.assertRaises(ValueError):
                store.add_note("PAY9", "Checked bank UTR")

            # Different note accepted, then original note allowed again
            store.add_note("PAY9", "Waiting on gateway")
            d2 = store.add_note("pay-9", "Checked bank UTR")
            self.assertEqual(d2["note_count"], 3)
            self.assertEqual(
                [h["text"] for h in d2["history"]],
                ["Checked bank UTR", "Waiting on gateway", "Checked bank UTR"],
            )

    def test_persistence_across_reopen(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "inv.db"
            s1 = InvestigationStore(db_path)
            s1.change_status("PAY-42", "investigating")
            s1.add_note("pay42", "Escalated to ops")

            s2 = InvestigationStore(db_path)
            detail = s2.get_detail("PAY-42")
            self.assertEqual(detail["status"], "investigating")
            self.assertEqual(detail["note_count"], 1)
            self.assertEqual(len(detail["history"]), 2)
            self.assertEqual(detail["history"][1]["text"], "Escalated to ops")

    def test_corrupt_store_recovery_creates_bak_and_recovers(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "inv.db"
            db_path.write_bytes(b"not a valid sqlite database file at all!!!")

            store = InvestigationStore(db_path)
            self.assertIsNotNone(store.recovery_warning)
            self.assertTrue((Path(tmp) / "inv.db.bak").exists())
            self.assertEqual(store.schema_version(), SCHEMA_VERSION)
            # Store is usable immediately after recovery
            detail = store.change_status("PAY-1", "investigating")
            self.assertEqual(detail["status"], "investigating")

    def test_reclassification_to_matched_keeps_history_and_excludes_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = InvestigationStore(Path(tmp) / "inv.db")
            store.change_status("PAY-55", "investigating")
            store.add_note("PAY-55", "Originally missing settlement")

            # Later dataset has PAY-55 matched
            records = reconcile_records(
                [
                    ("PAY-55", 1000, [("pay55", 1000)]),
                    ("PAY-56", 500, []),
                ]
            )
            inv = store.list_investigations()
            overview = compute_overview(records, inv)
            self.assertEqual(overview["matched"], 1)
            self.assertEqual(overview["total_exceptions"], 1)
            self.assertEqual(overview["investigating"], 0)
            self.assertEqual(overview["open"], 1)
            self.assertEqual(overview["reclassified_matched"], 1)

            enriched = enrich_with_investigations(records, inv)
            rec_55 = next(r for r in enriched if r["ref"] == "PAY55")
            self.assertTrue(rec_55["is_reclassified"])
            detail_55 = store.get_detail("PAY-55")
            self.assertEqual(len(detail_55["history"]), 2)


if __name__ == "__main__":
    unittest.main()
