import tempfile
import unittest
from pathlib import Path

from surveillance_pricing.cli import main


class CliTests(unittest.TestCase):
    def test_cli_runs_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            workspace = Path(temporary_directory)
            database_path = workspace / "price-lab.sqlite3"
            plan_path = workspace / "hotel-plan.json"
            report_path = workspace / "report.md"
            sweep_report_path = workspace / "sweep-report.md"

            self.assertEqual(main(["template", "--kind", "hotel", "--output", str(plan_path)]), 0)
            self.assertEqual(main(["init", "--db", str(database_path)]), 0)
            self.assertEqual(main(["seed-demo", "--db", str(database_path), "--days", "2"]), 0)
            self.assertEqual(
                main(["load-plan", "--db", str(database_path), "--plan", str(plan_path)]),
                0,
            )
            self.assertEqual(
                main(
                    [
                        "add-observation",
                        "--db",
                        str(database_path),
                        "--subject",
                        "example_hotel_room",
                        "--scenario",
                        "direct_desktop_logged_out",
                        "--total",
                        "219.41",
                        "--subtotal",
                        "189.00",
                        "--fees",
                        "18.50",
                        "--taxes",
                        "11.91",
                    ]
                ),
                0,
            )
            self.assertEqual(
                main(["analyze", "--db", str(database_path), "--output", str(report_path)]),
                0,
            )
            self.assertEqual(
                main(
                    [
                        "run-sweeps",
                        "--iterations",
                        "100",
                        "--seed",
                        "7",
                        "--output",
                        str(sweep_report_path),
                    ]
                ),
                0,
            )

            report = report_path.read_text(encoding="utf-8")
            sweep_report = sweep_report_path.read_text(encoding="utf-8")

        self.assertIn("Surveillance Pricing Report", report)
        self.assertIn("USD 219.41", report)
        self.assertIn("Lever Sweep Results", sweep_report)


if __name__ == "__main__":
    unittest.main()
