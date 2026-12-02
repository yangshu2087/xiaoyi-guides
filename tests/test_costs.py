import json
from pathlib import Path
import subprocess
import sys
import unittest

from tools.costs import grid, rebate


class RebateTests(unittest.TestCase):
    def test_full_and_partial_eligibility(self):
        result = rebate("100", "100", "20", "USDT")
        self.assertEqual((result["estimatedRebate"], result["netFees"]), ("20", "80"))
        result = rebate("100", "80", "20", "USDT")
        self.assertEqual((result["estimatedRebate"], result["netFees"]), ("16", "84"))

    def test_exact_small_decimal(self):
        result = rebate("0.3", "0.3", "33.33333333", "USDT")
        self.assertEqual(result["estimatedRebate"], "0.09999999999")
        self.assertEqual(result["netFees"], "0.20000000001")

    def test_zero_and_full_rebate(self):
        self.assertEqual(rebate("0", "0", "100", "USDT")["netFees"], "0")
        self.assertEqual(rebate("10", "10", "0", "USDT")["netFees"], "10")
        self.assertEqual(rebate("10", "10", "100", "USDT")["netFees"], "0")

    def test_large_precision_retained(self):
        result = rebate("123456789012345678901234567890.123456789", "123456789012345678901234567890.123456789", "50", "USD")
        self.assertEqual(result["netFees"], "61728394506172839450617283945.0617283945")

    def test_reject_invalid_amounts(self):
        for value in ["", "-1", "NaN", "Infinity", "1e5", "1,000", "20%", None, 0.1]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                rebate(value, "0", "20", "USDT")

    def test_reject_ineligible_amount_or_rate(self):
        for args in [("10", "11", "20", "USDT"), ("10", "10", "101", "USDT"), ("10", "10", "20", "")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                rebate(*args)


class GridTests(unittest.TestCase):
    def basic(self, **kwargs):
        return grid("1", "100", "102", "0.1", "0.1", "USDT", **kwargs)

    def test_reference_cycle(self):
        result = self.basic()
        self.assertEqual((result["buyFee"], result["sellFee"], result["totalFees"]), ("0.1", "0.102", "0.202"))
        self.assertEqual(result["resultAfterSpecifiedCosts"], "1.798")
        self.assertFalse(result["extraCostsIncluded"])
        self.assertIsNone(result["extraCosts"])

    def test_explicit_extra_cost_can_make_result_negative(self):
        result = self.basic(extra_costs="2")
        self.assertEqual(result["resultAfterSpecifiedCosts"], "-0.202")
        self.assertTrue(result["extraCostsIncluded"])

    def test_partial_rebate_not_deducted_twice(self):
        result = self.basic(eligible_fees="0.1", rebate_percent="20", extra_costs="0")
        self.assertEqual(result["estimatedRebate"], "0.02")
        self.assertEqual(result["resultAfterSpecifiedCosts"], "1.818")

    def test_flat_and_falling_price(self):
        self.assertEqual(grid("1", "100", "100", "0.1", "0.1", "USDT")["resultAfterSpecifiedCosts"], "-0.2")
        self.assertEqual(grid("1", "100", "99", "0", "0", "USDT")["resultAfterSpecifiedCosts"], "-1")

    def test_fractional_quantity_exactness(self):
        result = grid("0.00000001", "0.1", "0.2", "0.1", "0.1", "USDT")
        self.assertEqual(result["buyFee"], "0.000000000001")
        self.assertEqual(result["sellFee"], "0.000000000002")
        self.assertEqual(result["resultAfterSpecifiedCosts"], "0.000000000997")

    def test_reject_invalid_grid_boundaries(self):
        cases = [dict(eligible_fees="0.203"), dict(rebate_percent="100.1"), dict(extra_costs="-1")]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.basic(**kwargs)
        for values in [("0", "100", "102", "0.1", "0.1"), ("1", "0", "102", "0.1", "0.1"), ("1", "100", "102", "101", "0.1")]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                grid(*values, currency="USDT")


class CommandLineTests(unittest.TestCase):
    tool = Path(__file__).resolve().parents[1] / "tools" / "costs.py"

    def test_cli_outputs_decimal_strings(self):
        process = subprocess.run([sys.executable, str(self.tool), "rebate", "--paid-fees", "100", "--eligible-fees", "80", "--rebate-percent", "20", "--currency", "USDT"], capture_output=True, text=True)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout)["netFees"], "84")

    def test_cli_rejects_missing_and_invalid_input(self):
        for arguments in [["rebate"], ["rebate", "--paid-fees", "10", "--eligible-fees", "11", "--rebate-percent", "20", "--currency", "USDT"]]:
            process = subprocess.run([sys.executable, str(self.tool), *arguments], capture_output=True, text=True)
            self.assertEqual(process.returncode, 2)
            self.assertIn("error:", process.stderr)
            self.assertNotIn("Traceback", process.stderr)


if __name__ == "__main__":
    unittest.main()
