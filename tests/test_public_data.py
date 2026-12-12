import csv
import json
from pathlib import Path
import unittest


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


if __name__ == "__main__":
    unittest.main()
