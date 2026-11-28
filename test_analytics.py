import unittest

from analytics_core import HIGH_MATCH_RATE_THRESHOLD, build_analytics
from exceptions_core import compute_overview, reconcile_records


class AnalyticsCoreTests(unittest.TestCase):
    def test_empty_dataset_safe_ratios_and_insight(self):
        payload = build_analytics([], {}, [])
        self.assertEqual(payload["kpis"]["total_records"], 0)
        self.assertEqual(payload["kpis"]["success_rate"], 0.0)
        self.assertEqual(payload["kpis"]["exception_rate"], 0.0)
        self.assertEqual(payload["kpis"]["total_expected"], 0)
        self.assertEqual(payload["kpis"]["total_settled"], 0)
        self.assertEqual(payload["insights"][0]["id"], "empty_dataset")
        self.assertEqual(payload["needs_attention"], [])

    def test_single_matched_record_100_percent(self):
        recs = reconcile_records([("PAY-1", 1000, [("pay1", 1000)])])
        payload = build_analytics(recs, {}, [])
        self.assertEqual(payload["kpis"]["success_rate"], 100.0)
        self.assertEqual(payload["kpis"]["exception_rate"], 0.0)
        self.assertEqual(payload["kpis"]["total_exceptions"], 0)
        self.assertEqual([i["id"] for i in payload["insights"]], ["no_exceptions"])

    def test_zero_percent_success_rate_and_identity(self):
        recs = reconcile_records(
            [
                ("PAY-1", 1000, []),
                ("PAY-2", 2000, [("pay2", 1500)]),
                ("PAY-3", 3000, [("pay3", 3400)]),
            ]
        )
        payload = build_analytics(recs, {}, [])
        self.assertEqual(payload["kpis"]["success_rate"], 0.0)
        self.assertEqual(payload["kpis"]["exception_rate"], 100.0)
        self.assertEqual(payload["kpis"]["total_expected"], 6000)
        # Missing PAY-1 contributes nothing to total_settled
        self.assertEqual(payload["kpis"]["total_settled"], 4900)
        self.assertEqual(payload["kpis"]["unsettled_missing_expected"], 1000)
        self.assertEqual(payload["kpis"]["total_shortfall"], 500)
        self.assertEqual(payload["kpis"]["total_excess"], 400)
        # Net variance over records with rows (PAY-2, PAY-3): 4900 - 5000 = -100
        self.assertEqual(payload["kpis"]["net_variance"], -100)
        ident = payload["reconciliation_identity"]
        self.assertEqual(ident["total_expected"], ident["rhs_sum"])

    def test_insights_firing_and_not_firing_and_resolved_rules(self):
        # Dataset with 10 records: 9 matched, 1 missing -> 90.0% match rate -> high_match_rate fires
        raw = [(f"M-{i}", 1000, [(f"M{i}", 1000)]) for i in range(9)]
        raw.append(("MISS-1", 500, []))
        recs = reconcile_records(raw)

        # Case A: unresolved
        p_open = build_analytics(recs, {}, [])
        ids_open = {i["id"] for i in p_open["insights"]}
        self.assertIn("unresolved_backlog", ids_open)
        self.assertIn("high_match_rate", ids_open)
        self.assertNotIn("no_exceptions", ids_open)
        self.assertNotIn("all_resolved", ids_open)
        self.assertNotIn("largest_shortfall", ids_open)
        self.assertNotIn("largest_excess", ids_open)
        self.assertGreaterEqual(p_open["kpis"]["success_rate"], HIGH_MATCH_RATE_THRESHOLD)

        # Case B: resolved stays an exception, does not become matched
        inv = {"MISS1": {"status": "resolved", "updated_at": "2026-11-28T05:00:00Z", "note_count": 1}}
        p_res = build_analytics(recs, inv, [])
        ids_res = {i["id"] for i in p_res["insights"]}
        self.assertEqual(p_res["kpis"]["matched"], 9)
        self.assertEqual(p_res["kpis"]["total_exceptions"], 1)
        self.assertEqual(p_res["kpis"]["resolved"], 1)
        self.assertEqual(p_res["kpis"]["unresolved"], 0)
        self.assertIn("all_resolved", ids_res)
        self.assertNotIn("unresolved_backlog", ids_res)
        self.assertEqual(p_res["needs_attention"], [])

    def test_dashboard_and_center_overview_consistency_after_status_change(self):
        recs = reconcile_records(
            [
                ("PAY-1", 1000, [("pay1", 1000)]),
                ("PAY-2", 1000, []),
                ("PAY-3", 1000, [("pay3", 700)]),
                ("PAY-4", 1000, [("pay4", 1200)]),
            ]
        )
        inv = {}
        center_before = compute_overview(recs, inv)
        dash_before = build_analytics(recs, inv, [])["overview"]
        self.assertEqual(center_before, dash_before)

        inv["PAY2"] = {"status": "investigating", "updated_at": "2026-11-28T05:00:00Z", "note_count": 0}
        inv["PAY3"] = {"status": "resolved", "updated_at": "2026-11-28T05:01:00Z", "note_count": 1}
        center_after = compute_overview(recs, inv)
        dash_after = build_analytics(recs, inv, [])["overview"]
        self.assertEqual(center_after, dash_after)
        self.assertEqual(dash_after["unresolved"], 2)  # PAY2 investigating + PAY4 open
        self.assertEqual(dash_after["resolved"], 1)

    def test_needs_attention_priority_and_no_fake_ages(self):
        recs = reconcile_records(
            [
                ("EXC-1", 1000, [("exc1", 1500)]),   # excess 500, open
                ("SH-1", 1000, [("sh1", 400)]),      # short 600, open
                ("MISS-1", 500, []),                 # missing 500, investigating
                ("MISS-2", 300, []),                 # missing 300, open
            ]
        )
        inv = {"MISS1": {"status": "investigating", "updated_at": "2026-11-28T05:00:00Z", "note_count": 0}}
        payload = build_analytics(recs, inv, [])
        ranked = payload["needs_attention"]
        # Missing ranks above short, which ranks above excess; within missing higher diff first
        self.assertEqual([r["ref"] for r in ranked], ["MISS1", "MISS2", "SH1", "EXC1"])
        # No fake timestamps on untouched items
        miss2 = next(r for r in ranked if r["ref"] == "MISS2")
        self.assertIsNone(miss2["last_updated"])


if __name__ == "__main__":
    unittest.main()
