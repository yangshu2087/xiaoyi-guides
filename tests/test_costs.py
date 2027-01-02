from decimal import Inexact, Rounded, localcontext
import json
from pathlib import Path
import subprocess
import sys
import unittest

from tools.costs import binance, grid, rebate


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


class BinanceTests(unittest.TestCase):
    def test_default_zero_rebate_neutral_base_fees(self):
        regular = binance("0")
        self.assertEqual(regular["requestedRebatePercent"], "0")
        self.assertEqual(regular["effectiveRebatePercent"], "0")
        self.assertEqual((regular["netMakerPercent"], regular["netTakerPercent"]), ("0.02", "0.05"))
        self.assertEqual(regular["netMakerPercent"], regular["baseMakerPercent"])
        self.assertEqual(regular["netTakerPercent"], regular["baseTakerPercent"])
        self.assertFalse(regular["vip3CliffTriggered"])
        self.assertIsNone(regular["cliffWarning"])

        for market, vip, expected_maker, expected_taker in [
            ("spot", 2, "0.06", "0.075"),
            ("futures", 2, "0.0144", "0.036"),
            ("futures", 3, "0.0108", "0.0288"),
            ("usdc-m", 3, "0", "0.02304"),
        ]:
            with self.subTest(market=market, vip=vip):
                result = binance(vip, market, bnb=True)
                self.assertEqual(result["requestedRebatePercent"], "0")
                self.assertEqual(result["effectiveRebatePercent"], "0")
                self.assertEqual(result["netMakerPercent"], result["afterBnbMakerPercent"])
                self.assertEqual(result["netTakerPercent"], result["afterBnbTakerPercent"])
                self.assertEqual((result["netMakerPercent"], result["netTakerPercent"]), (expected_maker, expected_taker))
                self.assertFalse(result["vip3CliffTriggered"])
                self.assertIsNone(result["cliffWarning"])

    def test_default_and_market_aliases(self):
        regular = binance("0")
        self.assertEqual((regular["vipLevel"], regular["tierLabel"]), (0, "Regular"))
        self.assertEqual(regular["market"], "usdt_m_futures")
        self.assertFalse(regular["bnbDiscountApplied"])
        self.assertEqual(regular["bnbDiscountPercent"], "0")
        self.assertEqual(regular["requestedRebatePercent"], "0")
        self.assertEqual(regular["effectiveRebatePercent"], "0")
        self.assertEqual((regular["netMakerPercent"], regular["netTakerPercent"]), ("0.02", "0.05"))
        self.assertFalse(regular["vip3CliffTriggered"])

        simulated = binance("0", rebate_percent="20")
        self.assertEqual((simulated["netMakerPercent"], simulated["netTakerPercent"]), ("0.016", "0.04"))

        for alias, market in [(" Spot ", "spot"), ("FUTURES", "usdt_m_futures"),
                              (" UsDt-M ", "usdt_m_futures"), ("USDC-M", "usdc_m_futures")]:
            with self.subTest(alias=alias):
                self.assertEqual(binance("1", alias), binance(1, market))
                self.assertEqual(binance("1", alias, rebate_percent="20"), binance(1, market, rebate_percent="20"))

    def test_bnb_net_rates_by_market_and_tier(self):
        cases = [
            ("spot", 0, "0.06", "0.06"), ("spot", 1, "0.054", "0.06"),
            ("spot", 2, "0.048", "0.06"), ("spot", 4, "0.03", "0.039"),
            ("spot", 5, "0.01875", "0.02325"), ("spot", 9, "0.00825", "0.01725"),
            ("futures", 0, "0.0144", "0.036"), ("usdt-m", 1, "0.01296", "0.036"),
            ("futures", 9, "0", "0.0153"), ("usdc-m", 0, "0", "0.0288"),
            ("usdc-m", 1, "0", "0.0288"), ("usdc-m", 2, "0", "0.02304"),
            ("usdc-m", 4, "0", "0.01485"), ("usdc-m", 5, "0", "0.01341"),
            ("usdc-m", 9, "0", "0.00846"),
        ]
        for market, vip, maker, taker in cases:
            with self.subTest(market=market, vip=vip):
                result = binance(vip, market, bnb=True, rebate_percent="20")
                self.assertTrue(result["bnbDiscountApplied"])
                self.assertEqual(result["bnbDiscountPercent"], "25" if market == "spot" else "10")
                self.assertEqual((result["netMakerPercent"], result["netTakerPercent"]), (maker, taker))
                self.assertFalse(result["vip3CliffTriggered"])
                self.assertIsNone(result["cliffWarning"])

    def test_usdt_vip2_reference_and_vip3_cutoff(self):
        before = binance(2, "futures", bnb=True, rebate_percent="20")
        self.assertEqual((before["baseMakerPercent"], before["baseTakerPercent"]), ("0.016", "0.04"))
        self.assertEqual((before["afterBnbMakerPercent"], before["afterBnbTakerPercent"]), ("0.0144", "0.036"))
        self.assertEqual((before["netMakerPercent"], before["netTakerPercent"]), ("0.01152", "0.0288"))
        self.assertTrue(before["referralEligible"])
        self.assertEqual(before["effectiveRebatePercent"], "20")
        self.assertEqual(before["vsVip2TakerDiffPercentPoints"], "0")
        self.assertEqual(before["vsVip2TakerRelativeChangePercent"], "0.00")
        self.assertIsNone(before["cliffWarning"])

        after = binance(3, "futures", bnb=True, rebate_percent="20")
        self.assertEqual((after["netMakerPercent"], after["netTakerPercent"]), ("0.0108", "0.0288"))
        self.assertEqual(after["vip2ReferenceNetMakerPercent"], "0.01152")
        self.assertEqual(after["vip2ReferenceNetTakerPercent"], "0.0288")
        self.assertFalse(after["referralEligible"])
        self.assertEqual((after["requestedRebatePercent"], after["effectiveRebatePercent"]), ("20", "0"))
        self.assertTrue(after["vip3CliffTriggered"])
        self.assertEqual(after["vsVip2TakerDiffPercentPoints"], "0")
        self.assertEqual(after["vsVip2TakerRelativeChangePercent"], "0.00")
        for fragment in ("VIP 3+ referral cutoff plateau", "0.0288%", "VIP 2", "0.00%"):
            self.assertIn(fragment, after["cliffWarning"])

    def test_usdt_vip4_cheaper_and_high_rebate_inversion(self):
        result = binance(4, "usdt-m", bnb=True, rebate_percent="20")
        self.assertEqual(result["netTakerPercent"], "0.027")
        self.assertEqual(result["vip2ReferenceNetTakerPercent"], "0.0288")
        self.assertEqual(result["vsVip2TakerDiffPercentPoints"], "-0.0018")
        self.assertEqual(result["vsVip2TakerRelativeChangePercent"], "-6.25")
        self.assertFalse(result["vip3CliffTriggered"])
        self.assertIsNone(result["cliffWarning"])
        result = binance(5, bnb=True, rebate_percent="20")
        self.assertEqual(result["netTakerPercent"], "0.0243")
        self.assertEqual(result["vsVip2TakerRelativeChangePercent"], "-15.63")
        self.assertFalse(result["vip3CliffTriggered"])
        self.assertIsNone(result["cliffWarning"])
        # Above 20% requested rebate still produces strict VIP 3 inversion.
        inverted = binance(3, "futures", bnb=True, rebate_percent="25")
        self.assertEqual(inverted["vip2ReferenceNetTakerPercent"], "0.027")
        self.assertEqual(inverted["netTakerPercent"], "0.0288")
        self.assertEqual(inverted["vsVip2TakerDiffPercentPoints"], "+0.0018")
        self.assertEqual(inverted["vsVip2TakerRelativeChangePercent"], "+6.67")
        self.assertTrue(inverted["vip3CliffTriggered"])
        self.assertIn("exceeds VIP 2", inverted["cliffWarning"])

    def test_spot_vip3_is_cheaper(self):
        result = binance(3, "spot", bnb=True, rebate_percent="20")
        self.assertEqual(result["netTakerPercent"], "0.045")
        self.assertEqual(result["vip2ReferenceNetTakerPercent"], "0.06")
        self.assertEqual(result["vsVip2TakerDiffPercentPoints"], "-0.015")
        self.assertEqual(result["vsVip2TakerRelativeChangePercent"], "-25.00")
        self.assertFalse(result["vip3CliffTriggered"])
        self.assertIsNone(result["cliffWarning"])

    def test_usdc_vip3_plateau_and_zero_maker(self):
        for vip in range(10):
            with self.subTest(vip=vip):
                result = binance(vip, "usdc-m", bnb=True, rebate_percent="20")
                for key in ("baseMakerPercent", "afterBnbMakerPercent", "netMakerPercent"):
                    self.assertEqual(result[key], "0")
                self.assertEqual(result["vip3CliffTriggered"], vip == 3)
        result = binance(3, "usdc_m_futures", bnb=True, rebate_percent="20")
        self.assertEqual(result["netTakerPercent"], "0.02304")
        self.assertEqual(result["vip2ReferenceNetTakerPercent"], "0.02304")
        self.assertEqual(result["vsVip2TakerDiffPercentPoints"], "0")
        self.assertEqual(result["vsVip2TakerRelativeChangePercent"], "0.00")
        self.assertIn("plateau", result["cliffWarning"])

    def test_reference_uses_requested_rebate_and_bnb_setting(self):
        result = binance(3, rebate_percent="10.00")
        self.assertEqual(result["vip2ReferenceNetTakerPercent"], "0.036")
        self.assertEqual(result["netTakerPercent"], "0.032")
        self.assertEqual(result["vsVip2TakerDiffPercentPoints"], "-0.004")
        self.assertEqual(result["vsVip2TakerRelativeChangePercent"], "-11.11")
        self.assertFalse(result["vip3CliffTriggered"])
        self.assertFalse(binance(3, bnb=True, rebate_percent="0")["vip3CliffTriggered"])
        self.assertEqual(binance(2, rebate_percent="100")["netTakerPercent"], "0")
        result = binance(3, rebate_percent="100")
        self.assertIsNone(result["vsVip2TakerRelativeChangePercent"])
        self.assertTrue(result["vip3CliffTriggered"])
        self.assertIn("undefined", result["cliffWarning"])

    def test_exact_precision_and_half_up_rounding(self):
        with localcontext() as context:
            context.prec = 3
            context.traps[Inexact] = context.traps[Rounded] = True
            result = binance(2, "spot", rebate_percent="99.999999999999999999999999999999")
            self.assertEqual(result["netTakerPercent"], "0." + "0" * 32 + "1")
            self.assertEqual(binance(5, "spot", rebate_percent="68")["vsVip2TakerRelativeChangePercent"], "-3.13")
            self.assertEqual(binance(3, bnb=True, rebate_percent="25")["vsVip2TakerRelativeChangePercent"], "+6.67")
            self.assertTrue(context.traps[Inexact])
            self.assertTrue(context.traps[Rounded])

    def test_invalid_inputs(self):
        for vip in (-1, 10, "2.5", True, False, 2.0, None, "VIP 2", "02", " 2", "２", ""):
            with self.subTest(vip=vip), self.assertRaisesRegex(ValueError, "vip:"):
                binance(vip)
        for market in ("coin-m", "", None, 1, []):
            with self.subTest(market=market), self.assertRaisesRegex(ValueError, "market:"):
                binance(0, market)
        for bnb in (1, 0, "True", None):
            with self.subTest(bnb=bnb), self.assertRaisesRegex(ValueError, "bnb:"):
                binance(2, bnb=bnb)
        for rate in ("-1", "100.01", "NaN", "20%", "2e1", "", None, 20):
            with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, "rebate_percent:"):
                binance(9, rebate_percent=rate)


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

    def test_binance_cli_matches_api(self):
        for vip, market in [(2, "futures"), (3, "futures"), (4, "usdt-m"), (3, "spot"), (3, "USDC-M")]:
            with self.subTest(vip=vip, market=market):
                process = subprocess.run([sys.executable, str(self.tool), "binance", "--vip", str(vip),
                                          "--market", market, "--bnb", "--rebate-percent", "20"],
                                         capture_output=True, text=True)
                self.assertEqual(process.returncode, 0, process.stderr)
                self.assertEqual(json.loads(process.stdout), binance(vip, market, bnb=True, rebate_percent="20"))
        # Default CLI omits --rebate-percent and must default to 0% neutral base fees.
        for args, expected in [
            (["binance", "--vip", "0"], binance(0)),
            (["binance", "--vip", "2", "--market", "futures", "--bnb"], binance(2, "futures", bnb=True)),
            (["binance", "--vip", "3", "--market", "futures", "--bnb"], binance(3, "futures", bnb=True)),
        ]:
            with self.subTest(args=args):
                process = subprocess.run([sys.executable, str(self.tool), *args],
                                         capture_output=True, text=True)
                self.assertEqual(process.returncode, 0, process.stderr)
                payload = json.loads(process.stdout)
                self.assertEqual(payload["requestedRebatePercent"], "0")
                self.assertEqual(payload["effectiveRebatePercent"], "0")
                self.assertEqual(payload, expected)

    def test_binance_cli_rejects_invalid_inputs(self):
        cases = [[], ["--vip", "3", "--market", "coin-m"], ["--vip", "2", "--bnb", "false"]]
        cases.extend(["--vip", vip] for vip in ("-1", "10", "2.5", "True", "2.0", "VIP"))
        cases.extend(["--vip", "3", "--rebate-percent", rate] for rate in ("-1", "101", "NaN", "20%"))
        for arguments in cases:
            with self.subTest(arguments=arguments):
                process = subprocess.run([sys.executable, str(self.tool), "binance", *arguments],
                                         capture_output=True, text=True)
                self.assertEqual(process.returncode, 2)
                self.assertIn("error:", process.stderr)
                self.assertNotIn("Traceback", process.stderr)


if __name__ == "__main__":
    unittest.main()
