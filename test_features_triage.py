import unittest
import workflows
import product


class WorkflowBoundaryRegressionTests(unittest.TestCase):
    def test_net_deduplicates_by_id_keeps_first_occurrence(self):
        self.assertEqual(workflows.net([("A-01", 1000), ("A-01", 1000)]), 1000)

    def test_net_keeps_distinct_ids_with_identical_amounts(self):
        self.assertEqual(workflows.net([("a", 500), ("b", 500)]), 1000)

    def test_net_empty_and_zero_events(self):
        self.assertEqual(workflows.net([]), 0)
        self.assertEqual(workflows.net([("z1", 0), ("z1", 0)]), 0)

    def test_state_boundaries(self):
        self.assertEqual(workflows.state(1000, 0), "captured")
        self.assertEqual(workflows.state(1000, 200), "partial")
        self.assertEqual(workflows.state(1000, 1000), "refunded")
        self.assertEqual(workflows.state(1000, -1), "invalid")
        self.assertEqual(workflows.state(1000, 1001), "invalid")
        self.assertEqual(workflows.state(0, 0), "invalid")

    def test_match_zero_present_vs_missing(self):
        self.assertEqual(workflows.match("tx-3", 0, [("TX3", 0)]), "matched")
        self.assertEqual(workflows.match("tx-3", 0, []), "missing")

    def test_match_normalization_and_multiple_rows(self):
        rows = [(" s-1 ", 500), ("S1", 500)]
        self.assertEqual(workflows.match("s-1", 1000, rows), "matched")
        self.assertEqual(workflows.match("s-1", 1100, rows), "short")
        self.assertEqual(workflows.match("s-1", 900, rows), "excess")


class OrphanSettlementRecoveryTests(unittest.TestCase):
    def test_detects_orphan_settlement_and_suggests_exact_shortfall_match(self):
        tables = dict((title, rows) for title, _, rows in product.evaluate({
            "events": [["A", "A-01", "1000"], ["A", "A-01", "1000"], ["B", "B-01", "1000"]],
            "settled": [["S-01", "A", "500"], ["S-02", "A", "500"], ["S-03", "B", "900"], ["S-04", "B-ADJ", "100"]],
            "refunds": [["A", "1000", "0"], ["B", "1000", "200"]],
            "notes": [[" b ", "Check orphan line S-04"]],
        }))
        summary = tables["Shift Handover Summary"][0]
        self.assertEqual(summary, [2, 1, 1, 2000, 1000, 100])

        exceptions = tables["Follow-up exceptions (Priority Ranked)"]
        self.assertEqual(len(exceptions), 1)
        self.assertEqual(exceptions[0][0], "B")
        self.assertIn("Auto-match candidate: Orphan line S-04", exceptions[0][5])

        orphans = tables["Orphan / Unlinked Settlements (Ghost Payouts)"]
        self.assertEqual(len(orphans), 1)
        self.assertEqual(orphans[0][0], "S-04")
        self.assertEqual(orphans[0][2], 100)

    def test_no_false_positive_recovery_when_orphan_amount_does_not_match(self):
        tables = dict((title, rows) for title, _, rows in product.evaluate({
            "events": [["B", "B-01", "1000"]],
            "settled": [["S-03", "B", "900"], ["S-99", "GHOST", "250"]],
            "refunds": [["B", "1000", "0"]],
            "notes": [],
        }))
        exceptions = tables["Follow-up exceptions (Priority Ranked)"]
        self.assertNotIn("Auto-match candidate", exceptions[0][5])
        self.assertEqual(len(tables["Orphan / Unlinked Settlements (Ghost Payouts)"]), 1)

    def test_orphan_is_not_recommended_for_multiple_equal_shortfalls(self):
        tables = dict((title, rows) for title, _, rows in product.evaluate({
            "events": [["A", "A-01", "1000"], ["B", "B-01", "1000"]],
            "settled": [["S-A", "A", "900"], ["S-B", "B", "900"], ["S-X", "GHOST", "100"]],
            "refunds": [["A", "1000", "0"], ["B", "1000", "0"]],
            "notes": [],
        }))
        exceptions = tables["Follow-up exceptions (Priority Ranked)"]
        self.assertEqual(len(exceptions), 2)
        self.assertTrue(all("Auto-match candidate" not in row[5] for row in exceptions))
        self.assertEqual(tables["Shift Handover Summary"][0], [2, 2, 1, 2000, 0, 100])

    def test_ambiguous_orphan_amounts_do_not_produce_a_recommendation(self):
        tables = dict((title, rows) for title, _, rows in product.evaluate({
            "events": [["A", "A-01", "1000"]],
            "settled": [["S-A", "A", "900"], ["S-X1", "GHOST-1", "100"], ["S-X2", "GHOST-2", "100"]],
            "refunds": [["A", "1000", "0"]],
            "notes": [],
        }))
        exception = tables["Follow-up exceptions (Priority Ranked)"][0]
        self.assertNotIn("Auto-match candidate", exception[5])

    def test_malformed_note_raises_clear_error(self):
        with self.assertRaises(ValueError):
            product.evaluate({
                "events": [["A", "A-01", "1000"]],
                "settled": [["S1", "A", "1000"]],
                "refunds": [["A", "1000", "0"]],
                "notes": [["A"]],
            })


if __name__ == "__main__":
    unittest.main()
