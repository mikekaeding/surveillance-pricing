"""SQLite persistence for the surveillance-pricing research lab."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterable, Mapping
from datetime import datetime
from pathlib import Path
from typing import cast

from surveillance_pricing.models import CollectionRun, Observation, Scenario, Subject
from surveillance_pricing.plans import scenario_label

SCHEMA_VERSION = 1


class PricingRepository:
    """Stores plans, observations, and evidence references in SQLite."""

    def __init__(self, path: Path) -> None:
        """Create a repository object for a SQLite database path."""

        self.path = path

    def initialize(self) -> None:
        """Create or update repository tables and indexes."""

        with self._connect() as connection:
            connection.executescript("""
                PRAGMA foreign_keys = ON;

                CREATE TABLE IF NOT EXISTS schema_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS subjects (
                    key TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    name TEXT NOT NULL,
                    url TEXT,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS scenarios (
                    key TEXT PRIMARY KEY,
                    channel TEXT NOT NULL,
                    location_label TEXT NOT NULL,
                    account_state TEXT NOT NULL,
                    device_profile TEXT NOT NULL,
                    fulfillment TEXT NOT NULL,
                    membership_state TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject_key TEXT NOT NULL REFERENCES subjects(key),
                    scenario_key TEXT NOT NULL REFERENCES scenarios(key),
                    observed_at TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    total_cents INTEGER NOT NULL,
                    subtotal_cents INTEGER,
                    fees_cents INTEGER,
                    taxes_cents INTEGER,
                    discounts_cents INTEGER,
                    available INTEGER NOT NULL,
                    source_url TEXT,
                    evidence_path TEXT,
                    evidence_sha256 TEXT,
                    notes TEXT,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_observations_subject
                    ON observations(subject_key, observed_at);

                CREATE INDEX IF NOT EXISTS idx_observations_scenario
                    ON observations(scenario_key, observed_at);
                """)
            connection.execute(
                """
                INSERT INTO schema_meta (key, value)
                VALUES ('schema_version', ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (str(SCHEMA_VERSION),),
            )

    def upsert_subjects(self, subjects: Iterable[Subject]) -> None:
        """Insert or update subject definitions."""

        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO subjects (key, kind, name, url, metadata_json)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    kind = excluded.kind,
                    name = excluded.name,
                    url = excluded.url,
                    metadata_json = excluded.metadata_json,
                    updated_at = CURRENT_TIMESTAMP
                """,
                [
                    (
                        subject.key,
                        subject.kind,
                        subject.name,
                        subject.url,
                        _json_dumps(subject.metadata),
                    )
                    for subject in subjects
                ],
            )

    def upsert_scenarios(self, scenarios: Iterable[Scenario]) -> None:
        """Insert or update scenario definitions."""

        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO scenarios (
                    key,
                    channel,
                    location_label,
                    account_state,
                    device_profile,
                    fulfillment,
                    membership_state,
                    metadata_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    channel = excluded.channel,
                    location_label = excluded.location_label,
                    account_state = excluded.account_state,
                    device_profile = excluded.device_profile,
                    fulfillment = excluded.fulfillment,
                    membership_state = excluded.membership_state,
                    metadata_json = excluded.metadata_json,
                    updated_at = CURRENT_TIMESTAMP
                """,
                [
                    (
                        scenario.key,
                        scenario.channel,
                        scenario.location_label,
                        scenario.account_state,
                        scenario.device_profile,
                        scenario.fulfillment,
                        scenario.membership_state,
                        _json_dumps(scenario.metadata),
                    )
                    for scenario in scenarios
                ],
            )

    def add_observation(self, observation: Observation) -> int:
        """Insert one observation and return its database id."""

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO observations (
                    subject_key,
                    scenario_key,
                    observed_at,
                    currency,
                    total_cents,
                    subtotal_cents,
                    fees_cents,
                    taxes_cents,
                    discounts_cents,
                    available,
                    source_url,
                    evidence_path,
                    evidence_sha256,
                    notes,
                    metadata_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    observation.subject_key,
                    observation.scenario_key,
                    observation.observed_at.isoformat(),
                    observation.currency,
                    observation.total_cents,
                    observation.subtotal_cents,
                    observation.fees_cents,
                    observation.taxes_cents,
                    observation.discounts_cents,
                    1 if observation.available else 0,
                    observation.source_url,
                    observation.evidence_path,
                    observation.evidence_sha256,
                    observation.notes,
                    _json_dumps(observation.metadata),
                ),
            )
            row_id = cursor.lastrowid
            if row_id is None:
                raise RuntimeError("sqlite did not return an observation id")
            return row_id

    def list_subjects(self) -> list[Subject]:
        """Return all subjects ordered by key."""

        with self._connect() as connection:
            rows = connection.execute("""
                SELECT key, kind, name, url, metadata_json
                FROM subjects
                ORDER BY key
                """).fetchall()
        return [
            Subject(
                key=row["key"],
                kind=row["kind"],
                name=row["name"],
                url=row["url"],
                metadata=_json_loads(row["metadata_json"]),
            )
            for row in rows
        ]

    def list_scenarios(self) -> list[Scenario]:
        """Return all scenarios ordered by key."""

        with self._connect() as connection:
            rows = connection.execute("""
                SELECT
                    key,
                    channel,
                    location_label,
                    account_state,
                    device_profile,
                    fulfillment,
                    membership_state,
                    metadata_json
                FROM scenarios
                ORDER BY key
                """).fetchall()
        return [_scenario_from_row(row) for row in rows]

    def list_collection_runs(self) -> list[CollectionRun]:
        """Return the full subject/scenario collection matrix."""

        with self._connect() as connection:
            rows = connection.execute("""
                SELECT
                    subjects.key AS subject_key,
                    subjects.name AS subject_name,
                    subjects.url AS subject_source_url,
                    scenarios.key AS scenario_key,
                    scenarios.channel AS channel,
                    scenarios.location_label AS location_label,
                    scenarios.account_state AS account_state,
                    scenarios.device_profile AS device_profile,
                    scenarios.fulfillment AS fulfillment,
                    scenarios.membership_state AS membership_state,
                    scenarios.metadata_json AS scenario_metadata_json
                FROM subjects
                CROSS JOIN scenarios
                ORDER BY subjects.key, scenarios.key
                """).fetchall()
        runs: list[CollectionRun] = []
        for row in rows:
            scenario = Scenario(
                key=row["scenario_key"],
                channel=row["channel"],
                location_label=row["location_label"],
                account_state=row["account_state"],
                device_profile=row["device_profile"],
                fulfillment=row["fulfillment"],
                membership_state=row["membership_state"],
                metadata=_json_loads(row["scenario_metadata_json"]),
            )
            source_url = (
                _metadata_string(scenario.metadata, "source_url") or row["subject_source_url"]
            )
            runs.append(
                CollectionRun(
                    subject_key=row["subject_key"],
                    scenario_key=row["scenario_key"],
                    subject_name=row["subject_name"],
                    scenario_label=scenario_label(scenario),
                    source_url=source_url,
                )
            )
        return runs

    def list_observations(self) -> list[Observation]:
        """Return all observations ordered by observation time and id."""

        with self._connect() as connection:
            rows = connection.execute("""
                SELECT
                    subject_key,
                    scenario_key,
                    observed_at,
                    currency,
                    total_cents,
                    subtotal_cents,
                    fees_cents,
                    taxes_cents,
                    discounts_cents,
                    available,
                    source_url,
                    evidence_path,
                    evidence_sha256,
                    notes,
                    metadata_json
                FROM observations
                ORDER BY observed_at, id
                """).fetchall()
        return [_observation_from_row(row) for row in rows]

    def export_observation_rows(self) -> list[dict[str, str]]:
        """Return observations as string rows suitable for CSV export."""

        observations = self.list_observations()
        return [
            {
                "subject_key": observation.subject_key,
                "scenario_key": observation.scenario_key,
                "observed_at": observation.observed_at.isoformat(),
                "currency": observation.currency,
                "total_cents": str(observation.total_cents),
                "subtotal_cents": _optional_int_to_string(observation.subtotal_cents),
                "fees_cents": _optional_int_to_string(observation.fees_cents),
                "taxes_cents": _optional_int_to_string(observation.taxes_cents),
                "discounts_cents": _optional_int_to_string(observation.discounts_cents),
                "available": "true" if observation.available else "false",
                "source_url": observation.source_url or "",
                "evidence_path": observation.evidence_path or "",
                "evidence_sha256": observation.evidence_sha256 or "",
                "notes": observation.notes or "",
                "metadata_json": _json_dumps(observation.metadata),
            }
            for observation in observations
        ]

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(str(self.path))
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection


def _scenario_from_row(row: sqlite3.Row) -> Scenario:
    return Scenario(
        key=row["key"],
        channel=row["channel"],
        location_label=row["location_label"],
        account_state=row["account_state"],
        device_profile=row["device_profile"],
        fulfillment=row["fulfillment"],
        membership_state=row["membership_state"],
        metadata=_json_loads(row["metadata_json"]),
    )


def _observation_from_row(row: sqlite3.Row) -> Observation:
    observed_at = datetime.fromisoformat(row["observed_at"])
    return Observation(
        subject_key=row["subject_key"],
        scenario_key=row["scenario_key"],
        observed_at=observed_at,
        currency=row["currency"],
        total_cents=row["total_cents"],
        subtotal_cents=row["subtotal_cents"],
        fees_cents=row["fees_cents"],
        taxes_cents=row["taxes_cents"],
        discounts_cents=row["discounts_cents"],
        available=bool(row["available"]),
        source_url=row["source_url"],
        evidence_path=row["evidence_path"],
        evidence_sha256=row["evidence_sha256"],
        notes=row["notes"],
        metadata=_json_loads(row["metadata_json"]),
    )


def _json_dumps(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _json_loads(value: str) -> dict[str, object]:
    raw_value = cast(object, json.loads(value))
    if not isinstance(raw_value, dict):
        raise ValueError("stored metadata must be a JSON object")
    return cast(dict[str, object], raw_value)


def _optional_int_to_string(value: int | None) -> str:
    if value is None:
        return ""
    return str(value)


def _metadata_string(metadata: object, key: str) -> str | None:
    if not isinstance(metadata, dict):
        return None
    metadata = cast(Mapping[str, object], metadata)
    value = metadata.get(key)
    if not isinstance(value, str) or value == "":
        return None
    return value
