import unittest

from mission_supply.service import RiskService


class ServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = RiskService.build(rows=700, seed=12)

    def test_model_has_useful_discrimination(self):
        self.assertGreater(self.service.metrics["roc_auc"], 0.75)

    def test_score_returns_explanation(self):
        result = self.service.score(
            {
                "distance_km": 1800,
                "supplier_reliability": 0.72,
                "weather_severity": 0.6,
                "border_crossings": 2,
                "inventory_days": 3,
                "part_criticality": 5,
                "demand_rate": 18,
                "expedite": 0,
            }
        )
        self.assertIn(result["risk_band"], {"low", "guarded", "high", "critical"})
        self.assertEqual(len(result["drivers"]), 3)
        self.assertGreaterEqual(result["priority_score"], 0)
        self.assertLessEqual(result["priority_score"], 100)

    def test_invalid_payload_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Missing fields"):
            self.service.score({"distance_km": 200})

    def test_ranked_worklist_descends(self):
        scores = self.service.ranked_shipments()["priority_score"].tolist()
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_summary_reports_feature_influence(self):
        importance = self.service.summary()["feature_importance"]
        self.assertEqual(set(importance), {
            "distance_km",
            "supplier_reliability",
            "weather_severity",
            "border_crossings",
            "inventory_days",
            "part_criticality",
            "demand_rate",
            "expedite",
        })


if __name__ == "__main__":
    unittest.main()
