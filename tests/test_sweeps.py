import unittest

from surveillance_pricing.sweeps import render_sweep_report, run_sweeps


class SweepTests(unittest.TestCase):
    def test_sweeps_rank_restaurant_pickup_as_large_savings_lever(self) -> None:
        summaries = run_sweeps(iterations=1000, seed=20260720)

        top_keys = {summary.key for summary in summaries[:3]}

        self.assertIn("restaurant_direct_pickup", top_keys)

    def test_sweep_report_renders_ranked_table(self) -> None:
        summaries = run_sweeps(iterations=100, seed=7)
        report = render_sweep_report(summaries)

        self.assertIn("Lever Sweep Results", report)
        self.assertIn("Annual Median", report)


if __name__ == "__main__":
    unittest.main()
