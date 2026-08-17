import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from surveillance_pricing.analysis import (
    find_controlled_principles,
    find_fee_inversions,
    find_principles,
    render_markdown_report,
)
from surveillance_pricing.database import PricingRepository
from surveillance_pricing.demo import demo_observations, demo_scenarios, demo_subjects
from surveillance_pricing.models import Observation
from surveillance_pricing.plans import load_plan, write_template


class RepositoryAndAnalysisTests(unittest.TestCase):
    def test_repository_stores_observations_and_report_finds_best_scenario(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            workspace = Path(temporary_directory)
            database_path = workspace / "prices.sqlite3"
            plan_path = workspace / "hotel-plan.json"
            write_template("hotel", plan_path)
            plan = load_plan(plan_path)

            repository = PricingRepository(database_path)
            repository.initialize()
            repository.upsert_subjects(plan.subjects)
            repository.upsert_scenarios(plan.scenarios)

            repository.add_observation(
                Observation(
                    subject_key="example_hotel_room",
                    scenario_key="direct_desktop_logged_out",
                    observed_at=datetime.fromisoformat("2026-07-20T10:00:00+00:00"),
                    currency="USD",
                    total_cents=22000,
                    subtotal_cents=20000,
                    fees_cents=1000,
                    taxes_cents=1000,
                    discounts_cents=None,
                    available=True,
                    source_url="https://example.com/hotel",
                    evidence_path=None,
                    evidence_sha256=None,
                    notes=None,
                    metadata={},
                )
            )
            repository.add_observation(
                Observation(
                    subject_key="example_hotel_room",
                    scenario_key="direct_mobile_loyalty",
                    observed_at=datetime.fromisoformat("2026-07-20T10:05:00+00:00"),
                    currency="USD",
                    total_cents=19800,
                    subtotal_cents=18000,
                    fees_cents=900,
                    taxes_cents=900,
                    discounts_cents=2200,
                    available=True,
                    source_url="https://example.com/hotel",
                    evidence_path=None,
                    evidence_sha256=None,
                    notes=None,
                    metadata={},
                )
            )

            report = render_markdown_report(
                repository.list_subjects(),
                repository.list_scenarios(),
                repository.list_observations(),
            )

        self.assertIn("USD 198.00", report)
        self.assertIn("direct_web / official_location_selector / logged_in", report)

    def test_demo_data_finds_broad_principles(self) -> None:
        subjects = demo_subjects()
        scenarios = demo_scenarios()
        observations = demo_observations(days=7, seed=20260720)

        findings = find_principles(subjects, scenarios, observations)
        compact_findings = {
            (finding.segment, finding.axis, finding.lower_value, finding.higher_value): finding
            for finding in findings
        }

        pickup_beats_delivery = compact_findings[
            ("grocery_delivery", "fulfillment", "pickup", "delivery")
        ]
        direct_beats_aggregator = compact_findings[
            ("restaurant_delivery", "channel", "restaurant_direct_web", "aggregator_web")
        ]

        self.assertEqual(pickup_beats_delivery.confidence, "strong")
        self.assertGreater(pickup_beats_delivery.mean_delta_cents, 1000)
        self.assertEqual(direct_beats_aggregator.confidence, "strong")
        self.assertGreater(direct_beats_aggregator.mean_delta_cents, 1000)

    def test_demo_data_finds_controlled_principles(self) -> None:
        subjects = demo_subjects()
        scenarios = demo_scenarios()
        observations = demo_observations(days=7, seed=20260720)

        findings = find_controlled_principles(subjects, scenarios, observations)
        compact_findings = {
            (finding.segment, finding.axis, finding.lower_value, finding.higher_value): finding
            for finding in findings
        }

        pickup_beats_delivery = compact_findings[
            ("restaurant_delivery", "fulfillment", "pickup", "delivery")
        ]

        self.assertEqual(pickup_beats_delivery.confidence, "strong")
        self.assertEqual(pickup_beats_delivery.co_varied_axes, ())

    def test_demo_data_finds_fee_inversions(self) -> None:
        subjects = demo_subjects()
        scenarios = demo_scenarios()
        observations = demo_observations(days=7, seed=20260720)

        inversions = find_fee_inversions(subjects, scenarios, observations)

        self.assertTrue(
            any(inversion.subject_key == "demo_hotel_midtown" for inversion in inversions)
        )


if __name__ == "__main__":
    unittest.main()
