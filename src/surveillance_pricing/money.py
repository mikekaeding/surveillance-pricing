"""Parsing and formatting helpers for currency amounts stored as cents."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation


def parse_optional_cents(value: str | None) -> int | None:
    """Convert an optional decimal money string to cents."""

    if value is None or value == "":
        return None
    return parse_cents(value)


def parse_cents(value: str) -> int:
    """Convert a decimal money string to integer cents."""

    cleaned = value.strip().replace("$", "").replace(",", "")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation as error:
        raise ValueError(f"invalid money amount: {value}") from error
    cents = (amount * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(cents)


def format_cents(cents: int | None, currency: str = "USD") -> str:
    """Convert optional integer cents to a display string with currency."""

    if cents is None:
        return ""
    sign = "-" if cents < 0 else ""
    absolute_cents = abs(cents)
    dollars = absolute_cents // 100
    pennies = absolute_cents % 100
    return f"{currency} {sign}{dollars}.{pennies:02d}"
