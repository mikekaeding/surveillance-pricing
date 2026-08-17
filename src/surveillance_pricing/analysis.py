"""Analysis routines for surveillance-pricing observations."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from itertools import combinations
from statistics import mean

from surveillance_pricing.models import (
    FeeInversion,
    Observation,
    PrincipleFinding,
    Scenario,
    ScenarioEffect,
    Subject,
    SubjectSummary,
)
from surveillance_pricing.money import format_cents
from surveillance_pricing.plans import scenario_label


def summarize_subjects(
    subjects: Sequence[Subject],
    scenarios: Sequence[Scenario],
    observations: Sequence[Observation],
) -> list[SubjectSummary]:
    """Return price spread summaries grouped by subject."""

    subject_names = {subject.key: subject.name for subject in subjects}
    scenario_labels = {scenario.key: scenario_label(scenario) for scenario in scenarios}
    by_subject: dict[str, list[Observation]] = defaultdict(list)
    for observation in observations:
        if observation.available:
            by_subject[observation.subject_key].append(observation)

    summaries: list[SubjectSummary] = []
    for subject_key, subject_observations in sorted(by_subject.items()):
        totals = [observation.total_cents for observation in subject_observations]
        best_observation = min(subject_observations, key=lambda item: item.total_cents)
        summaries.append(
            SubjectSummary(
                subject_key=subject_key,
                subject_name=subject_names.get(subject_key, subject_key),
                currency=best_observation.currency,
                observation_count=len(subject_observations),
                min_total_cents=min(totals),
                max_total_cents=max(totals),
                mean_total_cents=round(mean(totals)),
                best_scenario_key=best_observation.scenario_key,
                best_scenario_label=scenario_labels.get(
                    best_observation.scenario_key,
                    best_observation.scenario_key,
                ),
            )
        )
    return summaries


def summarize_scenario_effects(
    scenarios: Sequence[Scenario],
    observations: Sequence[Observation],
) -> list[ScenarioEffect]:
    """Return average observed prices grouped by scenario axis values."""

    scenario_by_key = {scenario.key: scenario for scenario in scenarios}
    grouped: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for observation in observations:
        if not observation.available:
            continue
        scenario = scenario_by_key.get(observation.scenario_key)
        if scenario is None:
            continue
        for axis, value in _scenario_axes(scenario).items():
            grouped[(axis, value, observation.currency)].append(observation.total_cents)

    effects: list[ScenarioEffect] = []
    for (axis, value, currency), totals in sorted(grouped.items()):
        effects.append(
            ScenarioEffect(
                axis=axis,
                value=value,
                currency=currency,
                observation_count=len(totals),
                mean_total_cents=round(mean(totals)),
                min_total_cents=min(totals),
                max_total_cents=max(totals),
            )
        )
    return effects


def find_principles(
    subjects: Sequence[Subject],
    scenarios: Sequence[Scenario],
    observations: Sequence[Observation],
    min_delta_cents: int = 100,
) -> list[PrincipleFinding]:
    """Return repeated within-subject scenario advantages worth investigating."""

    scenario_by_key = {scenario.key: scenario for scenario in scenarios}
    subject_segments = {subject.key: _subject_segment(subject) for subject in subjects}
    grouped: dict[tuple[str, str, str, str, str], list[int]] = defaultdict(list)
    scenario_keys_by_group: dict[tuple[str, str, str, str, str], set[str]] = defaultdict(set)
    for observation in observations:
        if not observation.available or observation.subject_key not in subject_segments:
            continue
        scenario = scenario_by_key.get(observation.scenario_key)
        if scenario is None:
            continue
        for axis, value in _scenario_axes(scenario).items():
            key = (
                subject_segments[observation.subject_key],
                observation.subject_key,
                observation.currency,
                axis,
                value,
            )
            grouped[key].append(observation.total_cents)
            scenario_keys_by_group[key].add(observation.scenario_key)

    values_by_subject_axis: dict[tuple[str, str, str, str], dict[str, int]] = defaultdict(dict)
    counts_by_subject_axis: dict[tuple[str, str, str, str], dict[str, int]] = defaultdict(dict)
    for (segment, subject_key, currency, axis, value), totals in grouped.items():
        key = (segment, subject_key, currency, axis)
        values_by_subject_axis[key][value] = round(mean(totals))
        counts_by_subject_axis[key][value] = len(totals)

    pair_deltas: dict[tuple[str, str, str, str, str], list[int]] = defaultdict(list)
    pair_counts: dict[tuple[str, str, str, str, str], int] = defaultdict(int)
    pair_co_varied_axes: dict[tuple[str, str, str, str, str], set[str]] = defaultdict(set)
    for (segment, subject_key, currency, axis), value_means in values_by_subject_axis.items():
        for left_value, right_value in combinations(sorted(value_means), 2):
            left_mean = value_means[left_value]
            right_mean = value_means[right_value]
            if left_mean == right_mean:
                continue
            if left_mean < right_mean:
                lower_value = left_value
                higher_value = right_value
                delta = right_mean - left_mean
            else:
                lower_value = right_value
                higher_value = left_value
                delta = left_mean - right_mean
            key = (segment, currency, axis, lower_value, higher_value)
            pair_deltas[key].append(delta)
            pair_counts[key] += (
                counts_by_subject_axis[(segment, subject_key, currency, axis)][lower_value]
                + counts_by_subject_axis[(segment, subject_key, currency, axis)][higher_value]
            )
            lower_group = (segment, subject_key, currency, axis, lower_value)
            higher_group = (segment, subject_key, currency, axis, higher_value)
            pair_co_varied_axes[key].update(
                _co_varied_axes(
                    compared_axis=axis,
                    lower_scenario_keys=scenario_keys_by_group[lower_group],
                    higher_scenario_keys=scenario_keys_by_group[higher_group],
                    scenario_by_key=scenario_by_key,
                )
            )

    findings: list[PrincipleFinding] = []
    for (segment, currency, axis, lower_value, higher_value), deltas in sorted(pair_deltas.items()):
        mean_delta = round(mean(deltas))
        if mean_delta < min_delta_cents:
            continue
        agreement_rate = sum(1 for delta in deltas if delta > 0) / len(deltas)
        observation_count = pair_counts[(segment, currency, axis, lower_value, higher_value)]
        findings.append(
            PrincipleFinding(
                segment=segment,
                axis=axis,
                lower_value=lower_value,
                higher_value=higher_value,
                currency=currency,
                compared_subjects=len(deltas),
                observation_count=observation_count,
                agreement_rate=agreement_rate,
                mean_delta_cents=mean_delta,
                min_delta_cents=min(deltas),
                max_delta_cents=max(deltas),
                confidence=_confidence(len(deltas), observation_count),
                co_varied_axes=tuple(
                    sorted(
                        pair_co_varied_axes[(segment, currency, axis, lower_value, higher_value)]
                    )
                ),
            )
        )
    findings.sort(
        key=lambda finding: (-_confidence_rank(finding.confidence), -finding.mean_delta_cents)
    )
    return findings


def find_controlled_principles(
    subjects: Sequence[Subject],
    scenarios: Sequence[Scenario],
    observations: Sequence[Observation],
    min_delta_cents: int = 100,
) -> list[PrincipleFinding]:
    """Return scenario-axis advantages from matched pairs with other axes held constant."""

    subject_segments = {subject.key: _subject_segment(subject) for subject in subjects}
    scenarios_by_segment = _scenarios_by_segment(scenarios)
    totals_by_subject_scenario: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for observation in observations:
        if observation.available and observation.subject_key in subject_segments:
            key = (observation.subject_key, observation.currency, observation.scenario_key)
            totals_by_subject_scenario[key].append(observation.total_cents)

    pair_deltas: dict[tuple[str, str, str, str, str], list[int]] = defaultdict(list)
    pair_counts: dict[tuple[str, str, str, str, str], int] = defaultdict(int)
    pair_subjects: dict[tuple[str, str, str, str, str], set[str]] = defaultdict(set)
    for segment, segment_scenarios in scenarios_by_segment.items():
        for axis in _scenario_axis_names():
            for left_scenario, right_scenario in combinations(segment_scenarios, 2):
                if not _is_matched_pair(axis, left_scenario, right_scenario):
                    continue
                left_value = _scenario_axes(left_scenario)[axis]
                right_value = _scenario_axes(right_scenario)[axis]
                for subject in subjects:
                    if subject_segments[subject.key] != segment:
                        continue
                    _add_controlled_pair(
                        axis=axis,
                        left_value=left_value,
                        right_value=right_value,
                        left_scenario=left_scenario,
                        right_scenario=right_scenario,
                        segment=segment,
                        subject_key=subject.key,
                        totals_by_subject_scenario=totals_by_subject_scenario,
                        pair_deltas=pair_deltas,
                        pair_counts=pair_counts,
                        pair_subjects=pair_subjects,
                    )

    findings: list[PrincipleFinding] = []
    for (segment, currency, axis, lower_value, higher_value), deltas in sorted(pair_deltas.items()):
        mean_delta = round(mean(deltas))
        if mean_delta < min_delta_cents:
            continue
        observation_count = pair_counts[(segment, currency, axis, lower_value, higher_value)]
        compared_subjects = len(pair_subjects[(segment, currency, axis, lower_value, higher_value)])
        findings.append(
            PrincipleFinding(
                segment=segment,
                axis=axis,
                lower_value=lower_value,
                higher_value=higher_value,
                currency=currency,
                compared_subjects=compared_subjects,
                observation_count=observation_count,
                agreement_rate=sum(1 for delta in deltas if delta > 0) / len(deltas),
                mean_delta_cents=mean_delta,
                min_delta_cents=min(deltas),
                max_delta_cents=max(deltas),
                confidence=_confidence(compared_subjects, observation_count),
                co_varied_axes=(),
            )
        )
    findings.sort(
        key=lambda finding: (-_confidence_rank(finding.confidence), -finding.mean_delta_cents)
    )
    return findings


def find_fee_inversions(
    subjects: Sequence[Subject],
    scenarios: Sequence[Scenario],
    observations: Sequence[Observation],
) -> list[FeeInversion]:
    """Return cases where fees make the lowest subtotal lose on final total."""

    subject_names = {subject.key: subject.name for subject in subjects}
    scenario_labels = {scenario.key: scenario_label(scenario) for scenario in scenarios}
    by_subject: dict[str, list[Observation]] = defaultdict(list)
    for observation in observations:
        if observation.available and observation.subtotal_cents is not None:
            by_subject[observation.subject_key].append(observation)

    inversions: list[FeeInversion] = []
    for subject_key, subject_observations in sorted(by_subject.items()):
        lowest_subtotal = min(subject_observations, key=lambda item: item.subtotal_cents or 0)
        lowest_total = min(subject_observations, key=lambda item: item.total_cents)
        if lowest_subtotal.scenario_key == lowest_total.scenario_key:
            continue
        subtotal_advantage = (lowest_total.subtotal_cents or lowest_total.total_cents) - (
            lowest_subtotal.subtotal_cents or lowest_subtotal.total_cents
        )
        total_penalty = lowest_subtotal.total_cents - lowest_total.total_cents
        if subtotal_advantage <= 0 or total_penalty <= 0:
            continue
        inversions.append(
            FeeInversion(
                subject_key=subject_key,
                subject_name=subject_names.get(subject_key, subject_key),
                currency=lowest_total.currency,
                subtotal_scenario_key=lowest_subtotal.scenario_key,
                total_scenario_key=lowest_total.scenario_key,
                subtotal_scenario_label=scenario_labels.get(
                    lowest_subtotal.scenario_key,
                    lowest_subtotal.scenario_key,
                ),
                total_scenario_label=scenario_labels.get(
                    lowest_total.scenario_key,
                    lowest_total.scenario_key,
                ),
                subtotal_advantage_cents=subtotal_advantage,
                total_penalty_cents=total_penalty,
            )
        )
    return inversions


def render_markdown_report(
    subjects: Sequence[Subject],
    scenarios: Sequence[Scenario],
    observations: Sequence[Observation],
) -> str:
    """Render a Markdown report from subjects, scenarios, and observations."""

    subject_summaries = summarize_subjects(subjects, scenarios, observations)
    scenario_effects = summarize_scenario_effects(scenarios, observations)
    controlled_findings = find_controlled_principles(subjects, scenarios, observations)
    principle_findings = find_principles(subjects, scenarios, observations)
    fee_inversions = find_fee_inversions(subjects, scenarios, observations)

    lines = [
        "# Surveillance Pricing Report",
        "",
        f"Observations analyzed: {len(observations)}",
        "",
        "## Best Observed Prices",
        "",
    ]
    if subject_summaries:
        lines.extend(
            [
                "| Subject | Count | Best | Worst | Spread | Average | Best Scenario |",
                "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
            ]
        )
        for summary in subject_summaries:
            spread = summary.max_total_cents - summary.min_total_cents
            lines.append(
                "| "
                + " | ".join(
                    [
                        _escape_table(summary.subject_name),
                        str(summary.observation_count),
                        format_cents(summary.min_total_cents, summary.currency),
                        format_cents(summary.max_total_cents, summary.currency),
                        format_cents(spread, summary.currency),
                        format_cents(summary.mean_total_cents, summary.currency),
                        _escape_table(summary.best_scenario_label),
                    ]
                )
                + " |"
            )
    else:
        lines.append("No available observations were found.")

    lines.extend(["", "## Scenario Effects", ""])
    if scenario_effects:
        lines.extend(
            [
                "| Axis | Value | Count | Average | Low | High |",
                "| --- | --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for effect in scenario_effects:
            lines.append(
                "| "
                + " | ".join(
                    [
                        _escape_table(effect.axis),
                        _escape_table(effect.value),
                        str(effect.observation_count),
                        format_cents(effect.mean_total_cents, effect.currency),
                        format_cents(effect.min_total_cents, effect.currency),
                        format_cents(effect.max_total_cents, effect.currency),
                    ]
                )
                + " |"
            )
    else:
        lines.append("No scenario effects were available.")

    lines.extend(["", "## Controlled Principles", ""])
    if controlled_findings:
        lines.extend(_principle_table_lines(controlled_findings, include_co_varied_axes=False))
    else:
        lines.append("No matched scenario-pair advantages crossed the reporting threshold.")

    lines.extend(["", "## Observational Principles", ""])
    if principle_findings:
        lines.extend(_principle_table_lines(principle_findings, include_co_varied_axes=True))
    else:
        lines.append("No repeated scenario advantages crossed the reporting threshold.")

    lines.extend(["", "## Fee Inversions", ""])
    if fee_inversions:
        lines.extend(
            [
                "| Subject | Lowest Subtotal Path | Lowest Total Path | "
                "Subtotal Advantage | Final-Total Penalty |",
                "| --- | --- | --- | ---: | ---: |",
            ]
        )
        for inversion in fee_inversions:
            lines.append(
                "| "
                + " | ".join(
                    [
                        _escape_table(inversion.subject_name),
                        _escape_table(inversion.subtotal_scenario_label),
                        _escape_table(inversion.total_scenario_label),
                        format_cents(inversion.subtotal_advantage_cents, inversion.currency),
                        format_cents(inversion.total_penalty_cents, inversion.currency),
                    ]
                )
                + " |"
            )
    else:
        lines.append("No cases found where the lowest subtotal lost after fees.")

    lines.extend(
        [
            "",
            "## Interpretation Notes",
            "",
            "- Treat one-off differences as leads, not proof.",
            "- Re-run promising scenarios across multiple days before drawing conclusions.",
            "- Compare final totals, because fees and taxes can reverse a cheaper listing price.",
            "- Treat axis advantages as observational unless other scenario axes were "
            "held constant.",
            "- Keep screenshots or HTML snapshots for every claim you expect to rely on later.",
            "",
        ]
    )
    return "\n".join(lines)


def _scenario_axes(scenario: Scenario) -> Mapping[str, str]:
    return {
        "channel": scenario.channel,
        "location_label": scenario.location_label,
        "account_state": scenario.account_state,
        "device_profile": scenario.device_profile,
        "fulfillment": scenario.fulfillment,
        "membership_state": scenario.membership_state,
    }


def _co_varied_axes(
    compared_axis: str,
    lower_scenario_keys: set[str],
    higher_scenario_keys: set[str],
    scenario_by_key: Mapping[str, Scenario],
) -> set[str]:
    changed_axes: set[str] = set()
    other_axes = [axis for axis in _scenario_axis_names() if axis != compared_axis]
    lower_axis_values: dict[str, set[str]] = defaultdict(set)
    higher_axis_values: dict[str, set[str]] = defaultdict(set)
    for lower_key in lower_scenario_keys:
        lower_scenario = scenario_by_key.get(lower_key)
        if lower_scenario is None:
            continue
        lower_axes = _scenario_axes(lower_scenario)
        for axis in other_axes:
            lower_axis_values[axis].add(lower_axes[axis])
    for higher_key in higher_scenario_keys:
        higher_scenario = scenario_by_key.get(higher_key)
        if higher_scenario is None:
            continue
        higher_axes = _scenario_axes(higher_scenario)
        for axis in other_axes:
            higher_axis_values[axis].add(higher_axes[axis])
    for axis in other_axes:
        if lower_axis_values[axis] != higher_axis_values[axis]:
            changed_axes.add(axis)
    return changed_axes


def _is_matched_pair(axis: str, left_scenario: Scenario, right_scenario: Scenario) -> bool:
    left_axes = _scenario_axes(left_scenario)
    right_axes = _scenario_axes(right_scenario)
    if left_axes[axis] == right_axes[axis]:
        return False
    for other_axis in _scenario_axis_names():
        if other_axis != axis and left_axes[other_axis] != right_axes[other_axis]:
            return False
    return True


def _add_controlled_pair(
    axis: str,
    left_value: str,
    right_value: str,
    left_scenario: Scenario,
    right_scenario: Scenario,
    segment: str,
    subject_key: str,
    totals_by_subject_scenario: Mapping[tuple[str, str, str], list[int]],
    pair_deltas: dict[tuple[str, str, str, str, str], list[int]],
    pair_counts: dict[tuple[str, str, str, str, str], int],
    pair_subjects: dict[tuple[str, str, str, str, str], set[str]],
) -> None:
    currencies = {
        key[1]
        for key in totals_by_subject_scenario
        if key[0] == subject_key and key[2] in {left_scenario.key, right_scenario.key}
    }
    for currency in currencies:
        left_totals = totals_by_subject_scenario.get((subject_key, currency, left_scenario.key), [])
        right_totals = totals_by_subject_scenario.get(
            (subject_key, currency, right_scenario.key), []
        )
        if not left_totals or not right_totals:
            continue
        left_mean = round(mean(left_totals))
        right_mean = round(mean(right_totals))
        if left_mean == right_mean:
            continue
        if left_mean < right_mean:
            lower_value = left_value
            higher_value = right_value
            delta = right_mean - left_mean
        else:
            lower_value = right_value
            higher_value = left_value
            delta = left_mean - right_mean
        key = (segment, currency, axis, lower_value, higher_value)
        pair_deltas[key].append(delta)
        pair_counts[key] += len(left_totals) + len(right_totals)
        pair_subjects[key].add(subject_key)


def _scenarios_by_segment(scenarios: Sequence[Scenario]) -> dict[str, list[Scenario]]:
    scenarios_by_segment: dict[str, list[Scenario]] = defaultdict(list)
    for scenario in scenarios:
        category = scenario.metadata.get("category")
        if isinstance(category, str) and category:
            scenarios_by_segment[category].append(scenario)
    return scenarios_by_segment


def _principle_table_lines(
    findings: Sequence[PrincipleFinding],
    include_co_varied_axes: bool,
) -> list[str]:
    if include_co_varied_axes:
        lines = [
            "| Confidence | Segment | Axis | Lower Value | Higher Value | Mean Advantage | "
            "Subjects | Observations | Agreement | Co-Varied Axes |",
            "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |",
        ]
    else:
        lines = [
            "| Confidence | Segment | Axis | Lower Value | Higher Value | Mean Advantage | "
            "Subjects | Observations | Agreement |",
            "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |",
        ]
    for finding in findings:
        row = [
            finding.confidence,
            _escape_table(finding.segment),
            _escape_table(finding.axis),
            _escape_table(finding.lower_value),
            _escape_table(finding.higher_value),
            format_cents(finding.mean_delta_cents, finding.currency),
            str(finding.compared_subjects),
            str(finding.observation_count),
            _format_percent(finding.agreement_rate),
        ]
        if include_co_varied_axes:
            row.append(_escape_table(_format_co_varied_axes(finding.co_varied_axes)))
        lines.append("| " + " | ".join(row) + " |")
    return lines


def _scenario_axis_names() -> tuple[str, ...]:
    return (
        "channel",
        "location_label",
        "account_state",
        "device_profile",
        "fulfillment",
        "membership_state",
    )


def _escape_table(value: str) -> str:
    return value.replace("|", "\\|")


def _subject_segment(subject: Subject) -> str:
    category = subject.metadata.get("category")
    if isinstance(category, str) and category:
        return category
    return subject.kind


def _confidence(compared_subjects: int, observation_count: int) -> str:
    if compared_subjects >= 3 and observation_count >= 24:
        return "strong"
    if compared_subjects >= 2 and observation_count >= 8:
        return "moderate"
    return "exploratory"


def _confidence_rank(confidence: str) -> int:
    ranks = {"strong": 3, "moderate": 2, "exploratory": 1}
    return ranks.get(confidence, 0)


def _format_percent(value: float) -> str:
    return f"{value * 100:.0f}%"


def _format_co_varied_axes(axes: tuple[str, ...]) -> str:
    if not axes:
        return "none"
    return ", ".join(axes)
