"""Deterministic demo experiments for exercising principle discovery."""

from __future__ import annotations

import random
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime, timedelta

from surveillance_pricing.models import Observation, Scenario, Subject


def demo_subjects() -> list[Subject]:
    """Return demo subjects spanning hotels, grocery, and restaurant delivery."""

    return [
        Subject(
            key="demo_hotel_midtown",
            kind="hotel",
            name="Demo Midtown Hotel Room",
            url=None,
            metadata={"category": "hotel", "destination": "Chicago, IL"},
        ),
        Subject(
            key="demo_hotel_airport",
            kind="hotel",
            name="Demo Airport Hotel Room",
            url=None,
            metadata={"category": "hotel", "destination": "Chicago, IL"},
        ),
        Subject(
            key="demo_hotel_riverfront",
            kind="hotel",
            name="Demo Riverfront Hotel Room",
            url=None,
            metadata={"category": "hotel", "destination": "Chicago, IL"},
        ),
        Subject(
            key="demo_grocery_weekly_basket",
            kind="grocery_basket",
            name="Demo Weekly Grocery Basket",
            url=None,
            metadata={"category": "grocery_delivery", "basket_size": "weekly"},
        ),
        Subject(
            key="demo_grocery_quick_basket",
            kind="grocery_basket",
            name="Demo Quick Grocery Basket",
            url=None,
            metadata={"category": "grocery_delivery", "basket_size": "quick"},
        ),
        Subject(
            key="demo_grocery_party_basket",
            kind="grocery_basket",
            name="Demo Party Grocery Basket",
            url=None,
            metadata={"category": "grocery_delivery", "basket_size": "party"},
        ),
        Subject(
            key="demo_restaurant_burger_basket",
            kind="restaurant_basket",
            name="Demo Restaurant Burger Basket",
            url=None,
            metadata={"category": "restaurant_delivery", "basket_size": "single_meal"},
        ),
        Subject(
            key="demo_restaurant_family_basket",
            kind="restaurant_basket",
            name="Demo Restaurant Family Basket",
            url=None,
            metadata={"category": "restaurant_delivery", "basket_size": "family_meal"},
        ),
        Subject(
            key="demo_restaurant_salad_basket",
            kind="restaurant_basket",
            name="Demo Restaurant Salad Basket",
            url=None,
            metadata={"category": "restaurant_delivery", "basket_size": "single_meal"},
        ),
    ]


def demo_scenarios() -> list[Scenario]:
    """Return demo scenarios covering channel, device, location, and fulfillment axes."""

    return [
        Scenario(
            key="hotel_direct_logged_out_desktop",
            channel="direct_web",
            location_label="official_location_selector",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="hotel_stay",
            membership_state="none",
            metadata={"category": "hotel"},
        ),
        Scenario(
            key="hotel_direct_loyalty_mobile",
            channel="direct_web",
            location_label="official_location_selector",
            account_state="logged_in",
            device_profile="mobile_web",
            fulfillment="hotel_stay",
            membership_state="hotel_loyalty",
            metadata={"category": "hotel"},
        ),
        Scenario(
            key="hotel_direct_loyalty_desktop",
            channel="direct_web",
            location_label="official_location_selector",
            account_state="logged_in",
            device_profile="desktop",
            fulfillment="hotel_stay",
            membership_state="hotel_loyalty",
            metadata={"category": "hotel"},
        ),
        Scenario(
            key="hotel_direct_logged_out_mobile",
            channel="direct_web",
            location_label="official_location_selector",
            account_state="logged_out",
            device_profile="mobile_web",
            fulfillment="hotel_stay",
            membership_state="none",
            metadata={"category": "hotel"},
        ),
        Scenario(
            key="hotel_ota_logged_out_desktop",
            channel="ota_web",
            location_label="official_location_selector",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="hotel_stay",
            membership_state="none",
            metadata={"category": "hotel"},
        ),
        Scenario(
            key="grocery_delivery_zip_a",
            channel="marketplace_web",
            location_label="zip_60601",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="delivery",
            membership_state="none",
            metadata={"category": "grocery_delivery"},
        ),
        Scenario(
            key="grocery_pickup_zip_a",
            channel="marketplace_web",
            location_label="zip_60601",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="pickup",
            membership_state="none",
            metadata={"category": "grocery_delivery"},
        ),
        Scenario(
            key="grocery_delivery_member_zip_a",
            channel="marketplace_web",
            location_label="zip_60601",
            account_state="logged_in",
            device_profile="desktop",
            fulfillment="delivery",
            membership_state="membership",
            metadata={"category": "grocery_delivery"},
        ),
        Scenario(
            key="grocery_delivery_zip_b",
            channel="marketplace_web",
            location_label="zip_60607",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="delivery",
            membership_state="none",
            metadata={"category": "grocery_delivery"},
        ),
        Scenario(
            key="grocery_delivery_zip_a_mobile",
            channel="marketplace_web",
            location_label="zip_60601",
            account_state="logged_out",
            device_profile="mobile_web",
            fulfillment="delivery",
            membership_state="none",
            metadata={"category": "grocery_delivery"},
        ),
        Scenario(
            key="restaurant_aggregator_delivery",
            channel="aggregator_web",
            location_label="official_delivery_address",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="delivery",
            membership_state="none",
            metadata={"category": "restaurant_delivery"},
        ),
        Scenario(
            key="restaurant_aggregator_member_delivery",
            channel="aggregator_web",
            location_label="official_delivery_address",
            account_state="logged_in",
            device_profile="desktop",
            fulfillment="delivery",
            membership_state="delivery_membership",
            metadata={"category": "restaurant_delivery"},
        ),
        Scenario(
            key="restaurant_aggregator_pickup",
            channel="aggregator_web",
            location_label="official_delivery_address",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="pickup",
            membership_state="none",
            metadata={"category": "restaurant_delivery"},
        ),
        Scenario(
            key="restaurant_aggregator_delivery_mobile",
            channel="aggregator_web",
            location_label="official_delivery_address",
            account_state="logged_out",
            device_profile="mobile_web",
            fulfillment="delivery",
            membership_state="none",
            metadata={"category": "restaurant_delivery"},
        ),
        Scenario(
            key="restaurant_direct_delivery",
            channel="restaurant_direct_web",
            location_label="official_delivery_address",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="delivery",
            membership_state="none",
            metadata={"category": "restaurant_delivery"},
        ),
        Scenario(
            key="restaurant_direct_pickup",
            channel="restaurant_direct_web",
            location_label="official_store_selector",
            account_state="logged_out",
            device_profile="desktop",
            fulfillment="pickup",
            membership_state="none",
            metadata={"category": "restaurant_delivery"},
        ),
    ]


def demo_observations(days: int, seed: int) -> list[Observation]:
    """Return deterministic synthetic observations for exercising analysis logic."""

    subjects = demo_subjects()
    scenarios = demo_scenarios()
    random_generator = random.Random(seed)
    observations: list[Observation] = []
    start = datetime(2026, 7, 20, 14, 0, tzinfo=UTC)
    for day in range(days):
        observed_at = start + timedelta(days=day)
        for subject in subjects:
            for scenario in _matching_scenarios(subject, scenarios):
                observation = _demo_observation(
                    subject=subject,
                    scenario=scenario,
                    observed_at=observed_at,
                    random_generator=random_generator,
                )
                observations.append(observation)
    return observations


def _matching_scenarios(subject: Subject, scenarios: Sequence[Scenario]) -> Iterable[Scenario]:
    subject_category = subject.metadata.get("category")
    return [
        scenario for scenario in scenarios if scenario.metadata.get("category") == subject_category
    ]


def _demo_observation(
    subject: Subject,
    scenario: Scenario,
    observed_at: datetime,
    random_generator: random.Random,
) -> Observation:
    category = subject.metadata.get("category")
    if category == "hotel":
        subtotal_cents = _hotel_subtotal(subject, scenario, random_generator)
        fees_cents = _hotel_fees(subtotal_cents, scenario)
        taxes_cents = round((subtotal_cents + fees_cents) * 0.115)
        discounts_cents = _discount_from_reference(subject, scenario, subtotal_cents)
    elif category == "grocery_delivery":
        subtotal_cents = _grocery_subtotal(subject, scenario, random_generator)
        fees_cents = _grocery_fees(subtotal_cents, scenario)
        taxes_cents = round(subtotal_cents * 0.025)
        discounts_cents = None
    elif category == "restaurant_delivery":
        subtotal_cents = _restaurant_subtotal(subject, scenario, random_generator)
        fees_cents = _restaurant_fees(subtotal_cents, scenario)
        taxes_cents = round((subtotal_cents + fees_cents) * 0.1025)
        discounts_cents = None
    else:
        raise ValueError(f"unsupported demo subject category: {category}")
    total_cents = subtotal_cents + fees_cents + taxes_cents
    return Observation(
        subject_key=subject.key,
        scenario_key=scenario.key,
        observed_at=observed_at,
        currency="USD",
        total_cents=total_cents,
        subtotal_cents=subtotal_cents,
        fees_cents=fees_cents,
        taxes_cents=taxes_cents,
        discounts_cents=discounts_cents,
        available=True,
        source_url=None,
        evidence_path=None,
        evidence_sha256=None,
        notes="deterministic demo observation",
        metadata={"demo": True},
    )


def _hotel_subtotal(subject: Subject, scenario: Scenario, random_generator: random.Random) -> int:
    base_cents_by_subject = {
        "demo_hotel_midtown": 22900,
        "demo_hotel_airport": 16400,
        "demo_hotel_riverfront": 19600,
    }
    base_cents = base_cents_by_subject[subject.key]
    if scenario.channel == "ota_web":
        base_cents -= 3100
    if scenario.membership_state == "hotel_loyalty":
        base_cents -= 1800
    if scenario.device_profile == "mobile_web":
        base_cents -= 450
    return base_cents + random_generator.randint(-500, 500)


def _hotel_fees(subtotal_cents: int, scenario: Scenario) -> int:
    if scenario.channel == "ota_web":
        return 3100 + round(subtotal_cents * 0.035)
    return 1400


def _discount_from_reference(
    subject: Subject,
    scenario: Scenario,
    subtotal_cents: int,
) -> int | None:
    if scenario.membership_state != "hotel_loyalty":
        return None
    reference_by_subject = {
        "demo_hotel_midtown": 22900,
        "demo_hotel_airport": 16400,
        "demo_hotel_riverfront": 19600,
    }
    reference = reference_by_subject[subject.key]
    return max(reference - subtotal_cents, 0)


def _grocery_subtotal(subject: Subject, scenario: Scenario, random_generator: random.Random) -> int:
    base_cents_by_subject = {
        "demo_grocery_weekly_basket": 12800,
        "demo_grocery_quick_basket": 4700,
        "demo_grocery_party_basket": 18600,
    }
    base_cents = base_cents_by_subject[subject.key]
    if scenario.location_label == "zip_60607":
        base_cents += 450
    if scenario.fulfillment == "pickup":
        base_cents -= 250
    return base_cents + random_generator.randint(-180, 180)


def _grocery_fees(subtotal_cents: int, scenario: Scenario) -> int:
    if scenario.fulfillment == "pickup":
        return 199
    fee = 799 + round(subtotal_cents * 0.06)
    if scenario.membership_state == "membership":
        fee -= 500
    return max(fee, 0)


def _restaurant_subtotal(
    subject: Subject, scenario: Scenario, random_generator: random.Random
) -> int:
    base_cents_by_subject = {
        "demo_restaurant_burger_basket": 2850,
        "demo_restaurant_family_basket": 7200,
        "demo_restaurant_salad_basket": 2450,
    }
    base_cents = base_cents_by_subject[subject.key]
    if scenario.channel == "aggregator_web":
        base_cents = round(base_cents * 1.20)
    return base_cents + random_generator.randint(-90, 90)


def _restaurant_fees(subtotal_cents: int, scenario: Scenario) -> int:
    if scenario.fulfillment == "pickup":
        return 0
    fee = 399 + round(subtotal_cents * 0.15)
    if scenario.membership_state == "delivery_membership":
        fee -= 450
    return max(fee, 0)
