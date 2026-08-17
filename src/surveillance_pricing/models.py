"""Typed data structures shared by storage, planning, and analysis."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

JsonObject = Mapping[str, object]


@dataclass(frozen=True)
class Subject:
    """Represents one priced target with stable identity and optional metadata."""

    key: str
    kind: str
    name: str
    url: str | None
    metadata: JsonObject


@dataclass(frozen=True)
class Scenario:
    """Represents one legitimate price-request path and its comparison axes."""

    key: str
    channel: str
    location_label: str
    account_state: str
    device_profile: str
    fulfillment: str
    membership_state: str
    metadata: JsonObject


@dataclass(frozen=True)
class Observation:
    """Represents one measured price and the evidence needed to audit it."""

    subject_key: str
    scenario_key: str
    observed_at: datetime
    currency: str
    total_cents: int
    subtotal_cents: int | None
    fees_cents: int | None
    taxes_cents: int | None
    discounts_cents: int | None
    available: bool
    source_url: str | None
    evidence_path: str | None
    evidence_sha256: str | None
    notes: str | None
    metadata: JsonObject


@dataclass(frozen=True)
class CollectionRun:
    """Represents one subject/scenario pair that should be collected."""

    subject_key: str
    scenario_key: str
    subject_name: str
    scenario_label: str
    source_url: str | None


@dataclass(frozen=True)
class SubjectSummary:
    """Represents aggregate price statistics for one subject."""

    subject_key: str
    subject_name: str
    currency: str
    observation_count: int
    min_total_cents: int
    max_total_cents: int
    mean_total_cents: int
    best_scenario_key: str
    best_scenario_label: str


@dataclass(frozen=True)
class ScenarioEffect:
    """Represents average observed price by one scenario axis value."""

    axis: str
    value: str
    currency: str
    observation_count: int
    mean_total_cents: int
    min_total_cents: int
    max_total_cents: int


@dataclass(frozen=True)
class PrincipleFinding:
    """Represents a repeated within-subject price advantage for one scenario axis."""

    segment: str
    axis: str
    lower_value: str
    higher_value: str
    currency: str
    compared_subjects: int
    observation_count: int
    agreement_rate: float
    mean_delta_cents: int
    min_delta_cents: int
    max_delta_cents: int
    confidence: str
    co_varied_axes: tuple[str, ...]


@dataclass(frozen=True)
class FeeInversion:
    """Represents a case where the lowest subtotal is not the lowest final total."""

    subject_key: str
    subject_name: str
    currency: str
    subtotal_scenario_key: str
    total_scenario_key: str
    subtotal_scenario_label: str
    total_scenario_label: str
    subtotal_advantage_cents: int
    total_penalty_cents: int
