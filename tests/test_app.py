import csv
import os
import tempfile
import unittest

from engine import calculate_plan
from exporters import write_csv


class EngineTests(unittest.TestCase):
    def test_legacy_activity_multiplier_is_supported(self):
        plan = calculate_plan({
            "sex": "male",
            "age": 30,
            "height": 169,
            "weight": 85,
            "steps": 4500,
            "activity": 1.55,
            "goal": "recomp",
        })
        self.assertEqual(plan["tdee"], round(plan["bmr"] * 1.55))

    def test_ui_goal_aliases_match_engine_goals(self):
        cut = calculate_plan({"goal": "fat_loss", "weight": 85})
        bulk = calculate_plan({"goal": "lean_bulk", "weight": 85})
        maintain = calculate_plan({"goal": "maintenance", "weight": 85})
        self.assertEqual(cut["targetKcal"], calculate_plan({"goal": "cut", "weight": 85})["targetKcal"])
        self.assertEqual(bulk["targetKcal"], calculate_plan({"goal": "bulk", "weight": 85})["targetKcal"])
        self.assertEqual(maintain["targetKcal"], calculate_plan({"goal": "maintain", "weight": 85})["targetKcal"])

    def test_invalid_profile_values_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_plan({"age": "not-a-number"})
        with self.assertRaises(ValueError):
            calculate_plan({"age": float("inf")})


class ExportTests(unittest.TestCase):
    def test_csv_export_writes_advisory_row(self):
        profile = {"sex": "male", "age": 30, "height": 169, "weight": 85, "goal": "recomp", "diet": "veg"}
        plan = calculate_plan(profile)
        fd, path = tempfile.mkstemp(suffix=".csv")
        os.close(fd)
        try:
            write_csv(path, profile, plan, [], {"kcal": 0, "p": 0, "c": 0, "f": 0})
            with open(path, "r", encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
            self.assertTrue(any(row and row[0] == "Health Advisory" for row in rows))
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
