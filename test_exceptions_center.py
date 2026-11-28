import random
import unittest
from pathlib import Path

import workflows
from exceptions_core import (
    classify_record,
    compute_overview,
    enrich_with_investigations,
    filter_and_sort_records,
    load_match_records,
    reconcile_records,
    sum_matching_rows,
)


class ExceptionsCoreTests(unittest.TestCase):
    def test_categories_and_differences(self):
        matched = classify_record("PAY-1", 1000, [("pay1", 400), ("PAY-1", 600)])
        self.assertEqual(matched["category"], "matched")
        self.assertEqual(matched["settled"], 1000)
        self.assertEqual(matched["difference"], 0)
        self.assertEqual(matched["row_count"], 2)

        missing = classify_record("PAY-2", 1500, [])
        self.assertEqual(missing["category"], "missing")
        self.assertIsNone(missing["settled"])
        self.assertEqual(missing["settled_formatted"], "No settlement row")
        self.assertEqual(missing["difference"], 1500)
        self.assertEqual(missing["row_count"], 0)

        short = classify_record("PAY-3", 1500, [("pay-3", 900)])
        self.assertEqual(short["category"], "short")
        self.assertEqual(short["settled"], 900)
        self.assertEqual(short["difference"], 600)

        excess = classify_record("PAY-4", 1500, [("pay-4", 1800)])
        self.assertEqual(excess["category"], "excess")
        self.assertEqual(excess["settled"], 1800)
        self.assertEqual(excess["difference"], 300)

    def test_zero_amount_row_is_matched_not_missing(self):
        rec = classify_record("tx-3", 0, [("TX3", 0)])
        self.assertEqual(rec["category"], "matched")
        self.assertEqual(rec["settled"], 0)
        self.assertEqual(rec["difference"], 0)
        self.assertEqual(rec["row_count"], 1)

        rec_missing = classify_record("tx-3", 0, [])
        self.assertEqual(rec_missing["category"], "missing")
        self.assertIsNone(rec_missing["settled"])
        self.assertEqual(rec_missing["difference"], 0)

    def test_split_rows_not_deduplicated_by_amount(self):
        rec = classify_record("PAY-9", 1000, [("pay9", 500), ("PAY-9", 500)])
        self.assertEqual(rec["category"], "matched")
        self.assertEqual(rec["settled"], 1000)
        self.assertEqual(rec["row_count"], 2)

    def test_normalized_ref_grouping_across_variants(self):
        records = reconcile_records(
            [
                ("PAY49", 500, [("pay-49", 200)]),
                ("Pay-49", 500, [(" pay49 ", 300)]),
                (" pay-49 ", 200, []),
            ]
        )
        self.assertEqual(len(records), 1)
        rec = records[0]
        self.assertEqual(rec["ref"], "PAY49")
        self.assertEqual(rec["expected"], 1200)
        self.assertEqual(rec["settled"], 500)
        self.assertEqual(rec["difference"], 700)
        self.assertEqual(rec["category"], "short")

    def test_negative_amounts_handled_consistently(self):
        rec = classify_record("NEG-1", -500, [])
        self.assertEqual(rec["category"], "missing")
        self.assertEqual(rec["difference"], 500)

        rec_short = classify_record("NEG-2", -500, [("neg2", -700)])
        self.assertEqual(rec_short["category"], "short")
        self.assertEqual(rec_short["difference"], 200)

    def test_matched_excluded_from_default_exception_queue(self):
        recs = reconcile_records(
            [
                ("PAY-1", 100, [("PAY1", 100)]),
                ("PAY-2", 200, []),
            ]
        )
        enriched = enrich_with_investigations(recs, {})
        queue = filter_and_sort_records(enriched)
        self.assertEqual([r["ref"] for r in queue], ["PAY2"])
        full = filter_and_sort_records(enriched, include_matched=True)
        self.assertEqual(len(full), 2)

    def test_filters_search_and_sort_combinations(self):
        recs = reconcile_records(
            [
                ("Pay-10", 500, []),
                ("PAY-20", 1000, [("pay20", 400)]),
                ("INV-30", 1000, [("inv30", 1200)]),
                ("PAY-40", 300, [("pay40", 300)]),
            ]
        )
        inv = {
            "PAY10": {"status": "investigating", "updated_at": "2026-11-28T05:00:00Z", "note_count": 1},
            "PAY20": {"status": "open", "updated_at": "2026-11-28T06:00:00Z", "note_count": 0},
        }
        enriched = enrich_with_investigations(recs, inv)

        # Search matches both normalized ("PAY10") and display ("Pay-10")
        self.assertEqual(
            [r["ref"] for r in filter_and_sort_records(enriched, q="pay-10")],
            ["PAY10"],
        )
        self.assertEqual(
            [r["ref"] for r in filter_and_sort_records(enriched, q="PAY10")],
            ["PAY10"],
        )

        # Combined AND: search "pay" + status "open" -> PAY20
        self.assertEqual(
            [r["ref"] for r in filter_and_sort_records(enriched, q="pay", status="open")],
            ["PAY20"],
        )

        # Sort by difference asc
        self.assertEqual(
            [r["ref"] for r in filter_and_sort_records(enriched, sort_by="difference", sort_dir="asc")],
            ["INV30", "PAY10", "PAY20"],
        )

        # Sort by last_updated desc (items with None last_updated stay at bottom)
        self.assertEqual(
            [r["ref"] for r in filter_and_sort_records(enriched, sort_by="last_updated", sort_dir="desc")],
            ["PAY20", "PAY10", "INV30"],
        )

    def test_consistency_against_entire_data_jsonl(self):
        data_path = Path(__file__).with_name("data.jsonl")
        records = load_match_records(data_path)
        self.assertEqual(len(records), 2000)

        import json

        with data_path.open(encoding="utf-8") as fh:
            raw_matches = [
                json.loads(line)["inputs"]
                for line in fh
                if json.loads(line)["operation"] == "match"
            ]

        for (ref, expected, rows), rec in zip(raw_matches, records):
            wf_cat = workflows.match(ref, expected, rows)
            self.assertEqual(rec["category"], wf_cat)
            settled, _ = sum_matching_rows(ref, rows)
            if settled is None:
                derived = "missing"
            elif settled == expected:
                derived = "matched"
            elif settled < expected:
                derived = "short"
            else:
                derived = "excess"
            self.assertEqual(derived, wf_cat)

    def test_seeded_random_property_consistency(self):
        rng = random.Random(20261128)
        for _ in range(25):
            n = rng.randint(0, 40)
            raw = []
            for idx in range(n):
                ref = f"Pay-{idx:03d}"
                expected = rng.randint(0, 5000)
                k = rng.randint(0, 3)
                rows = []
                for _r in range(k):
                    variant = rng.choice([f"pay{idx:03d}", f" PAY-{idx:03d} ", f"OTHER-{idx}"])
                    rows.append((variant, rng.randint(0, 3000)))
                raw.append((ref, expected, rows))

            records = reconcile_records(raw)
            overview = compute_overview(records, {})
            self.assertEqual(
                overview["matched"] + overview["missing"] + overview["short"] + overview["excess"],
                overview["total_records"],
            )
            for rec in records:
                # Look up raw row for this ref
                raw_entry = next(r for r in raw if workflows.normalize_ref(r[0]) == rec["ref"])
                self.assertEqual(rec["category"], workflows.match(*raw_entry))


if __name__ == "__main__":
    unittest.main()
