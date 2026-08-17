"""Monte Carlo lever sweeps for consumer price-research strategy."""

from __future__ import annotations

import random
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from statistics import mean, median

from surveillance_pricing.money import format_cents


@dataclass(frozen=True)
class SavingsTrial:
    """Represents one simulated lever outcome."""

    transaction_savings_cents: int
    annual_savings_cents: int
    baseline_total_cents: int
    winning_total_cents: int


@dataclass(frozen=True)
class SavingsSummary:
    """Represents aggregate savings from many simulated lever trials."""

    key: str
    segment: str
    lever: str
    evidence_strength: str
    trial_count: int
    win_rate: float
    median_transaction_savings_cents: int
    p10_annual_savings_cents: int
    median_annual_savings_cents: int
    p90_annual_savings_cents: int
    mean_annual_savings_cents: int
    notes: str


def run_sweeps(iterations: int, seed: int) -> list[SavingsSummary]:
    """Run all built-in lever sweeps and return ranked savings summaries."""

    random_generator = random.Random(seed)
    experiments: list[Callable[[int, random.Random], SavingsSummary]] = [
        _experiment(
            key="restaurant_direct_pickup",
            segment="restaurant_delivery",
            lever="Order direct pickup instead of marketplace delivery",
            evidence_strength="high",
            notes=(
                "Captures menu markup, service fee, delivery fee, and delivery "
                "tip/convenience stack."
            ),
            trial_factory=_restaurant_direct_pickup_trial,
        ),
        _experiment(
            key="restaurant_direct_delivery",
            segment="restaurant_delivery",
            lever="Order direct delivery instead of marketplace delivery",
            evidence_strength="medium",
            notes=(
                "Keeps delivery convenience while reducing marketplace menu markup and "
                "service fees."
            ),
            trial_factory=_restaurant_direct_delivery_trial,
        ),
        _experiment(
            key="grocery_pickup",
            segment="grocery_delivery",
            lever="Use grocery pickup instead of marketplace delivery",
            evidence_strength="high",
            notes=(
                "Avoids most delivery fees and service fees while preserving online "
                "basket building."
            ),
            trial_factory=_grocery_pickup_trial,
        ),
        _experiment(
            key="instacart_price_group",
            segment="grocery_delivery",
            lever="Compare legitimate household/consenting shopper price groups before checkout",
            evidence_strength="high",
            notes="Models documented same-store same-time Instacart basket variation.",
            trial_factory=_instacart_price_group_trial,
        ),
        _experiment(
            key="hotel_channel_shop",
            segment="hotel",
            lever="Compare direct, member, mobile, and OTA final totals",
            evidence_strength="medium",
            notes=(
                "Models shopping multiple legitimate channels and picking the lowest final total."
            ),
            trial_factory=_hotel_channel_shop_trial,
        ),
        _experiment(
            key="hotel_member_rate",
            segment="hotel",
            lever="Check free hotel loyalty/member rate before booking",
            evidence_strength="high",
            notes="Models public member-rate discounts plus rough point value, before elite perks.",
            trial_factory=_hotel_member_rate_trial,
        ),
        _experiment(
            key="cashback_coupon_stack",
            segment="retail",
            lever="Stack coupon, cashback, and basket-threshold offers",
            evidence_strength="medium",
            notes="Models ordinary coupon/cashback discovery, not hidden personalized pricing.",
            trial_factory=_cashback_coupon_trial,
        ),
        _experiment(
            key="clean_session_check",
            segment="cross_market",
            lever="Compare logged-out clean session against normal logged-in session",
            evidence_strength="low",
            notes=(
                "Models small average effect with occasional larger steering or "
                "promotional differences."
            ),
            trial_factory=_clean_session_trial,
        ),
    ]
    summaries = [experiment(max(iterations, 1), random_generator) for experiment in experiments]
    summaries.sort(key=lambda item: item.median_annual_savings_cents, reverse=True)
    return summaries


def render_sweep_report(summaries: Sequence[SavingsSummary]) -> str:
    """Render sweep summaries as Markdown."""

    lines = [
        "# Lever Sweep Results",
        "",
        "These results are Monte Carlo estimates, not live retailer measurements.",
        "",
        "| Rank | Segment | Lever | Evidence | Win Rate | Median Per Use | Annual P10 | "
        "Annual Median | Annual P90 | Notes |",
        "| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for index, summary in enumerate(summaries, start=1):
        lines.append(
            "| "
            + " | ".join(
                [
                    str(index),
                    _escape(summary.segment),
                    _escape(summary.lever),
                    summary.evidence_strength,
                    _format_percent(summary.win_rate),
                    format_cents(summary.median_transaction_savings_cents),
                    format_cents(summary.p10_annual_savings_cents),
                    format_cents(summary.median_annual_savings_cents),
                    format_cents(summary.p90_annual_savings_cents),
                    _escape(summary.notes),
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def _experiment(
    key: str,
    segment: str,
    lever: str,
    evidence_strength: str,
    notes: str,
    trial_factory: Callable[[random.Random], SavingsTrial],
) -> Callable[[int, random.Random], SavingsSummary]:
    def run(iterations: int, random_generator: random.Random) -> SavingsSummary:
        trials = [trial_factory(random_generator) for _ in range(iterations)]
        transaction_savings = [trial.transaction_savings_cents for trial in trials]
        annual_savings = [trial.annual_savings_cents for trial in trials]
        wins = [savings for savings in transaction_savings if savings > 0]
        return SavingsSummary(
            key=key,
            segment=segment,
            lever=lever,
            evidence_strength=evidence_strength,
            trial_count=iterations,
            win_rate=len(wins) / len(trials),
            median_transaction_savings_cents=round(median(transaction_savings)),
            p10_annual_savings_cents=_percentile(annual_savings, 10),
            median_annual_savings_cents=round(median(annual_savings)),
            p90_annual_savings_cents=_percentile(annual_savings, 90),
            mean_annual_savings_cents=round(mean(annual_savings)),
            notes=notes,
        )

    return run


def _restaurant_direct_pickup_trial(random_generator: random.Random) -> SavingsTrial:
    order_count = random_generator.randint(24, 156)
    menu_subtotal = random_generator.randint(2200, 8500)
    marketplace_markup = random_generator.uniform(0.12, 0.28)
    service_fee = random_generator.uniform(0.10, 0.18)
    delivery_fee = random_generator.randint(199, 699)
    delivery_tip = random_generator.uniform(0.12, 0.20)
    marketplace_total = round(menu_subtotal * (1 + marketplace_markup))
    marketplace_total += round(marketplace_total * service_fee)
    marketplace_total += delivery_fee
    marketplace_total += round(menu_subtotal * delivery_tip)
    direct_pickup_total = round(menu_subtotal * random_generator.uniform(1.00, 1.03))
    return _trial(marketplace_total, direct_pickup_total, order_count)


def _restaurant_direct_delivery_trial(random_generator: random.Random) -> SavingsTrial:
    order_count = random_generator.randint(24, 104)
    menu_subtotal = random_generator.randint(2200, 8500)
    marketplace_markup = random_generator.uniform(0.12, 0.25)
    marketplace_service_fee = random_generator.uniform(0.10, 0.18)
    marketplace_delivery_fee = random_generator.randint(199, 699)
    direct_markup = random_generator.uniform(0.00, 0.06)
    direct_processing_fee = random_generator.uniform(0.025, 0.04)
    direct_delivery_fee = random_generator.randint(299, 799)
    delivery_tip = random_generator.uniform(0.12, 0.20)
    marketplace_total = round(menu_subtotal * (1 + marketplace_markup))
    marketplace_total += round(marketplace_total * marketplace_service_fee)
    marketplace_total += marketplace_delivery_fee
    marketplace_total += round(menu_subtotal * delivery_tip)
    direct_total = round(menu_subtotal * (1 + direct_markup))
    direct_total += round(direct_total * direct_processing_fee)
    direct_total += direct_delivery_fee
    direct_total += round(menu_subtotal * delivery_tip)
    return _trial(marketplace_total, direct_total, order_count)


def _grocery_pickup_trial(random_generator: random.Random) -> SavingsTrial:
    order_count = random_generator.randint(26, 104)
    basket_subtotal = random_generator.randint(4500, 22000)
    delivery_item_markup = random_generator.uniform(0.00, 0.08)
    service_fee = random_generator.uniform(0.05, 0.10)
    delivery_fee = random_generator.randint(399, 1099)
    pickup_fee = random_generator.choice([0, 0, 199, 399])
    delivery_total = round(basket_subtotal * (1 + delivery_item_markup))
    delivery_total += round(delivery_total * service_fee)
    delivery_total += delivery_fee
    pickup_total = basket_subtotal + pickup_fee
    return _trial(delivery_total, pickup_total, order_count)


def _instacart_price_group_trial(random_generator: random.Random) -> SavingsTrial:
    order_count = random_generator.randint(26, 104)
    basket_total = random_generator.randint(4500, 22000)
    observed_spread = max(0.0, random_generator.gauss(0.07, 0.025))
    observed_spread = min(observed_spread, 0.23)
    current_position = random_generator.uniform(0.25, 1.0)
    potential_savings_rate = observed_spread * current_position
    lower_total = round(basket_total * (1 - potential_savings_rate))
    return _trial(basket_total, lower_total, order_count)


def _hotel_channel_shop_trial(random_generator: random.Random) -> SavingsTrial:
    trip_count = random_generator.randint(2, 8)
    nights = random_generator.randint(1, 5)
    direct_rate = random_generator.randint(11000, 36000)
    direct_total = _hotel_total(direct_rate, nights, fee_rate=random_generator.uniform(0.06, 0.18))
    member_discount = random_generator.uniform(0.02, 0.10)
    mobile_discount = random_generator.uniform(0.00, 0.08)
    ota_discount = random_generator.uniform(-0.04, 0.16)
    ota_fee_rate = random_generator.uniform(0.08, 0.22)
    member_total = _hotel_total(
        round(direct_rate * (1 - member_discount)),
        nights,
        fee_rate=random_generator.uniform(0.06, 0.18),
    )
    mobile_member_total = _hotel_total(
        round(direct_rate * (1 - member_discount) * (1 - mobile_discount)),
        nights,
        fee_rate=random_generator.uniform(0.06, 0.18),
    )
    ota_total = _hotel_total(
        round(direct_rate * (1 - ota_discount)),
        nights,
        fee_rate=ota_fee_rate,
    )
    winning_total = min(direct_total, member_total, mobile_member_total, ota_total)
    return _trial(direct_total, winning_total, trip_count)


def _hotel_member_rate_trial(random_generator: random.Random) -> SavingsTrial:
    trip_count = random_generator.randint(2, 8)
    nights = random_generator.randint(1, 5)
    direct_rate = random_generator.randint(11000, 36000)
    discount = random_generator.uniform(0.02, 0.10)
    points_value = random_generator.uniform(0.02, 0.06)
    baseline_total = _hotel_total(
        direct_rate, nights, fee_rate=random_generator.uniform(0.06, 0.18)
    )
    member_total = _hotel_total(
        round(direct_rate * (1 - discount - points_value)),
        nights,
        fee_rate=random_generator.uniform(0.06, 0.18),
    )
    return _trial(baseline_total, member_total, trip_count)


def _cashback_coupon_trial(random_generator: random.Random) -> SavingsTrial:
    order_count = random_generator.randint(8, 52)
    basket_total = random_generator.randint(2500, 25000)
    coupon_hit = random_generator.random() < 0.42
    coupon_rate = random_generator.uniform(0.05, 0.18) if coupon_hit else 0.0
    cashback_rate = random_generator.uniform(0.01, 0.08)
    threshold_discount = random_generator.choice([0.0, 0.0, 0.05, 0.10])
    savings_rate = min(coupon_rate + cashback_rate + threshold_discount, 0.30)
    winning_total = round(basket_total * (1 - savings_rate))
    return _trial(basket_total, winning_total, order_count)


def _clean_session_trial(random_generator: random.Random) -> SavingsTrial:
    order_count = random_generator.randint(10, 80)
    baseline_total = random_generator.randint(2500, 55000)
    if random_generator.random() < 0.08:
        savings_rate = random_generator.uniform(0.03, 0.16)
    else:
        savings_rate = random_generator.uniform(-0.01, 0.025)
    clean_total = round(baseline_total * (1 - savings_rate))
    return _trial(baseline_total, clean_total, order_count)


def _hotel_total(nightly_rate: int, nights: int, fee_rate: float) -> int:
    subtotal = nightly_rate * nights
    return subtotal + round(subtotal * fee_rate)


def _trial(baseline_total: int, winning_total: int, count: int) -> SavingsTrial:
    savings = max(baseline_total - winning_total, 0)
    return SavingsTrial(
        transaction_savings_cents=savings,
        annual_savings_cents=savings * count,
        baseline_total_cents=baseline_total,
        winning_total_cents=winning_total,
    )


def _percentile(values: Iterable[int], percentile: int) -> int:
    ordered = sorted(values)
    if not ordered:
        return 0
    index = round((len(ordered) - 1) * percentile / 100)
    return ordered[index]


def _format_percent(value: float) -> str:
    return f"{value * 100:.0f}%"


def _escape(value: str) -> str:
    return value.replace("|", "\\|")
