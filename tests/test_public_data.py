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

        self.assertEqual(len(public_data["exchanges"]), 11)
        self.assertEqual(len(fees_json["exchanges"]), 11)
        self.assertEqual(len(fees_csv), 11)

        expected_primary = {
            "binance": ("XIAOYI20", "https://www.bsmkweb.net/join?ref=XIAOYI20", "20%"),
            "okx": ("XIAOYI20", "https://www.okx.com/join/XIAOYI20", "20%"),
            "bitget": ("XIAOYI60", "https://partner.bitget.store/bg/XIAOYI60", "49%/59%"),
            "gate": ("XIAOYIYI", "https://www.gatesites.net/zh/share/xiaoyi", "70%"),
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
        for rel in ["docs/zh-CN/binance.md", "docs/en/binance.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://www.bsmkweb.net/join?ref=XIAOYI20", content)
            self.assertNotIn("https://www.binance.com/join?ref=XIAOYI)", content)

        for rel in ["docs/zh-CN/okx.md", "docs/en/okx.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://www.okx.com/join/XIAOYI20", content)
            self.assertNotIn("XIAOYICLUB", content)

        for rel in ["docs/zh-CN/bitget.md", "docs/en/bitget.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://partner.bitget.store/bg/XIAOYI60", content)
            self.assertNotIn("partner.bitget.com/bg/xiaoyi", content)

        for rel in ["docs/zh-CN/gate.md", "docs/en/gate.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://www.gatesites.net/zh/share/xiaoyi", content)
            self.assertNotIn("gate.tv/share/xiaoyi", content)


if __name__ == "__main__":
    unittest.main()
