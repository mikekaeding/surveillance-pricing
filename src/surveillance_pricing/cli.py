"""Command-line interface for the surveillance-pricing research lab."""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import cast

from surveillance_pricing.analysis import render_markdown_report
from surveillance_pricing.database import PricingRepository
from surveillance_pricing.demo import demo_observations, demo_scenarios, demo_subjects
from surveillance_pricing.evidence import hash_optional_file
from surveillance_pricing.models import Observation
from surveillance_pricing.money import parse_cents, parse_optional_cents
from surveillance_pricing.plans import load_plan, write_template
from surveillance_pricing.sweeps import render_sweep_report, run_sweeps


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""

    parser = _build_parser()
    args = parser.parse_args(argv)
    command = args.command
    if command is None:
        parser.print_help(sys.stderr)
        return 2
    return command(args)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="price-lab",
        description="Research consumer-facing price variation with auditable observations.",
    )
    subparsers = parser.add_subparsers(dest="command")

    init_parser = subparsers.add_parser("init", help="create or migrate a SQLite database")
    _add_database_argument(init_parser)
    init_parser.set_defaults(command=_command_init)

    template_parser = subparsers.add_parser("template", help="write an experiment plan template")
    template_parser.add_argument(
        "--kind",
        required=True,
        choices=["hotel", "grocery-delivery", "restaurant-delivery"],
    )
    template_parser.add_argument("--output", required=True, type=Path)
    template_parser.set_defaults(command=_command_template)

    load_parser = subparsers.add_parser("load-plan", help="load subjects and scenarios from JSON")
    _add_database_argument(load_parser)
    load_parser.add_argument("--plan", required=True, type=Path)
    load_parser.set_defaults(command=_command_load_plan)

    demo_parser = subparsers.add_parser(
        "seed-demo",
        help="load deterministic demo observations for analyzer testing",
    )
    _add_database_argument(demo_parser)
    demo_parser.add_argument("--days", type=int, default=7)
    demo_parser.add_argument("--seed", type=int, default=20260720)
    demo_parser.set_defaults(command=_command_seed_demo)

    runs_parser = subparsers.add_parser("next-runs", help="print randomized collection tasks")
    _add_database_argument(runs_parser)
    runs_parser.add_argument("--limit", type=int, default=20)
    runs_parser.add_argument("--seed", type=int)
    runs_parser.set_defaults(command=_command_next_runs)

    observation_parser = subparsers.add_parser("add-observation", help="store one observation")
    _add_observation_arguments(observation_parser)
    observation_parser.set_defaults(command=_command_add_observation)

    import_parser = subparsers.add_parser(
        "import-observations", help="import observations from CSV"
    )
    _add_database_argument(import_parser)
    import_parser.add_argument("--input", required=True, type=Path)
    import_parser.set_defaults(command=_command_import_observations)

    export_parser = subparsers.add_parser("export-observations", help="export observations as CSV")
    _add_database_argument(export_parser)
    export_parser.add_argument("--output", required=True, type=Path)
    export_parser.set_defaults(command=_command_export_observations)

    analyze_parser = subparsers.add_parser("analyze", help="write a Markdown analysis report")
    _add_database_argument(analyze_parser)
    analyze_parser.add_argument("--output", type=Path)
    analyze_parser.set_defaults(command=_command_analyze)

    sweeps_parser = subparsers.add_parser(
        "run-sweeps",
        help="run Monte Carlo lever sweeps and write a Markdown report",
    )
    sweeps_parser.add_argument("--iterations", type=int, default=20000)
    sweeps_parser.add_argument("--seed", type=int, default=20260720)
    sweeps_parser.add_argument("--output", required=True, type=Path)
    sweeps_parser.set_defaults(command=_command_run_sweeps)

    return parser


def _add_database_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--db", required=True, type=Path, help="SQLite database path")


def _add_observation_arguments(parser: argparse.ArgumentParser) -> None:
    _add_database_argument(parser)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--total", required=True)
    parser.add_argument("--subtotal")
    parser.add_argument("--fees")
    parser.add_argument("--taxes")
    parser.add_argument("--discounts")
    parser.add_argument("--currency", default="USD")
    parser.add_argument("--observed-at")
    parser.add_argument("--available", default="true", choices=["true", "false"])
    parser.add_argument("--source-url")
    parser.add_argument("--evidence-path")
    parser.add_argument("--notes")
    parser.add_argument("--metadata-json", default="{}")


def _command_init(args: argparse.Namespace) -> int:
    repository = PricingRepository(args.db)
    repository.initialize()
    print(f"initialized {args.db}")
    return 0


def _command_template(args: argparse.Namespace) -> int:
    write_template(args.kind, args.output)
    print(f"wrote {args.kind} template to {args.output}")
    return 0


def _command_load_plan(args: argparse.Namespace) -> int:
    plan = load_plan(args.plan)
    repository = PricingRepository(args.db)
    repository.initialize()
    repository.upsert_subjects(plan.subjects)
    repository.upsert_scenarios(plan.scenarios)
    print(
        "loaded "
        f"{len(plan.subjects)} subjects and {len(plan.scenarios)} scenarios "
        f"for {plan.experiment_key}"
    )
    return 0


def _command_seed_demo(args: argparse.Namespace) -> int:
    repository = PricingRepository(args.db)
    repository.initialize()
    subjects = demo_subjects()
    scenarios = demo_scenarios()
    observations = demo_observations(days=max(args.days, 0), seed=args.seed)
    repository.upsert_subjects(subjects)
    repository.upsert_scenarios(scenarios)
    for observation in observations:
        repository.add_observation(observation)
    print(
        f"seeded {len(subjects)} subjects, {len(scenarios)} scenarios, "
        f"and {len(observations)} demo observations"
    )
    return 0


def _command_next_runs(args: argparse.Namespace) -> int:
    repository = PricingRepository(args.db)
    runs = repository.list_collection_runs()
    generator = random.Random(args.seed)
    generator.shuffle(runs)
    selected_runs = runs[: max(args.limit, 0)]
    for index, run in enumerate(selected_runs, start=1):
        print(
            f"{index}. subject={run.subject_key} scenario={run.scenario_key} "
            f"name={run.subject_name!r} path={run.scenario_label!r} url={run.source_url or ''}"
        )
    return 0


def _command_add_observation(args: argparse.Namespace) -> int:
    repository = PricingRepository(args.db)
    observation = _observation_from_args(args)
    observation_id = repository.add_observation(observation)
    print(f"stored observation {observation_id}")
    return 0


def _command_import_observations(args: argparse.Namespace) -> int:
    repository = PricingRepository(args.db)
    imported_count = 0
    with args.input.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            repository.add_observation(_observation_from_row(row))
            imported_count += 1
    print(f"imported {imported_count} observations")
    return 0


def _command_export_observations(args: argparse.Namespace) -> int:
    repository = PricingRepository(args.db)
    rows = repository.export_observation_rows()
    fieldnames = [
        "subject_key",
        "scenario_key",
        "observed_at",
        "currency",
        "total_cents",
        "subtotal_cents",
        "fees_cents",
        "taxes_cents",
        "discounts_cents",
        "available",
        "source_url",
        "evidence_path",
        "evidence_sha256",
        "notes",
        "metadata_json",
    ]
    with args.output.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"exported {len(rows)} observations to {args.output}")
    return 0


def _command_analyze(args: argparse.Namespace) -> int:
    repository = PricingRepository(args.db)
    report = render_markdown_report(
        repository.list_subjects(),
        repository.list_scenarios(),
        repository.list_observations(),
    )
    if args.output is None:
        print(report)
    else:
        args.output.write_text(report, encoding="utf-8")
        print(f"wrote report to {args.output}")
    return 0


def _command_run_sweeps(args: argparse.Namespace) -> int:
    summaries = run_sweeps(iterations=max(args.iterations, 1), seed=args.seed)
    report = render_sweep_report(summaries)
    args.output.write_text(report, encoding="utf-8")
    print(f"wrote sweep report to {args.output}")
    return 0


def _observation_from_args(args: argparse.Namespace) -> Observation:
    metadata = _parse_metadata(args.metadata_json)
    evidence_sha256 = hash_optional_file(args.evidence_path)
    return Observation(
        subject_key=args.subject,
        scenario_key=args.scenario,
        observed_at=_parse_datetime(args.observed_at),
        currency=args.currency,
        total_cents=parse_cents(args.total),
        subtotal_cents=parse_optional_cents(args.subtotal),
        fees_cents=parse_optional_cents(args.fees),
        taxes_cents=parse_optional_cents(args.taxes),
        discounts_cents=parse_optional_cents(args.discounts),
        available=args.available == "true",
        source_url=args.source_url,
        evidence_path=args.evidence_path,
        evidence_sha256=evidence_sha256,
        notes=args.notes,
        metadata=metadata,
    )


def _observation_from_row(row: dict[str, str]) -> Observation:
    evidence_path = _optional_row_value(row, "evidence_path")
    evidence_sha256 = _optional_row_value(row, "evidence_sha256") or hash_optional_file(
        evidence_path
    )
    return Observation(
        subject_key=_required_row_value(row, "subject_key"),
        scenario_key=_required_row_value(row, "scenario_key"),
        observed_at=_parse_datetime(_optional_row_value(row, "observed_at")),
        currency=row.get("currency") or "USD",
        total_cents=_parse_row_cents(row, "total_cents", "total"),
        subtotal_cents=_parse_optional_row_cents(row, "subtotal_cents", "subtotal"),
        fees_cents=_parse_optional_row_cents(row, "fees_cents", "fees"),
        taxes_cents=_parse_optional_row_cents(row, "taxes_cents", "taxes"),
        discounts_cents=_parse_optional_row_cents(row, "discounts_cents", "discounts"),
        available=(row.get("available") or "true").lower() == "true",
        source_url=_optional_row_value(row, "source_url"),
        evidence_path=evidence_path,
        evidence_sha256=evidence_sha256,
        notes=_optional_row_value(row, "notes"),
        metadata=_parse_metadata(row.get("metadata_json") or "{}"),
    )


def _parse_datetime(value: str | None) -> datetime:
    if not value:
        return datetime.now().astimezone()
    return datetime.fromisoformat(value)


def _parse_metadata(value: str) -> dict[str, object]:
    raw_metadata = cast(object, json.loads(value))
    if not isinstance(raw_metadata, dict):
        raise ValueError("metadata-json must be a JSON object")
    return cast(dict[str, object], raw_metadata)


def _parse_row_cents(row: dict[str, str], cents_key: str, decimal_key: str) -> int:
    cents_value = row.get(cents_key)
    if cents_value:
        return int(cents_value)
    decimal_value = row.get(decimal_key)
    if decimal_value:
        return parse_cents(decimal_value)
    raise ValueError(f"CSV row must include {cents_key} or {decimal_key}")


def _parse_optional_row_cents(
    row: dict[str, str],
    cents_key: str,
    decimal_key: str,
) -> int | None:
    cents_value = row.get(cents_key)
    if cents_value:
        return int(cents_value)
    decimal_value = row.get(decimal_key)
    if decimal_value:
        return parse_cents(decimal_value)
    return None


def _required_row_value(row: dict[str, str], key: str) -> str:
    value = row.get(key)
    if not value:
        raise ValueError(f"CSV row missing required value: {key}")
    return value


def _optional_row_value(row: dict[str, str], key: str) -> str | None:
    value = row.get(key)
    if value == "":
        return None
    return value


if __name__ == "__main__":
    raise SystemExit(main())
