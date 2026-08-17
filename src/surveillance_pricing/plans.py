"""Plan templates and validation for repeatable price experiments."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from surveillance_pricing.models import JsonObject, Scenario, Subject


@dataclass(frozen=True)
class ExperimentPlan:
    """Represents a validated experiment plan loaded from JSON."""

    experiment_key: str
    subjects: list[Subject]
    scenarios: list[Scenario]


def load_plan(path: Path) -> ExperimentPlan:
    """Load and validate an experiment plan from a JSON file."""

    with path.open("r", encoding="utf-8") as plan_file:
        raw_plan = cast(object, json.load(plan_file))
    if not isinstance(raw_plan, dict):
        raise ValueError("plan root must be an object")
    raw_plan = cast(dict[str, object], raw_plan)

    experiment_key = _required_string(raw_plan, "experiment_key")
    subjects = [_parse_subject(item) for item in _required_list(raw_plan, "subjects")]
    scenarios = [_parse_scenario(item) for item in _required_list(raw_plan, "scenarios")]
    return ExperimentPlan(
        experiment_key=experiment_key,
        subjects=subjects,
        scenarios=scenarios,
    )


def write_template(kind: str, path: Path) -> None:
    """Write one built-in plan template to a JSON file."""

    template = template_for(kind)
    with path.open("w", encoding="utf-8") as plan_file:
        json.dump(template, plan_file, indent=2, sort_keys=True)
        plan_file.write("\n")


def template_for(kind: str) -> JsonObject:
    """Return a built-in experiment template by kind."""

    templates = {
        "hotel": _hotel_template(),
        "grocery-delivery": _grocery_delivery_template(),
        "restaurant-delivery": _restaurant_delivery_template(),
    }
    try:
        return templates[kind]
    except KeyError as error:
        options = ", ".join(sorted(templates))
        raise ValueError(f"unknown template kind '{kind}', expected one of: {options}") from error


def scenario_label(scenario: Scenario) -> str:
    """Return a compact human-readable label for a scenario."""

    parts = [
        scenario.channel,
        scenario.location_label,
        scenario.account_state,
        scenario.device_profile,
        scenario.fulfillment,
        scenario.membership_state,
    ]
    return " / ".join(part for part in parts if part)


def _parse_subject(raw_subject: object) -> Subject:
    if not isinstance(raw_subject, dict):
        raise ValueError("each subject must be an object")
    raw_subject = cast(dict[str, object], raw_subject)
    metadata = _optional_object(raw_subject, "metadata")
    return Subject(
        key=_required_string(raw_subject, "key"),
        kind=_required_string(raw_subject, "kind"),
        name=_required_string(raw_subject, "name"),
        url=_optional_string(raw_subject, "url"),
        metadata=metadata,
    )


def _parse_scenario(raw_scenario: object) -> Scenario:
    if not isinstance(raw_scenario, dict):
        raise ValueError("each scenario must be an object")
    raw_scenario = cast(dict[str, object], raw_scenario)
    metadata = _optional_object(raw_scenario, "metadata")
    return Scenario(
        key=_required_string(raw_scenario, "key"),
        channel=_required_string(raw_scenario, "channel"),
        location_label=_required_string(raw_scenario, "location_label"),
        account_state=_required_string(raw_scenario, "account_state"),
        device_profile=_required_string(raw_scenario, "device_profile"),
        fulfillment=_required_string(raw_scenario, "fulfillment"),
        membership_state=_required_string(raw_scenario, "membership_state"),
        metadata=metadata,
    )


def _required_list(raw_data: Mapping[str, object], key: str) -> list[object]:
    value = raw_data.get(key)
    if not isinstance(value, list):
        raise ValueError(f"{key} must be a list")
    return cast(list[object], value)


def _required_string(raw_data: Mapping[str, object], key: str) -> str:
    value = raw_data.get(key)
    if not isinstance(value, str) or value == "":
        raise ValueError(f"{key} must be a non-empty string")
    return value


def _optional_string(raw_data: Mapping[str, object], key: str) -> str | None:
    value = raw_data.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{key} must be a string when present")
    return value


def _optional_object(raw_data: Mapping[str, object], key: str) -> JsonObject:
    value = raw_data.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object when present")
    return cast(dict[str, object], value)


def _hotel_template() -> JsonObject:
    return {
        "experiment_key": "hotel_price_watch",
        "subjects": [
            {
                "key": "example_hotel_room",
                "kind": "hotel",
                "name": "Example Hotel Room",
                "url": None,
                "metadata": {
                    "destination": "Chicago, IL",
                    "check_in": "2026-09-15",
                    "check_out": "2026-09-17",
                    "guests": 2,
                    "room_type": "least expensive refundable room",
                },
            },
        ],
        "scenarios": [
            {
                "key": "direct_desktop_logged_out",
                "channel": "direct_web",
                "location_label": "official_location_selector",
                "account_state": "logged_out",
                "device_profile": "desktop",
                "fulfillment": "hotel_stay",
                "membership_state": "none",
                "metadata": {
                    "source_url": "https://example.com/hotel",
                    "notes": "Use public direct booking path.",
                },
            },
            {
                "key": "direct_mobile_loyalty",
                "channel": "direct_web",
                "location_label": "official_location_selector",
                "account_state": "logged_in",
                "device_profile": "mobile_web",
                "fulfillment": "hotel_stay",
                "membership_state": "hotel_loyalty",
                "metadata": {
                    "source_url": "https://example.com/hotel",
                    "notes": "Use a real loyalty account owned by the researcher.",
                },
            },
            {
                "key": "ota_desktop_logged_out",
                "channel": "ota_web",
                "location_label": "official_location_selector",
                "account_state": "logged_out",
                "device_profile": "desktop",
                "fulfillment": "hotel_stay",
                "membership_state": "none",
                "metadata": {
                    "source_url": "https://example.com/ota-listing",
                    "notes": "Record final total with taxes and fees.",
                },
            },
        ],
    }


def _grocery_delivery_template() -> JsonObject:
    return {
        "experiment_key": "grocery_delivery_price_watch",
        "subjects": [
            {
                "key": "instacart_basket_example",
                "kind": "grocery_basket",
                "name": "Example Instacart Basket",
                "url": None,
                "metadata": {
                    "retailer": "Example Grocery",
                    "basket": [
                        {"name": "Milk", "quantity": 1, "unit": "gallon"},
                        {"name": "Eggs", "quantity": 1, "unit": "dozen"},
                        {"name": "Bananas", "quantity": 6, "unit": "each"},
                    ],
                },
            }
        ],
        "scenarios": [
            {
                "key": "delivery_logged_out_zip_a",
                "channel": "marketplace_web",
                "location_label": "zip_60601",
                "account_state": "logged_out",
                "device_profile": "desktop",
                "fulfillment": "delivery",
                "membership_state": "none",
                "metadata": {
                    "source_url": "https://www.instacart.com/",
                    "location_method": "official ZIP/address selector",
                    "collection": "manual or authorized API",
                },
            },
            {
                "key": "pickup_logged_in_membership_zip_a",
                "channel": "marketplace_web",
                "location_label": "zip_60601",
                "account_state": "logged_in",
                "device_profile": "desktop",
                "fulfillment": "pickup",
                "membership_state": "membership",
                "metadata": {
                    "source_url": "https://www.instacart.com/",
                    "location_method": "official ZIP/address selector",
                    "collection": "manual or authorized API",
                },
            },
            {
                "key": "delivery_logged_out_zip_b",
                "channel": "marketplace_web",
                "location_label": "zip_60607",
                "account_state": "logged_out",
                "device_profile": "mobile_web",
                "fulfillment": "delivery",
                "membership_state": "none",
                "metadata": {
                    "source_url": "https://www.instacart.com/",
                    "location_method": "official ZIP/address selector",
                    "collection": "manual or authorized API",
                },
            },
        ],
    }


def _restaurant_delivery_template() -> JsonObject:
    return {
        "experiment_key": "restaurant_delivery_price_watch",
        "subjects": [
            {
                "key": "example_restaurant_basket",
                "kind": "restaurant_basket",
                "name": "Example Restaurant Basket",
                "url": None,
                "metadata": {
                    "restaurant": "Example Restaurant",
                    "basket": [
                        {"name": "Cheeseburger", "quantity": 1},
                        {"name": "Fries", "quantity": 1},
                    ],
                },
            },
        ],
        "scenarios": [
            {
                "key": "aggregator_delivery_logged_out",
                "channel": "aggregator_web",
                "location_label": "official_delivery_address",
                "account_state": "logged_out",
                "device_profile": "desktop",
                "fulfillment": "delivery",
                "membership_state": "none",
                "metadata": {
                    "source_url": "https://www.doordash.com/",
                    "collection": "manual or authorized API",
                },
            },
            {
                "key": "aggregator_delivery_member",
                "channel": "aggregator_web",
                "location_label": "official_delivery_address",
                "account_state": "logged_in",
                "device_profile": "mobile_web",
                "fulfillment": "delivery",
                "membership_state": "delivery_membership",
                "metadata": {
                    "source_url": "https://www.doordash.com/",
                    "collection": "manual or authorized API",
                },
            },
            {
                "key": "restaurant_direct_pickup",
                "channel": "restaurant_direct_web",
                "location_label": "official_store_selector",
                "account_state": "logged_out",
                "device_profile": "desktop",
                "fulfillment": "pickup",
                "membership_state": "none",
                "metadata": {
                    "source_url": "https://example-restaurant.test/order",
                    "collection": "manual",
                },
            },
        ],
    }
