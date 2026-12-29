import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from tools.costs import binance
from tools.generate_binance_fees import dataset
from tools.sync_datasets import (
    STRIPPED_BINANCE_METADATA,
    STRIPPED_EXCHANGE_FIELDS,
    sanitize_binance_snapshot,
    sanitize_channel_snapshot,
)


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
KAGGLE = ROOT / "datasets/kaggle"
RESEARCH = "research-fee-schedules-2026"
CHANNEL = "exchanges-fees-2026"
TIERS = "binance-fee-tiers-2026"
BASE_FEES = ("spotMakerPct", "spotTakerPct", "futuresMakerPct", "futuresTakerPct")
MIRRORS = ("bsmkweb.net", "gatesites.net", "htx.org.pl")
RESEARCH_COLUMNS = (
    "exchangeId,exchangeName,tier,venueType,feeTierLabel,spotMakerPct,spotTakerPct,futuresMakerPct,"
    "futuresTakerPct,nativeTokenSymbol,nativeTokenSpotDiscountPct,nativeTokenFuturesDiscountPct,"
    "officialFeeScheduleUrl,officialFuturesFeeUrl,effectiveDate,reviewedAt,changelogNote"
).split(",")
CHANNEL_COLUMNS = (
    "id,name,nameZh,tier,referralCode,signupUrl,signupUrlGlobal,listedBenefitEn,listedBenefitZh,"
    "personalSpotRebatePct,personalFuturesRebatePct,requiresPartnerSetup,maxEligibleVolumeUsd,"
    "spotMakerPct,spotTakerPct,netSpotTakerPct,futuresMakerPct,futuresTakerPct,netFuturesTakerPct,"
    "checkedAt,exchangeId,officialFeeScheduleUrl,signupPaused,feeTierLabel,initialRebatePct,"
    "initialNetSpotTakerPct,initialNetFuturesTakerPct,standardRegularOrderFeePct"
).split(",")
ML_CHANNEL_COLUMNS = [col for col in CHANNEL_COLUMNS if col not in STRIPPED_EXCHANGE_FIELDS]
ML_BINANCE_COLUMNS = (
    "vipLevel,tierLabel,market,bnbDiscountPct,referralEligible,tierRebatePct,"
    "baseMakerPct,baseTakerPct,bnbMakerPct,bnbTakerPct,netNoBnbMakerPct,netNoBnbTakerPct,"
    "netBnbRebateMakerPct,netBnbRebateTakerPct,vsVip2NetTakerDeltaPct,rebateCliffWarning"
).split(",")
ML_FORBIDDEN_KEYS = frozenset({
    *STRIPPED_EXCHANGE_FIELDS,
    *STRIPPED_BINANCE_METADATA,
    "xiaoyi20RebatePct",
})
ML_FORBIDDEN_DATA_TERMS = (
    *MIRRORS,
    "xiaoyi20rebatepct",
    "referralcode",
    "signupurl",
    "signupurlglobal",
    "signuppaused",
    "officialreferralcode",
    "web3walletreferral",
    "xiaoyi50",
    "xiaoyi20",
    "xiaoyi33",
    "xiaoyi60",
    "xiaoyiyi",
    "mexc-xiaoyi",
    "xiaoyiclub",
    "431284",
    "ref=",
    "/join/",
    "/share/",
    "sharecode=",
    "invite_code=",
    "referral=",
    "vipcode=",
    "partner.bybit.com",
    "kucoin.com/r/",
    "web3.binance.com/referral",
    "555bn",
)


def iter_json_keys(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield key
            yield from iter_json_keys(value)
    elif isinstance(obj, list):
        for item in obj:
            yield from iter_json_keys(item)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class FeeLayerTests(unittest.TestCase):
    def setUp(self):
        self.research = load_json(DATA / f"{RESEARCH}.json")
        self.channel = load_json(DATA / f"{CHANNEL}.json")
        self.by_id = {r["exchangeId"]: r for r in self.research["exchanges"]}

    def assert_csv_matches(self, path, columns, rows):
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(reader.fieldnames, columns)
            actual = list(reader)
        self.assertEqual(len(actual), len(rows))
        for row, record in zip(rows, actual):
            self.assertEqual(list(row), columns)
            expected = {k: v if isinstance(v, str) else json.dumps(v) for k, v in row.items()}
            if row.get("effectiveDate", "") is None:
                expected["effectiveDate"] = ""
            self.assertEqual(record, expected)

    def test_partner_setup(self):
        partners = {"bitget", "gate", "mexc", "kucoin"}
        rows = self.channel["exchanges"]
        self.assertEqual({r["id"] for r in rows if r["requiresPartnerSetup"]}, partners)
        for row in rows:
            self.assertIs(row["requiresPartnerSetup"], row["id"] in partners)

        path = ROOT.parent / "rebate-sites/data/exchanges.json"
        if path.exists():
            self.check_source(path)

    def check_source(self, path):
        source = load_json(path)["exchanges"]
        self.assertCountEqual([r["id"] for r in source], self.by_id.keys())
        channels = {r["id"]: r for r in self.channel["exchanges"]}
        for item in source:
            key = item["id"]
            base, channel = self.by_id[key], channels[key]
            self.assertIs(channel["requiresPartnerSetup"], item.get("requiresPartnerSetup", False))
            self.assertEqual(channel["referralCode"], item["code"])
            fees = item.get("paidTier") or item["fees"]
            for field in BASE_FEES:
                self.assertEqual(base[field], fees[field])
                self.assertEqual(channel[field], fees[field])
            for suffix in ("Symbol", "SpotDiscountPct", "FuturesDiscountPct"):
                self.assertEqual(base["nativeToken" + suffix], fees["token" + suffix])

    def test_research(self):
        rows = self.research["exchanges"]
        self.assertEqual(len(rows), 12)
        self.assertEqual(len(self.by_id), 12)
        self.assertEqual(self.research["schemaVersion"], "2.0")
        self.assertEqual(self.research["layer"], "research_fee_schedules")
        self.assertIs(self.research["containsReferralData"], False)
        self.assertEqual(self.research["updatedAt"], "2026-12-16")
        self.assertEqual(self.research["license"], "MIT")
        self.assertTrue(self.research["methodology"])
        self.assert_csv_matches(DATA / f"{RESEARCH}.csv", RESEARCH_COLUMNS, rows)
        schedules = {
            "binance": "https://www.binance.com/en/fee/trading",
            "okx": "https://www.okx.com/fees",
            "bybit": "https://www.bybit.com/en/help-center/article/Bybit-Trading-Fee-Structure",
            "bitget": "https://www.bitget.com/fee",
            "gate": "https://www.gate.com/fee",
            "mexc": "https://www.mexc.com/fee",
            "kucoin": "https://www.kucoin.com/vip/privilege",
            "htx": "https://www.htx.com/fee/",
            "hyperliquid": "https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees",
            "backpack": "https://support.backpack.exchange/exchange/trading/trading-fees",
            "aster": "https://docs.asterdex.com/",
            "lighter": "https://docs.lighter.xyz/trading/trading-fees",
        }
        futures = {
            "binance": "https://www.binance.com/en/fee/futureFee",
            "backpack": "https://support.backpack.exchange/exchange/trading/futures/fees",
        }
        self.assertEqual(self.by_id.keys(), schedules.keys())
        for key, row in self.by_id.items():
            self.assertEqual(row["reviewedAt"], "2026-12-16")
            self.assertTrue(row["changelogNote"])
            self.assertEqual(row["officialFeeScheduleUrl"], schedules[key])
            self.assertEqual(row["officialFuturesFeeUrl"], futures.get(key, schedules[key]))
        self.assertEqual(self.by_id["binance"]["effectiveDate"], "2026-03-19")
        forbidden = MIRRORS + ("xiaoyi", "431284", "ref=", "/join/", "/share/", "sharecode=",
                               "invite_code=", "referral=")
        for ext in ("csv", "json"):
            content = (DATA / f"{RESEARCH}.{ext}").read_text(encoding="utf-8").lower()
            for term in forbidden:
                self.assertNotIn(term, content)

    def test_activation_and_account_tiers(self):
        rows = {row["id"]: row for row in self.channel["exchanges"]}
        for row in rows.values():
            self.assertIsInstance(row["signupPaused"], bool)
            self.assertEqual(bool(row["signupUrl"]), not row["signupPaused"])
        bit = rows["bitget"]
        self.assertIn("languageType=1", bit["signupUrl"])
        self.assertNotIn("languageType=1", bit["signupUrlGlobal"])
        self.assertEqual([bit[key] for key in ("initialRebatePct", "initialNetSpotTakerPct",
                          "initialNetFuturesTakerPct")], [20, 0.08, 0.048])
        self.assertEqual((bit["personalSpotRebatePct"], bit["personalFuturesRebatePct"]), (50, 60))
        self.assertIn("manual", bit["listedBenefitEn"])
        lighter = rows["lighter"]
        self.assertIn("Advanced", lighter["feeTierLabel"])
        self.assertEqual((lighter["standardRegularOrderFeePct"], lighter["netFuturesTakerPct"]), (0, 0.0252))

    def test_channel_join(self):
        rows = self.channel["exchanges"]
        self.assertEqual(self.channel["updatedAt"], "2026-12-28")
        self.assertEqual(self.channel["layer"], "channel_benefits")
        self.assertEqual(self.channel["researchLayerFile"], f"{RESEARCH}.json")
        self.assert_csv_matches(DATA / f"{CHANNEL}.csv", CHANNEL_COLUMNS, rows)
        self.assertCountEqual([r["exchangeId"] for r in rows], self.by_id.keys())
        for row in rows:
            self.assertEqual(row["exchangeId"], row["id"])
            for field in (*BASE_FEES, "officialFeeScheduleUrl"):
                self.assertEqual(row[field], self.by_id[row["id"]][field])

    def test_global_packages(self):
        tiers = sanitize_binance_snapshot(load_json(DATA / f"{TIERS}.json"))
        channel = sanitize_channel_snapshot(self.channel)
        for folder in (KAGGLE, ROOT / "datasets/huggingface"):
            with self.subTest(package=folder.name):
                for name in (f"{RESEARCH}.csv", f"{RESEARCH}.json"):
                    self.assertEqual((folder / name).read_bytes(), (DATA / name).read_bytes())
                self.assertEqual(load_json(folder / f"{TIERS}.json"), tiers)
                self.assertEqual(load_json(folder / f"{CHANNEL}.json"), channel)
                self.assert_csv_matches(folder / f"{CHANNEL}.csv", ML_CHANNEL_COLUMNS, channel["exchanges"])
                with (folder / f"{TIERS}.csv").open(encoding="utf-8", newline="") as handle:
                    reader = csv.DictReader(handle)
                    self.assertEqual(reader.fieldnames, ML_BINANCE_COLUMNS)
                    actual_tiers = list(reader)
                expected_tiers = [
                    {k: json.dumps(v) if not isinstance(v, str) else v for k, v in row.items()}
                    for row in tiers["rows"]
                ]
                self.assertEqual(actual_tiers, expected_tiers)
                for path in folder.rglob("*"):
                    if path.is_file():
                        content = path.read_bytes().lower()
                        for term in (*MIRRORS, "basetakerpercent", "nettakerpercent"):
                            self.assertNotIn(term.encode(), content, str(path))

    def test_ml_mirrors_sanitized_no_promotional_leaks(self):
        data_stems = (RESEARCH, CHANNEL, TIERS)
        for folder in (KAGGLE, ROOT / "datasets/huggingface"):
            for csv_path in sorted(folder.glob("*.csv")):
                with self.subTest(file=str(csv_path.relative_to(ROOT))):
                    with csv_path.open(encoding="utf-8", newline="") as handle:
                        fieldnames = next(csv.reader(handle))
                    for col in fieldnames:
                        self.assertNotIn(col, ML_FORBIDDEN_KEYS)
                        col_low = col.lower()
                        for banned in ("xiaoyi", "signup", "referralcode"):
                            self.assertNotIn(banned, col_low)
                    raw_low = csv_path.read_text(encoding="utf-8").lower()
                    for term in ML_FORBIDDEN_DATA_TERMS:
                        self.assertNotIn(term, raw_low, f"{term!r} leaked into {csv_path}")

            for stem in data_stems:
                json_path = folder / f"{stem}.json"
                with self.subTest(file=str(json_path.relative_to(ROOT))):
                    payload = load_json(json_path)
                    for key in iter_json_keys(payload):
                        self.assertNotIn(key, ML_FORBIDDEN_KEYS)
                        key_low = key.lower()
                        for banned in ("xiaoyi", "signupurl", "referralcode"):
                            self.assertNotIn(banned, key_low)
                    raw_low = json_path.read_text(encoding="utf-8").lower()
                    for term in ML_FORBIDDEN_DATA_TERMS:
                        self.assertNotIn(term, raw_low, f"{term!r} leaked into {json_path}")

            readme_path = folder / "README.md"
            with self.subTest(file=str(readme_path.relative_to(ROOT))):
                readme_text = readme_path.read_text(encoding="utf-8")
                self.assertIn("https://cryptorebate.app/", readme_text)
                self.assertIn("tierRebatePct", readme_text)
                self.assertIn("tools/costs.py binance --vip 2", readme_text)
                readme_low = readme_text.lower()
                for term in (*MIRRORS, "xiaoyi20rebatepct", "xiaoyi50", "xiaoyi20", "555bn", "ref=",
                             "/join/", "/share/", "sharecode=", "invite_code=", "referral=",
                             "xiaoyi.app/rebate/"):
                    self.assertNotIn(term, readme_low, f"{term!r} leaked into {readme_path}")

        metadata_text = (KAGGLE / "dataset-metadata.json").read_text(encoding="utf-8")
        self.assertIn("https://cryptorebate.app/", metadata_text)
        self.assertIn("tierRebatePct", metadata_text)
        metadata_low = metadata_text.lower()
        for term in (*MIRRORS, "xiaoyi20rebatepct", "referralcode", "signupurl", "signuppaused",
                     "xiaoyi50", "xiaoyi20", "555bn", "ref=", "/join/", "/share/", "xiaoyi.app/rebate/"):
            self.assertNotIn(term, metadata_low, f"{term!r} leaked into dataset-metadata.json")

    def test_kaggle_metadata(self):
        metadata = load_json(KAGGLE / "dataset-metadata.json")
        self.assertEqual(metadata["licenses"], [{"name": "MIT"}])
        resources = metadata["resources"]
        self.assertCountEqual([r["path"] for r in resources], [f"{name}.csv" for name in (RESEARCH, CHANNEL, TIERS)])
        for resource in resources:
            fields = resource["schema"]["fields"]
            with (KAGGLE / resource["path"]).open(encoding="utf-8", newline="") as handle:
                self.assertEqual([f["name"] for f in fields], next(csv.reader(handle)))
            for field in fields:
                self.assertTrue(field["description"])
                self.assertTrue(field["type"])

    def test_kaggle_simulation(self):
        stem = KAGGLE / "binance-vip3-fee-cliff-simulation"
        output = subprocess.check_output([sys.executable, str(stem.with_suffix(".py"))], cwd=ROOT, text=True)
        notebook = load_json(stem.with_suffix(".ipynb"))
        self.assertEqual(notebook["nbformat"], 4)
        cells = ["".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"]
        program = "\n".join(f"exec({code!r})" for code in cells)
        for package_dir in (KAGGLE, ROOT / "datasets/huggingface"):
            with self.subTest(package=package_dir.name):
                result = subprocess.check_output([sys.executable, "-c", program], cwd=package_dir, text=True)
                self.assertEqual(result, output)
        hf_readme = (ROOT / "datasets/huggingface/README.md").read_text(encoding="utf-8")
        for col in ("exchangeId", "feeTierLabel", "spotTakerPct", "futuresTakerPct",
                    "baseTakerPct", "netBnbRebateTakerPct", "rebateCliffWarning"):
            self.assertIn(f'"{col}"', hf_readme)
        for value in ("VIP 2 = VIP 3 = 0.0288%", "VIP 2 = VIP 3 = 0.02304%", "-6.25%",
                      "1,000,000 | 288.00 | 288.00 | 270.00"):
            self.assertIn(value, output)
        for key in self.by_id:
            self.assertIn(f"\n{key} |", output)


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
            "binance": ("XIAOYI50", "https://www.bsmkweb.net/join?ref=XIAOYI50", "20%"),
            "okx": ("XIAOYI20", "https://www.okx.com/join/XIAOYI20", "20%"),
            "bitget": ("XIAOYI60", "https://www.bitget.com/expressly?channelCode=bea6&vipCode=XIAOYI60&languageType=1&cfdMode=1&groupId=1138903", "50%/60%"),
            "gate": ("XIAOYIYI", "https://www.gatesites.net/zh/share/xiaoyi", "50%/70%"),
            "mexc": ("mexc-xiaoyi", "https://www.mexc.com/zh-MY/acquisition/custom-sign-up?shareCode=mexc-xiaoyi", "70%"),
            "htx": ("XIAOYI", "https://www.htx.org.pl/invite/zh-cn/1h?invite_code=xiaoyi", "50%/60%"),
            "aster": ("431284", "https://www.asterdex.com/zh-CN/trade/pro/futures/BTCUSDT?ref=431284", "10%"),
            "lighter": ("XIAOYI", "https://app.lighter.xyz/?referral=XIAOYI&source=none", "10%"),
        }

        public_by_id = {item["id"]: item for item in public_data["exchanges"]}
        self.assertNotIn("huobi", public_by_id)
        for ex_id, (code, url, rate) in expected_primary.items():
            entry = public_by_id[ex_id]
            self.assertEqual(entry["referralCode"], code)
            self.assertEqual(entry["registrationURL"], url)
            self.assertEqual(entry["displayedRate"], rate)

        for fee_item, csv_row in zip(fees_json["exchanges"], fees_csv):
            self.assertEqual(fee_item["id"], csv_row["id"])
            self.assertEqual(fee_item["referralCode"], csv_row["referralCode"])
            self.assertEqual(fee_item["signupUrl"], csv_row["signupUrl"])
            pub_entry = public_by_id[fee_item["id"]]
            self.assertEqual(fee_item["referralCode"], pub_entry["referralCode"])
            self.assertEqual(fee_item["signupUrl"], pub_entry["registrationURL"])

    def test_markdown_guides_have_updated_primary_links(self):
        # Check Chinese docs keep China mirrors and English docs expose global official links
        zh_checks = [
            ("docs/zh-CN/binance.md", "https://www.bsmkweb.net/join?ref=XIAOYI50", "https://www.binance.com/join?ref=XIAOYI)"),
            ("docs/zh-CN/gate.md", "https://www.gatesites.net/zh/share/xiaoyi", "gate.tv/share/xiaoyi"),
            ("docs/zh-CN/htx.md", "https://www.htx.org.pl/invite/zh-cn/1h?invite_code=xiaoyi", "htx.com.ve"),
            ("docs/zh-CN/aster.md", "https://www.asterdex.com/zh-CN/trade/pro/futures/BTCUSDT?ref=431284", "/referral/431284"),
            ("docs/zh-CN/backpack.md", "https://backpack.exchange/join/xiaoyi", "xiaoyi.app/rebate/"),
            ("docs/zh-CN/hyperliquid.md", "https://app.hyperliquid.xyz/join/XIAOYI", "xiaoyi.app/rebate/"),
            ("docs/zh-CN/kucoin.md", "https://www.kucoin.com/r/af/xiaoyiclub", "xiaoyi.app/rebate/"),
        ]
        for rel, must_have, must_not in zh_checks:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(must_have, content)
            self.assertNotIn(must_not, content)

        en_checks = [
            ("docs/en/binance.md", "https://www.binance.com/en/join?ref=XIAOYI50", "https://www.binance.com/join?ref=XIAOYI)"),
            ("docs/en/gate.md", "https://www.gate.com/en/share/xiaoyi", "gate.tv/share/xiaoyi"),
            ("docs/en/mexc.md", "https://www.mexc.com/acquisition/custom-sign-up?shareCode=mexc-xiaoyi", "gate.tv"),
            ("docs/en/htx.md", "https://www.htx.com/invite/en-us/1h?invite_code=xiaoyi", "htx.com.ve"),
            ("docs/en/aster.md", "https://www.asterdex.com/en/trade/pro/futures/BTCUSDT?ref=431284", "/referral/431284"),
            ("docs/en/backpack.md", "https://backpack.exchange/join/xiaoyi", "xiaoyi.app/rebate/"),
            ("docs/en/hyperliquid.md", "https://app.hyperliquid.xyz/join/XIAOYI", "xiaoyi.app/rebate/"),
            ("docs/en/kucoin.md", "https://www.kucoin.com/r/af/xiaoyiclub", "xiaoyi.app/rebate/"),
        ]
        for rel, must_have, must_not in en_checks:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(must_have, content)
            self.assertNotIn(must_not, content)

        for rel in ["docs/zh-CN/okx.md", "docs/en/okx.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://www.okx.com/join/XIAOYI20", content)
            self.assertIn("https://web3.okx.com/join/XIAOYIYI", content)
            self.assertNotIn("XIAOYICLUB", content)

        zh_bitget = (ROOT / "docs/zh-CN/bitget.md").read_text(encoding="utf-8")
        self.assertIn("https://www.bitget.com/expressly?channelCode=bea6&vipCode=XIAOYI60&languageType=1&cfdMode=1&groupId=1138903", zh_bitget)
        self.assertIn("50%/60%", zh_bitget)
        self.assertNotIn("partner.bitget.com/bg/xiaoyi", zh_bitget)

        en_bitget = (ROOT / "docs/en/bitget.md").read_text(encoding="utf-8")
        self.assertIn("https://www.bitget.com/expressly?channelCode=bea6&vipCode=XIAOYI60&cfdMode=1&groupId=1138903", en_bitget)
        self.assertNotIn("languageType=1", en_bitget)
        self.assertIn("50%/60%", en_bitget)
        self.assertNotIn("partner.bitget.com/bg/xiaoyi", en_bitget)

        for rel in ["docs/zh-CN/lighter.md", "docs/en/lighter.md"]:
            content = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("https://app.lighter.xyz/?referral=XIAOYI&source=none", content)
            self.assertIn("XIAOYI", content)

        zh_binance = (ROOT / "docs/zh-CN/binance.md").read_text(encoding="utf-8")
        self.assertIn("| [交易所新账户注册](https://www.bsmkweb.net/join?ref=XIAOYI50) | **`XIAOYI50`** |", zh_binance)
        self.assertIn("早期官方码 `XIAOYI20` 仍有效", zh_binance)

        public_data = json.loads((ROOT / "data" / "public-exchanges.json").read_text(encoding="utf-8"))
        mexc_pub = next(item for item in public_data["exchanges"] if item["id"] == "mexc")
        self.assertNotIn("20%", mexc_pub["rateMeaning"])
        self.assertNotIn("20%", mexc_pub["catalogNote"])
        self.assertIn("70%", mexc_pub["rateMeaning"])
        self.assertIn("70%", mexc_pub["catalogNote"])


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
        self.assertEqual(snapshot["updatedAt"], "2026-12-28")
        self.assertEqual(snapshot["feeScheduleEffectiveDate"], "2026-03-19")
        self.assertEqual(snapshot["exchange"], "Binance")
        self.assertEqual(snapshot["referralVipCutoff"], 3)
        self.assertEqual(snapshot["officialReferralCode"], "XIAOYI50")
        self.assertEqual(snapshot["legacyOfficialReferralCode"], "XIAOYI20")
        self.assertEqual(snapshot["officialSignupUrlChina"], "https://www.bsmkweb.net/join?ref=XIAOYI50")
        self.assertEqual(snapshot["officialSignupUrlGlobal"], "https://www.binance.com/en/join?ref=XIAOYI50")
        self.assertEqual(snapshot["web3WalletReferralCode"], "XIAOYI")
        self.assertEqual(snapshot["web3WalletReferralUrl"], "https://web3.binance.com/referral?ref=XIAOYI")
        self.assertEqual(snapshot["web3WalletDiscountPct"], "30")
        self.assertIn("Do not use 555BN from older posts", snapshot["brandDisambiguation"])
        self.assertNotIn("not affiliated", snapshot["brandDisambiguation"])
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
                    "XIAOYI50", "XIAOYI20", "https://web3.binance.com/referral?ref=XIAOYI", "EEA", "Binance Japan",
                    "2025-08-01", "2025-10-25", "2025-12-10", "2026-03-19", "2026-03-24", "2026-07-01", "2026-09-28",
                    "0.01296%", "0.01152%", "0.0288%", "0.02304%", "0.0450%", "-6.25%", "0.0400%",
                    "Rewards Hub", "180", "> 90", "87cbb1ca0df34a348eaecb73c26167d7", "68e304ad69744396a4cd0cfe64b2ba53",
                    "https://xiaoyi.club/exchanges/binance/", "https://cryptorebate.app/exchanges/binance/",
                    "../../data/binance-fee-tiers-2026.csv",
                    "../../data/binance-fee-tiers-2026.json", "tools/costs.py binance --vip 2",
                    "tools/costs.py binance --vip 3",
                ):
                    self.assertIn(fragment, content)
                for slug in slugs:
                    self.assertIn(f"https://{host}/guides/{slug}/", content)
                for tool in ("old-account-checker", "rebate-truth-checker", "fee-calculator"):
                    self.assertIn(f"https://{host}/tools/{tool}/", content)
                for forbidden in ("ref=555BN", 'data-copy="555BN"', "&lt;", "&gt;", "xiaoyi.app/rebate/"):
                    self.assertNotIn(forbidden, content)

    def test_binance_readme_links(self):
        for filename in ("README.md", "README.en.md"):
            with self.subTest(filename=filename):
                content = (ROOT / filename).read_text(encoding="utf-8")
                for fragment in (
                    "data/binance-fee-tiers-2026.csv", "data/binance-fee-tiers-2026.json",
                    "tools/costs.py binance --vip 2", "tools/costs.py binance --vip 3",
                    "https://web3.binance.com/referral?ref=XIAOYI", "XIAOYI50", "XIAOYI20",
                    "https://xiaoyi.club/exchanges/binance/", "https://cryptorebate.app/exchanges/binance/",
                ):
                    self.assertIn(fragment, content)
                above_fold = "\n".join(content.splitlines()[:25])
                self.assertIn("0.0288%", above_fold)
                self.assertIn("tools/costs.py binance --vip 2", above_fold)
                self.assertIn("MIT", above_fold)
                for promo in ("join?ref=", "bsmkweb.net", "referral?ref=", "XIAOYI50", "XIAOYI20", "555BN"):
                    self.assertNotIn(promo, above_fold, f"{promo!r} must not appear above the fold in {filename}")

        en_readme = (ROOT / "README.en.md").read_text(encoding="utf-8")
        self.assertLess(
            en_readme.index("https://cryptorebate.app/"),
            en_readme.index("https://xiaoyi.app/"),
            "README.en.md must prioritize https://cryptorebate.app/ over https://xiaoyi.app/",
        )

    def test_english_docs_canonical_cryptorebate_links(self):
        en_dir = ROOT / "docs" / "en"
        for md_path in sorted(en_dir.glob("*.md")):
            content = md_path.read_text(encoding="utf-8")
            self.assertNotIn("xiaoyi.app/en/rebate/", content, f"Legacy 301 English shell link in {md_path.name}")
            self.assertNotIn("xiaoyi.app/rebate/", content, f"Legacy xiaoyi.app/rebate/ link in {md_path.name}")
            self.assertNotIn("docs.asterdexcorp.com", content, f"Stale docs.asterdexcorp.com link in {md_path.name}")
            for leak in (*MIRRORS, "ouydl.org", "languageType=1"):
                self.assertNotIn(leak, content, f"China mirror / CN locale leak {leak!r} in docs/en/{md_path.name}")
            self.assertIsNone(
                re.search(r"https?://[^\s)\]]+/zh-cn/", content, re.IGNORECASE),
                f"External /zh-CN/ URL leak in docs/en/{md_path.name}",
            )
            if md_path.name == "lighter.md":
                self.assertIn("[Full Chinese guide](https://xiaoyi.club/exchanges/lighter/)", content)
            if md_path.name != "quant-start.md":
                self.assertIn("https://cryptorebate.app/", content, f"English doc {md_path.name} must link to canonical cryptorebate.app")


if __name__ == "__main__":
    unittest.main()
