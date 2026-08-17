import tempfile
import unittest
from pathlib import Path

from surveillance_pricing.plans import load_plan, write_template


class PlanTests(unittest.TestCase):
    def test_write_and_load_hotel_template(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            plan_path = Path(temporary_directory) / "hotel-plan.json"

            write_template("hotel", plan_path)
            plan = load_plan(plan_path)

        self.assertEqual(plan.experiment_key, "hotel_price_watch")
        self.assertEqual(len(plan.subjects), 1)
        self.assertEqual(len(plan.scenarios), 3)


if __name__ == "__main__":
    unittest.main()
