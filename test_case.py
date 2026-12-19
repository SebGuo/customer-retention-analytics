import unittest

import pandas as pd
from build import ROOT, required_per_arm


class RetentionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.risk = pd.read_csv(ROOT / "results/targeting.csv")
        cls.money = pd.read_csv(ROOT / "results/economics.csv")
        cls.trial = pd.read_csv(ROOT / "results/pilot.csv")

    def test_partition(self):
        groups = pd.read_csv(ROOT / "data/risk_bands.csv")
        self.assertEqual(groups.accounts.sum(), 1409)
        self.assertEqual(groups.churned.sum(), 374)
        self.assertTrue((groups.low.values[:-1] >= groups.high.values[1:]).all())
        self.assertTrue((groups.expected <= groups.accounts).all())
        self.assertEqual(self.risk.lift.iloc[-1], 1)

    def test_top_fifth(self):
        pool = self.risk.set_index("top_pct").loc[20]
        self.assertEqual((pool.contacts, pool.events), (282, 186))
        self.assertAlmostEqual(pool.capture_pct, 100 * 186 / 374, places=4)
        self.assertAlmostEqual(pool.lift, (186 / 282) / (374 / 1409), places=4)

    def test_holdout_reconciliation(self):
        calibration = pd.read_csv(ROOT / "results/calibration.csv")
        self.assertEqual(calibration.events.sum(), 374)
        self.assertEqual(calibration.accounts.sum(), 1409)
        scores = pd.read_csv(ROOT / "data/models.csv").set_index("model")
        self.assertEqual(len(scores), 3)
        self.assertAlmostEqual(scores.loc["Lab logistic", "auc"], 0.842, places=3)
        self.assertEqual(scores.loc["Service logistic", "features"], 26)

    def test_financial_scenarios(self):
        r = self.money
        self.assertEqual(len(r), 900)
        zero = r.query("effect_pct==0")
        self.assertTrue((zero.net == -zero.spend).all())
        base = r.query(
            "effect_pct==10 and contact_cost==4 and value_per_save==100 and top_pct==20"
        ).iloc[0]
        self.assertEqual(base.net, 732)
        self.assertAlmostEqual(base.break_even_points, 4)
        self.assertAlmostEqual(base.break_even_relative_pct, 6.0645)

    def test_power(self):
        self.assertEqual(required_per_arm(186 / 282, 0.10), 844)
        self.assertEqual(len(self.trial), 80)
        for _, xs in self.trial.groupby("top_pct"):
            self.assertTrue(xs.required.is_monotonic_decreasing)
        with self.assertRaises(ValueError):
            required_per_arm(0.5, 0)

    def test_aggregate_only(self):
        for folder in ("data", "results"):
            for file in (ROOT / folder).glob("*.csv"):
                self.assertNotIn("customerID", pd.read_csv(file).columns)
        self.assertNotIn("customerID", (ROOT / "index.html").read_text())
