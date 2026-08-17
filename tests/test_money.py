import unittest

from surveillance_pricing.money import format_cents, parse_cents, parse_optional_cents


class MoneyTests(unittest.TestCase):
    def test_parse_cents_handles_currency_symbols_and_commas(self) -> None:
        self.assertEqual(parse_cents("$1,234.56"), 123456)

    def test_parse_cents_rounds_half_up(self) -> None:
        self.assertEqual(parse_cents("10.235"), 1024)

    def test_parse_optional_cents_returns_none_for_missing_values(self) -> None:
        self.assertIsNone(parse_optional_cents(None))
        self.assertIsNone(parse_optional_cents(""))

    def test_format_cents_handles_negative_values(self) -> None:
        self.assertEqual(format_cents(-123, "USD"), "USD -1.23")


if __name__ == "__main__":
    unittest.main()
