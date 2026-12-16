import glob, json, os, unittest
ROOT = os.path.dirname(os.path.dirname(__file__))
class TestProject(unittest.TestCase):
    def test_twentyfive_queries(self):
        self.assertEqual(len(glob.glob(os.path.join(ROOT, "queries", "*.sql"))), 25)
    def test_labels(self):
        s = json.load(open(os.path.join(ROOT, "results", "summary.json")))
        self.assertIn("MODELED", s["modeled_eu_contribution_per_order_eur"]["label"])
        self.assertIn("repeat-user", s["sampling_caveat"])
    def test_no_raw_data_tracked_paths(self):
        gi = open(os.path.join(ROOT, ".gitignore")).read()
        self.assertIn("data/", gi); self.assertIn("warehouse.db", gi)
    def test_provenance_mentions_licenses(self):
        p = open(os.path.join(ROOT, "DATA_PROVENANCE.md")).read()
        for token in ["CC BY 4.0", "CC BY-NC-SA", "MIT", "Stockholm"]:
            self.assertIn(token, p)
if __name__ == "__main__":
    unittest.main()

class TestUpgrade(unittest.TestCase):
    def test_robustness_labels(self):
        r = json.load(open(os.path.join(ROOT, "results", "robustness.json")))
        self.assertIn("MODELED", r["modeled_eu_correlated_mc"]["label"])
        self.assertIn("bootstrap", r["district_ranking_uncertainty"]["label"])
    def test_calibration_observed(self):
        c = json.load(open(os.path.join(ROOT, "results", "europe_calibration.json")))
        self.assertIn("OBSERVED", c["label"]); self.assertEqual(len(c["rows"]), 6)
    def test_no_degenerate_bootstrap(self):
        s = json.load(open(os.path.join(ROOT, "results", "summary.json")))
        self.assertNotIn("bootstrap_repeat_rate_ci95", s)
        self.assertIn("gap_to_second_order_hours_conditional", s)
