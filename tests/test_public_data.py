import csv
import json
from pathlib import Path
import unittest

from tools.costs import binance
from tools.generate_binance_fees import dataset


ROOT = Path(__file__).resolve().parents[1]


class PublicDatasetTests(unittest.TestCase):
    def test_public_exchanges_and_fee_datasets_match(self):
        public_data = json.loads((ROOT / "data" / "public-exchanges.json").read_text(encoding="utf-8"))
        fees_json = json.loads((ROOT / "data" / "exchanges-fees-2026.json").read_text(encoding="utf-8"))
        with (ROOT / "data" / "exchanges-fees-2026.csv").open(encoding="utf-8", newline="") as handle:
            fees_csv = list(csv.DictReader(handle))

        self.assertEqual(len(public_data["exchanges"]), 12)
        self.assertEqual(len(fees_json["exchanges"]), 12)
        self.assertEqual(len(fees_csv), 12)

        expected_primary = {
            "binance": ("XIAOYI20", "https://www.bsmkweb.net/join?ref=XIAOYI20", "20%"),
            "okx": ("XIAOYI20", "https://www.okx.com/join/XIAOYI20", "20%"),
            "bitget": ("XIAOYI60", "https://partner.bitget.store/bg/XIAOYI60", "49%/59%"),
            "gate": ("XIAOYIYI", "https://www.gatesites.net/zh/share/xiaoyi", "70%"),
            "huobi": ("XIAOYI", "https://www.htx.org.pl/invite/zh-cn/1h?invite_code=xiaoyi", "50%/60%"),
            "aster": ("431284", "https://www.asterdex.com/zh-CN/trade/pro/futures/BTCUSDT?ref=431284", "10%"),
            "lighter": ("XIAOYI", "https://app.lighter.xyz/?referral=XIAOYI&source=none", "10%"),
        }

        public_by_id = {item["id"]: item for item in public_data["exchanges"]}
        for ex_id, (code, url, rate) in expected_primary.items():
            entry = public_by_id[ex_id]
            self.assertEqual(entry["referralCode"], code)
            self.assertEqual(entry["registrationURL"], url)
            self.assertEqual(entry["displayedRate"], rate)

        # Note: HTX uses id "huobi" in public-exchanges.json and "htx" in exchanges-fees-2026
        id_map = {"htx": "huobi"}
        for fee_item, csv_row in zip(fees_json["exchanges"], fees_csv):
            self.assertEqual(fee_item["id"], csv_row["id"])
            self.assertEqual(fee_item["referralCode"], csv_row["referralCode"])
            self.assertEqual(fee_item["signupUrl"], csv_row["signupUrl"])
            pub_entry = public_by_id[id_map.get(fee_item["id"], fee_item["id"])]
            self.assertEqual(fee_item["referralCode"], pub_entry["referralCode"])
            self.assertEqual(fee_item["signupUrl"], pub_entry["registrationURL"])

    def test_markdown_guides_have_updated_primary_links(self):
        # Check Chinese docs keep China mirrors and English docs expose global official links
        zh_checks = [
            ("docs/zh-CN/binance.md", "https://www.bsmkweb.net/join?ref=XIAOYI20", "https://www.binance.com/join?ref=XIAOYI)"),
            ("docs/zh-CN/gate.md", "https://www.gatesites.net/zh/share/xiaoyi", "gate.tv/share/xiaoyi"),
            ("docs/zh-CN/htx.md", "https://www.htx.org.pl/invite/zh-cn/1h?invite_code=xiaoyi", "htx.com.ve"),
            ("docs/zh-CN/aster.md", "https://www.asterdex.com/zh-CN/trade/pro/futures/BTCUSDT?ref=431284", "/referral/431284"),
        ]
        for rel, must_have, must_not in zh_checks:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(must_have, content)
            self.assertNotIn(must_not, content)

        en_checks = [
            ("docs/en/binance.md", "https://www.binance.com/en/join?ref=XIAOYI20", "https://www.binance.com/join?ref=XIAOYI)"),
            ("docs/en/gate.md", "https://www.gate.com/en/share/xiaoyi", "gate.tv/share/xiaoyi"),
            ("docs/en/mexc.md", "https://www.mexc.com/acquisition/custom-sign-up?shareCode=mexc-xiaoyi", "gate.tv"),
            ("docs/en/htx.md", "https://www.htx.com/invite/en-us/1h?invite_code=xiaoyi", "htx.com.ve"),
            ("docs/en/aster.md", "https://www.asterdex.com/en/trade/pro/futures/BTCUSDT?ref=431284", "/referral/431284"),
        ]
        for rel, must_have, must_not in en_checks:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(must_have, content)
            self.assertNotIn(must_not, content)

        for rel in ["docs/zh-CN/okx.md", "docs/en/okx.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://www.okx.com/join/XIAOYI20", content)
            self.assertNotIn("XIAOYICLUB", content)

        for rel in ["docs/zh-CN/bitget.md", "docs/en/bitget.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://partner.bitget.store/bg/XIAOYI60", content)
            self.assertNotIn("partner.bitget.com/bg/xiaoyi", content)

        for rel in ["docs/zh-CN/lighter.md", "docs/en/lighter.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://app.lighter.xyz/?referral=XIAOYI&source=none", content)
            self.assertIn("XIAOYI", content)


class BinancePublicDataTests(unittest.TestCase):
    def test_binance_snapshot_and_csv_match_all_calculations(self):
        fields = (
            "vipLevel,tierLabel,market,bnbDiscountPct,referralEligible,xiaoyi20RebatePct,"
            "baseMakerPct,baseTakerPct,bnbMakerPct,bnbTakerPct,netNoBnbMakerPct,netNoBnbTakerPct,"
            "netBnbRebateMakerPct,netBnbRebateTakerPct,vsVip2NetTakerDeltaPct,rebateCliffWarning"
        ).split(",")
        path = ROOT / "data" / "binance-fee-tiers-2026"
        snapshot = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot, dataset())
        rows = snapshot["rows"]
        with path.with_suffix(".csv").open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(reader.fieldnames, fields)
            csv_rows = list(reader)
        self.assertEqual(len(rows), 30)
        self.assertEqual(len(csv_rows), 30)
        markets = ("spot", "usdt_m_futures", "usdc_m_futures")
        self.assertEqual([(row["market"], row["vipLevel"]) for row in rows],
                         [(market, vip) for market in markets for vip in range(10)])
        for row, csv_row in zip(rows, csv_rows):
            vip, market = row["vipLevel"], row["market"]
            with self.subTest(market=market, vip=vip):
                self.assertEqual(list(row), fields)
                self.assertIs(type(vip), int)
                self.assertIs(row["referralEligible"], vip < 3)
                self.assertEqual(row["xiaoyi20RebatePct"], "20" if vip < 3 else "0")
                self.assertEqual(csv_row, {key: json.dumps(value) if not isinstance(value, str) else value
                                           for key, value in row.items()})
                plain = binance(vip, market, rebate_percent="20")
                bnb = binance(vip, market, bnb=True, rebate_percent="20")
                self.assertEqual(row["tierLabel"], bnb["tierLabel"])
                self.assertEqual(row["bnbDiscountPct"], bnb["bnbDiscountPercent"])
                self.assertEqual(row["xiaoyi20RebatePct"], bnb["effectiveRebatePercent"])
                self.assertIs(row["referralEligible"], bnb["referralEligible"])
                for side in ("Maker", "Taker"):
                    self.assertEqual(row[f"base{side}Pct"], bnb[f"base{side}Percent"])
                    self.assertEqual(row[f"bnb{side}Pct"], bnb[f"afterBnb{side}Percent"])
                    self.assertEqual(row[f"netNoBnb{side}Pct"], plain[f"net{side}Percent"])
                    self.assertEqual(row[f"netBnbRebate{side}Pct"], bnb[f"net{side}Percent"])
                self.assertEqual(row["vsVip2NetTakerDeltaPct"], bnb["vsVip2TakerRelativeChangePercent"])
                self.assertIs(row["rebateCliffWarning"], bnb["vip3CliffTriggered"])

    def test_binance_cliff_rows(self):
        snapshot = json.loads((ROOT / "data/binance-fee-tiers-2026.json").read_text(encoding="utf-8"))
        rows = {(row["market"], row["vipLevel"]): row for row in snapshot["rows"]}
        usdt, usdc = "usdt_m_futures", "usdc_m_futures"
        self.assertEqual({key for key, row in rows.items() if row["rebateCliffWarning"]},
                         {(usdt, 3), (usdc, 3)})
        for market, vip, rate, delta in [
            (usdt, 1, "0.036", "+25.00"), (usdt, 2, "0.0288", "0.00"),
            (usdt, 3, "0.0288", "0.00"), (usdt, 4, "0.027", "-6.25"),
            (usdt, 5, "0.0243", "-15.63"),
            (usdc, 1, "0.0288", "+25.00"), (usdc, 2, "0.02304", "0.00"),
            (usdc, 3, "0.02304", "0.00"),
            ("spot", 2, "0.06", "0.00"), ("spot", 3, "0.045", "-25.00"),
        ]:
            with self.subTest(market=market, vip=vip):
                row = rows[market, vip]
                self.assertEqual(row["netBnbRebateTakerPct"], rate)
                self.assertEqual(row["vsVip2NetTakerDeltaPct"], delta)
                summary = snapshot["cliffSummary"][market][f"vip{vip}"]
                self.assertEqual(summary["netTaker"].rstrip("%").rstrip("0"), rate)
                self.assertEqual(summary["vsVip2"], delta + "%")
                self.assertIs(summary["rebateCliffWarning"], row["rebateCliffWarning"])
        self.assertEqual(rows[usdt, 1]["netBnbRebateMakerPct"], "0.01296")
        self.assertEqual(rows[usdt, 2]["netBnbRebateMakerPct"], "0.01152")
        for vip in range(10):
            for field in ("baseMakerPct", "bnbMakerPct", "netNoBnbMakerPct", "netBnbRebateMakerPct"):
                self.assertEqual(rows[usdc, vip][field], "0")

    def test_binance_metadata(self):
        snapshot = json.loads((ROOT / "data/binance-fee-tiers-2026.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["updatedAt"], "2026-12-12")
        self.assertEqual(snapshot["feeScheduleEffectiveDate"], "2026-03-19")
        self.assertEqual(snapshot["exchange"], "Binance")
        self.assertEqual(snapshot["referralVipCutoff"], 3)
        self.assertEqual(snapshot["officialReferralCode"], "XIAOYI20")
        self.assertEqual(snapshot["officialSignupUrlChina"], "https://www.bsmkweb.net/join?ref=XIAOYI20")
        self.assertEqual(snapshot["officialSignupUrlGlobal"], "https://www.binance.com/en/join?ref=XIAOYI20")
        self.assertEqual(snapshot["web3WalletReferralCode"], "XIAOYI")
        self.assertEqual(snapshot["web3WalletReferralUrl"], "https://web3.binance.com/referral?ref=XIAOYI")
        self.assertEqual(snapshot["web3WalletDiscountPct"], "30")
        self.assertIn("not affiliated", snapshot["brandDisambiguation"])
        self.assertEqual(snapshot["cliffSummary"]["usdt_m_futures"]["vip3"]["vsVip2Rounded"], "0.0%")
        self.assertEqual(snapshot["cliffSummary"]["usdt_m_futures"]["vip4"]["vsVip2Rounded"], "-6.3%")

    def test_binance_handbooks(self):
        slugs = [
            "binance-futures-referral-rebate-rules-2026",
            "binance-vip-fee-schedule-rebate-cliff-math",
            "binance-existing-account-referral-rebind-guide",
            "binance-web3-wallet-referral-alpha-fee-guide",
            "binance-china-mirror-subaccount-api-guide",
        ]
        for lang, host in [("zh-CN", "xiaoyi.club"), ("en", "cryptorebate.app")]:
            with self.subTest(lang=lang):
                content = (ROOT / "docs" / lang / "binance.md").read_text(encoding="utf-8")
                self.assertGreaterEqual(len(content.splitlines()), 140)
                for fragment in (
                    "XIAOYI20", "https://web3.binance.com/referral?ref=XIAOYI", "EEA", "Binance Japan",
                    "2025-08-01", "2025-10-25", "2025-12-10", "2026-03-19", "2026-03-24", "2026-07-01", "2026-09-28",
                    "0.01296%", "0.01152%", "0.0288%", "0.02304%", "0.0450%", "-6.25%", "0.0400%",
                    "Rewards Hub", "180", "> 90", "87cbb1ca0df34a348eaecb73c26167d7", "68e304ad69744396a4cd0cfe64b2ba53",
                    "https://xiaoyi.club/exchanges/binance/", "https://cryptorebate.app/exchanges/binance/",
                    "https://xiaoyi.app/rebate/binance/", "../../data/binance-fee-tiers-2026.csv",
                    "../../data/binance-fee-tiers-2026.json", "tools/costs.py binance --vip 2",
                    "tools/costs.py binance --vip 3",
                ):
                    self.assertIn(fragment, content)
                for slug in slugs:
                    self.assertIn(f"https://{host}/guides/{slug}/", content)
                for tool in ("old-account-checker", "rebate-truth-checker", "fee-calculator"):
                    self.assertIn(f"https://{host}/tools/{tool}/", content)
                for forbidden in ("ref=555BN", 'data-copy="555BN"', "&lt;", "&gt;"):
                    self.assertNotIn(forbidden, content)

    def test_binance_readme_links(self):
        for filename in ("README.md", "README.en.md"):
            with self.subTest(filename=filename):
                content = (ROOT / filename).read_text(encoding="utf-8")
                for fragment in (
                    "data/binance-fee-tiers-2026.csv", "data/binance-fee-tiers-2026.json",
                    "tools/costs.py binance --vip 2", "tools/costs.py binance --vip 3",
                    "https://web3.binance.com/referral?ref=XIAOYI", "XIAOYI20",
                    "https://xiaoyi.club/exchanges/binance/", "https://cryptorebate.app/exchanges/binance/",
                ):
                    self.assertIn(fragment, content)


if __name__ == "__main__":
    unittest.main()
