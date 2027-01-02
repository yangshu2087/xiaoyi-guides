import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from tools.costs import binance
from tools.generate_binance_fees import (
    R1_BASE_REBATE_PERCENT,
    R2_CONDITIONAL_REBATE_PERCENT,
    dataset,
)
from tools.sync_datasets import (
    ALLOWED_C1_CHANNEL_ROW_FIELDS,
    ALLOWED_C1_CHANNEL_TOP_KEYS,
    ALLOWED_R1_ROW_FIELDS,
    ALLOWED_R1_TOP_KEYS,
    ALLOWED_R2_BINANCE_ROW_FIELDS,
    ALLOWED_R2_BINANCE_TOP_KEYS,
    ALLOWED_R2_CHANNEL_ROW_FIELDS,
    ALLOWED_R2_CHANNEL_TOP_KEYS,
    ALLOWED_R2_ELIGIBILITY_ROW_FIELDS,
    ALLOWED_R2_ELIGIBILITY_TOP_KEYS,
    ALLOWED_R2_SETTLEMENT_ROW_FIELDS,
    ALLOWED_R2_SETTLEMENT_TOP_KEYS,
    FAKE_MISSING_STRINGS,
    RESEARCH_FORBIDDEN_KEYS,
    STRIPPED_BINANCE_METADATA,
    STRIPPED_EXCHANGE_FIELDS,
    assert_clean_channel_source,
    assert_clean_csv_rows,
    assert_clean_json_rows,
    assert_clean_research_payload,
    assert_clean_research_text,
    assert_no_cjk,
    csv_cell,
    normalize_research_snapshot,
    sanitize_binance_snapshot,
    sanitize_channel_snapshot,
    sanitize_eligibility_snapshot,
    sanitize_settlement_snapshot,
)

RETIRED_OKX_CODE = "189" + "9951"


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
KAGGLE = ROOT / "datasets/kaggle"
RESEARCH = "research-fee-schedules-2026"
CHANNEL = "exchanges-fees-2026"
TIERS = "binance-fee-tiers-2026"
ELIGIBILITY = "rebate-eligibility-2026"
SETTLEMENT = "rebate-settlement-2026"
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
    "bsmkweb.cc",
    "gate.tv",
    "htx.com.ve",
    "htx.com.gt",
    "ouydl.org",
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
    RETIRED_OKX_CODE,
    "431284",
    "99297690",
    "ref=",
    "/join/",
    "/share/",
    "sharecode=",
    "invite_code=",
    "referral=",
    "vipcode=",
    "partner.bybit.com",
    "partner.bitget.",
    "kucoin.com/r/",
    "web3.binance.com/referral",
    "xiaoyi.club",
    "xiaoyi.app",
    "51taoli.com",
    "555bn",
    "palau",
    "帕劳",
    "多证件",
    "换证件",
    "overseas chinese",
    "海外华人",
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
        assert_clean_csv_rows(actual, str(path))
        for row, record in zip(rows, actual):
            self.assertEqual(list(row), columns)
            expected = {k: csv_cell(v) for k, v in row.items()}
            self.assertEqual(record, expected)

    def test_partner_setup(self):
        partners = {"bitget", "gate", "mexc", "kucoin", "htx"}
        rows = self.channel["exchanges"]
        self.assertEqual({r["id"] for r in rows if r["requiresPartnerSetup"]}, partners)
        for row in rows:
            self.assertIs(row["requiresPartnerSetup"], row["id"] in partners)
        mexc = next(r for r in rows if r["id"] == "mexc")
        self.assertEqual((mexc["personalSpotRebatePct"], mexc["personalFuturesRebatePct"]), (70, 70))
        self.assertEqual((mexc["netSpotTakerPct"], mexc["netFuturesTakerPct"]), (0.015, 0.006))
        self.assertEqual((mexc["initialRebatePct"], mexc["initialNetSpotTakerPct"], mexc["initialNetFuturesTakerPct"]), (20, 0.04, 0.016))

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
                expected_token = fees["token" + suffix]
                if suffix == "Symbol" and expected_token == "":
                    expected_token = None
                self.assertEqual(base["nativeToken" + suffix], expected_token)

    def test_research(self):
        rows = self.research["exchanges"]
        self.assertEqual(len(rows), 12)
        self.assertEqual(len(self.by_id), 12)
        self.assertEqual(self.research["schemaVersion"], "2.0")
        self.assertEqual(self.research["layer"], "research_fee_schedules")
        self.assertEqual(self.research["dataLayer"], "R1_official_base_fees")
        self.assertEqual(self.research["assumedRebatePct"], "0")
        self.assertIs(self.research["containsReferralData"], False)
        self.assertEqual(self.research["updatedAt"], "2026-12-16")
        self.assertEqual(self.research["license"], "MIT")
        self.assertTrue(self.research["methodology"])
        self.assert_csv_matches(DATA / f"{RESEARCH}.csv", RESEARCH_COLUMNS, rows)
        for ex_id in ("bybit", "hyperliquid", "backpack", "aster"):
            self.assertIsNone(self.by_id[ex_id]["nativeTokenSymbol"])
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
        assert_clean_research_payload(self.research, f"data/{RESEARCH}.json")
        for ext in ("csv", "json"):
            content = (DATA / f"{RESEARCH}.{ext}").read_text(encoding="utf-8")
            assert_clean_research_text(content, f"data/{RESEARCH}.{ext}")
            content_low = content.lower()
            self.assertNotIn("referral rebate", content_low)
            for term in ML_FORBIDDEN_DATA_TERMS:
                self.assertNotIn(term, content_low)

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
        self.assertEqual(self.channel["updatedAt"], "2027-01-02")
        self.assertEqual(self.channel["layer"], "channel_benefits")
        self.assertEqual(self.channel["researchLayerFile"], f"{RESEARCH}.json")
        assert_clean_channel_source(self.channel, f"data/{CHANNEL}.json")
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
                for name in (
                    f"{RESEARCH}.csv", f"{RESEARCH}.json",
                    f"{ELIGIBILITY}.csv", f"{ELIGIBILITY}.json",
                    f"{SETTLEMENT}.csv", f"{SETTLEMENT}.json",
                ):
                    self.assertEqual((folder / name).read_bytes(), (DATA / name).read_bytes())
                self.assertEqual(load_json(folder / f"{TIERS}.json"), tiers)
                self.assertEqual(load_json(folder / f"{CHANNEL}.json"), channel)
                self.assert_csv_matches(folder / f"{CHANNEL}.csv", ML_CHANNEL_COLUMNS, channel["exchanges"])
                with (folder / f"{TIERS}.csv").open(encoding="utf-8", newline="") as handle:
                    reader = csv.DictReader(handle)
                    self.assertEqual(reader.fieldnames, ML_BINANCE_COLUMNS)
                    actual_tiers = list(reader)
                expected_tiers = [
                    {k: csv_cell(v) for k, v in row.items()}
                    for row in tiers["rows"]
                ]
                self.assertEqual(actual_tiers, expected_tiers)
                for path in folder.rglob("*"):
                    if path.is_file():
                        content = path.read_bytes().lower()
                        for term in (*MIRRORS, "basetakerpercent", "nettakerpercent"):
                            self.assertNotIn(term.encode(), content, str(path))

    def test_ml_mirrors_sanitized_no_promotional_leaks(self):
        data_stems = (RESEARCH, CHANNEL, TIERS, ELIGIBILITY, SETTLEMENT)
        english_only_stems = (RESEARCH, TIERS, ELIGIBILITY, SETTLEMENT)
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
                    raw_text = csv_path.read_text(encoding="utf-8")
                    assert_clean_research_text(raw_text, str(csv_path.relative_to(ROOT)))
                    if csv_path.stem in english_only_stems:
                        assert_no_cjk(raw_text, str(csv_path.relative_to(ROOT)))
                    raw_low = raw_text.lower()
                    for term in ML_FORBIDDEN_DATA_TERMS:
                        self.assertNotIn(term, raw_low, f"{term!r} leaked into {csv_path}")

            for stem in data_stems:
                json_path = folder / f"{stem}.json"
                with self.subTest(file=str(json_path.relative_to(ROOT))):
                    payload = load_json(json_path)
                    assert_clean_research_payload(payload, str(json_path.relative_to(ROOT)))
                    for key in iter_json_keys(payload):
                        self.assertNotIn(key, ML_FORBIDDEN_KEYS)
                        key_low = key.lower()
                        for banned in ("xiaoyi", "signupurl", "referralcode"):
                            self.assertNotIn(banned, key_low)
                    raw_text = json_path.read_text(encoding="utf-8")
                    assert_clean_research_text(raw_text, str(json_path.relative_to(ROOT)))
                    if stem in english_only_stems:
                        assert_no_cjk(raw_text, str(json_path.relative_to(ROOT)))
                    raw_low = raw_text.lower()
                    for term in ML_FORBIDDEN_DATA_TERMS:
                        self.assertNotIn(term, raw_low, f"{term!r} leaked into {json_path}")

    def test_clean_csv_empty_cells_and_json_nulls_across_all_datasets(self):
        stems = (RESEARCH, CHANNEL, TIERS, ELIGIBILITY, SETTLEMENT)
        for folder in (DATA, KAGGLE, ROOT / "datasets/huggingface"):
            for stem in stems:
                json_path = folder / f"{stem}.json"
                csv_path = folder / f"{stem}.csv"
                with self.subTest(dataset=str(json_path.relative_to(ROOT))):
                    payload = load_json(json_path)
                    rows = payload["exchanges"] if "exchanges" in payload else payload["rows"]
                    assert_clean_json_rows(rows, str(json_path.relative_to(ROOT)))
                    with csv_path.open(encoding="utf-8", newline="") as handle:
                        csv_rows = list(csv.DictReader(handle))
                    assert_clean_csv_rows(csv_rows, str(csv_path.relative_to(ROOT)))
                    for row, csv_row in zip(rows, csv_rows):
                        for key, value in row.items():
                            if value is None:
                                self.assertEqual(csv_row[key], "", f"{csv_path} column {key} must be empty cell for JSON null")
                            else:
                                self.assertNotIn(csv_row[key].strip().lower(), FAKE_MISSING_STRINGS)

            # Spot-check numeric null -> empty cell while preserving real numeric 0 on Lighter.
            with (folder / f"{CHANNEL}.csv").open(encoding="utf-8", newline="") as handle:
                by_id = {row["id"]: row for row in csv.DictReader(handle)}
            self.assertEqual(by_id["binance"]["maxEligibleVolumeUsd"], "")
            self.assertEqual(by_id["binance"]["initialRebatePct"], "")
            self.assertEqual(by_id["binance"]["standardRegularOrderFeePct"], "")
            self.assertEqual(by_id["hyperliquid"]["maxEligibleVolumeUsd"], "25000000")
            self.assertEqual(by_id["bitget"]["initialRebatePct"], "20")
            self.assertEqual(by_id["lighter"]["standardRegularOrderFeePct"], "0")

            # Spot-check R1 JSON real null for venues without a native token symbol.
            r1 = load_json(folder / f"{RESEARCH}.json")
            r1_by_id = {row["exchangeId"]: row for row in r1["exchanges"]}
            self.assertIsNone(r1_by_id["bybit"]["nativeTokenSymbol"])
            self.assertIsNone(r1_by_id["okx"]["effectiveDate"])
            with (folder / f"{RESEARCH}.csv").open(encoding="utf-8", newline="") as handle:
                r1_csv = {row["exchangeId"]: row for row in csv.DictReader(handle)}
            self.assertEqual(r1_csv["bybit"]["nativeTokenSymbol"], "")
            self.assertEqual(r1_csv["okx"]["effectiveDate"], "")

    def test_sanitization_and_data_type_guards_reject_leaks(self):
        leaks = [
            "XIAOYI50", "XIAOYI33", "XIAOYI60", "XIAOYI20", "XIAOYIYI", "XIAOYICLUB",
            "mexc-xiaoyi", RETIRED_OKX_CODE, "J6l2R5", "431284", "XIAOYI",
            "https://www.bsmkweb.net/join?ref=XIAOYI50",
            "https://www.gatesites.net/share/xiaoyi",
            "https://www.gatesites.net/zh/share/xiaoyi",
            "https://www.htx.org.pl/invite/zh-cn/1h?invite_code=xiaoyi",
            "https://gate.tv/share/foo",
            "https://htx.com.ve/foo",
            "https://partner.bybit.com/b/TEST",
            "https://affiliates.bitget.site/zh-CN",
            "https://www.binance.com/en/register",
            "https://xiaoyi.club/exchanges/binance/",
            "https://cryptorebate.app/exchanges/binance/",
            "partnerPrograms", "helperRebatePct", "开小号", "邀小号", "multi-ID KYC",
            "Palau ID KYC", "帕劳身份证", "换证件多号", "agent UID 000001", "client UID 00000002",
            "使用邀请码XIAOYI注册", "代理UID000001", f"老户节点{RETIRED_OKX_CODE}", "邀请码431284", "旧码555BN",
        ]
        for sample in leaks:
            with self.subTest(leak=sample), self.assertRaises(ValueError):
                assert_clean_research_text(sample, "leak-test")

        # Verify sanitize_channel_snapshot also rejects CJK-adjacent leaks embedded in Chinese fields.
        for injected in ("使用邀请码XIAOYI注册", "代理UID000001", f"老户节点{RETIRED_OKX_CODE}", "邀请码431284"):
            tampered = json.loads(json.dumps(self.channel))
            tampered["exchanges"][0]["listedBenefitZh"] = injected
            with self.subTest(injected=injected), self.assertRaises(ValueError):
                sanitize_channel_snapshot(tampered)

    def test_numeric_identifiers_are_rejected_without_echoing_them(self):
        for value in ("000001", "0000002", "00000003", "UID: 25000000", "group_id=00000004"):
            with self.assertRaisesRegex(ValueError, "compliance_private_uid") as error:
                assert_clean_research_text(value, "example")
            self.assertNotIn(value.split()[-1], str(error.exception))
        assert_clean_research_text("25000000,100000000", "volume caps")

    def test_explicit_field_whitelisting_strips_partner_and_unknown_fields(self):
        tampered_r1 = json.loads(json.dumps(self.research))
        tampered_r1["partnerPrograms"] = [{"exchange": "mexc", "rate": 70}]
        tampered_r1["exchanges"][0]["partnerPrograms"] = {"rate": 70}
        tampered_r1["exchanges"][0]["helperRebatePct"] = 40
        clean_r1 = normalize_research_snapshot(tampered_r1)
        self.assertTrue(set(clean_r1.keys()).issubset(ALLOWED_R1_TOP_KEYS))
        self.assertEqual(tuple(clean_r1["exchanges"][0].keys()), ALLOWED_R1_ROW_FIELDS)
        self.assertNotIn("partnerPrograms", clean_r1)

        tampered_ch = json.loads(json.dumps(self.channel))
        tampered_ch["partnerPrograms"] = [{"id": "binance", "helper": "40%+"}]
        tampered_ch["exchanges"][0]["partnerPrograms"] = {"helper": "40%+"}
        tampered_ch["exchanges"][0]["commercialPromoNote"] = "internal only"
        clean_ch = sanitize_channel_snapshot(tampered_ch)
        self.assertTrue(set(clean_ch.keys()).issubset(ALLOWED_R2_CHANNEL_TOP_KEYS))
        self.assertEqual(tuple(clean_ch["exchanges"][0].keys()), ALLOWED_R2_CHANNEL_ROW_FIELDS)
        self.assertNotIn("partnerPrograms", clean_ch)
        self.assertNotIn("commercialPromoNote", clean_ch["exchanges"][0])

        tampered_tiers = json.loads(json.dumps(dataset()))
        tampered_tiers["partnerPrograms"] = {"binance": "40%+"}
        tampered_tiers["rows"][0]["helperRebatePct"] = "40"
        clean_tiers = sanitize_binance_snapshot(tampered_tiers)
        self.assertTrue(set(clean_tiers.keys()).issubset(ALLOWED_R2_BINANCE_TOP_KEYS))
        self.assertEqual(tuple(clean_tiers["rows"][0].keys()), ALLOWED_R2_BINANCE_ROW_FIELDS)
        self.assertNotIn("partnerPrograms", clean_tiers)
        self.assertNotIn("helperRebatePct", clean_tiers["rows"][0])

        missing_col = json.loads(json.dumps(self.channel))
        del missing_col["exchanges"][0]["spotTakerPct"]
        with self.assertRaisesRegex(ValueError, "missing required column"):
            sanitize_channel_snapshot(missing_col)

        elig = load_json(DATA / f"{ELIGIBILITY}.json")
        tampered_elig = json.loads(json.dumps(elig))
        tampered_elig["partnerPrograms"] = [{"id": "mexc", "rate": 70}]
        tampered_elig["exchanges"][0]["referralCode"] = "XIAOYI50"
        clean_elig = sanitize_eligibility_snapshot(tampered_elig)
        self.assertTrue(set(clean_elig.keys()).issubset(ALLOWED_R2_ELIGIBILITY_TOP_KEYS))
        self.assertEqual(tuple(clean_elig["exchanges"][0].keys()), ALLOWED_R2_ELIGIBILITY_ROW_FIELDS)
        self.assertNotIn("partnerPrograms", clean_elig)
        self.assertNotIn("referralCode", clean_elig["exchanges"][0])

        tampered_elig_cjk = json.loads(json.dumps(elig))
        tampered_elig_cjk["exchanges"][0]["notes"] = "中文泄漏测试"
        with self.assertRaisesRegex(ValueError, "CJK"):
            sanitize_eligibility_snapshot(tampered_elig_cjk)

        sett = load_json(DATA / f"{SETTLEMENT}.json")
        tampered_sett = json.loads(json.dumps(sett))
        tampered_sett["partnerPrograms"] = [{"id": "binance", "helper": "40%+"}]
        tampered_sett["exchanges"][0]["signupUrl"] = "https://www.binance.com/en/join?ref=XIAOYI50"
        clean_sett = sanitize_settlement_snapshot(tampered_sett)
        self.assertTrue(set(clean_sett.keys()).issubset(ALLOWED_R2_SETTLEMENT_TOP_KEYS))
        self.assertEqual(tuple(clean_sett["exchanges"][0].keys()), ALLOWED_R2_SETTLEMENT_ROW_FIELDS)
        self.assertNotIn("partnerPrograms", clean_sett)
        self.assertNotIn("signupUrl", clean_sett["exchanges"][0])

        tampered_sett_cjk = json.loads(json.dumps(sett))
        tampered_sett_cjk["exchanges"][0]["notes"] = "每小时结算"
        with self.assertRaisesRegex(ValueError, "CJK"):
            sanitize_settlement_snapshot(tampered_sett_cjk)

        # Negative guards: J6l2R5, arbitrary URLs in notes/changelogNote, hyphenated referral-rebate in R1,
        # Kana/Hangul in English research files, C1 partnerPrograms injection, and non-scalar CSV cells.
        tampered_elig_code = json.loads(json.dumps(elig))
        tampered_elig_code["exchanges"][0]["notes"] = "Legacy code J6l2R5 test"
        with self.assertRaisesRegex(ValueError, "j6l2r5"):
            sanitize_eligibility_snapshot(tampered_elig_code)

        tampered_sett_url = json.loads(json.dumps(sett))
        tampered_sett_url["exchanges"][0]["notes"] = "Check https://example.org/promo?affiliate_id=abc"
        with self.assertRaisesRegex(ValueError, "must not contain URLs"):
            sanitize_settlement_snapshot(tampered_sett_url)

        tampered_r1_rebate = json.loads(json.dumps(self.research))
        tampered_r1_rebate["exchanges"][0]["changelogNote"] = "20% referral-rebate for manual trades."
        with self.assertRaisesRegex(ValueError, "referral-rebate"):
            normalize_research_snapshot(tampered_r1_rebate)

        tampered_r1_url = json.loads(json.dumps(self.research))
        tampered_r1_url["exchanges"][0]["changelogNote"] = "See https://example.org/promo"
        with self.assertRaisesRegex(ValueError, "must not contain URLs"):
            normalize_research_snapshot(tampered_r1_url)

        for non_latin in ("手数料還元", "カタカナ", "수수료 환급"):
            with self.subTest(non_latin=non_latin), self.assertRaises(ValueError):
                assert_no_cjk(non_latin, "kana-hangul-test")

        tampered_c1 = json.loads(json.dumps(self.channel))
        tampered_c1["partnerPrograms"] = [{"id": "mexc", "rate": 70}]
        with self.assertRaisesRegex(ValueError, "non-whitelisted top-level keys"):
            assert_clean_channel_source(tampered_c1, "c1-top-test")

        tampered_c1_row = json.loads(json.dumps(self.channel))
        tampered_c1_row["exchanges"][0]["partnerPrograms"] = {"rate": 70}
        with self.assertRaisesRegex(ValueError, "non-whitelisted fields"):
            assert_clean_channel_source(tampered_c1_row, "c1-row-test")

        for bad_cell in ({"a": 1}, ["x"]):
            with self.subTest(bad_cell=bad_cell), self.assertRaisesRegex(ValueError, "must be a scalar"):
                csv_cell(bad_cell)

    def test_eligibility_and_settlement_datasets(self):
        elig = load_json(DATA / f"{ELIGIBILITY}.json")
        sett = load_json(DATA / f"{SETTLEMENT}.json")
        self.assertEqual(elig["layer"], "rebate_eligibility_rules")
        self.assertEqual(elig["dataLayer"], "R2_conditional_simulation")
        self.assertIs(elig["containsReferralData"], False)
        self.assertEqual(sett["layer"], "rebate_settlement_schedules")
        self.assertEqual(sett["dataLayer"], "R2_conditional_simulation")
        self.assertIs(sett["containsReferralData"], False)

        self.assert_csv_matches(DATA / f"{ELIGIBILITY}.csv", list(ALLOWED_R2_ELIGIBILITY_ROW_FIELDS), elig["exchanges"])
        self.assert_csv_matches(DATA / f"{SETTLEMENT}.csv", list(ALLOWED_R2_SETTLEMENT_ROW_FIELDS), sett["exchanges"])

        elig_by = {row["id"]: row for row in elig["exchanges"]}
        sett_by = {row["id"]: row for row in sett["exchanges"]}
        self.assertEqual(elig_by.keys(), self.by_id.keys())
        self.assertEqual(sett_by.keys(), self.by_id.keys())

        # Key V4.4 VIP cutoffs & API execution split assertions
        self.assertEqual(elig_by["binance"]["vipCutoff"], 3)
        self.assertEqual(elig_by["okx"]["vipCutoff"], 7)
        self.assertEqual(elig_by["gate"]["vipCutoff"], 11)
        self.assertIsNone(elig_by["gate"]["apiSpotEligible"])
        self.assertIsNone(elig_by["gate"]["apiFuturesEligible"])
        self.assertEqual(elig_by["kucoin"]["vipCutoff"], 5)
        for ex_id in ("bybit", "bitget", "mexc", "htx", "hyperliquid", "backpack", "aster", "lighter"):
            self.assertIsNone(elig_by[ex_id]["vipCutoff"])
        self.assertIs(elig_by["mexc"]["apiSpotEligible"], False)
        self.assertIs(elig_by["mexc"]["apiFuturesEligible"], False)
        self.assertIs(elig_by["mexc"]["manualEligible"], True)
        self.assertIsNone(elig_by["kucoin"]["apiSpotEligible"])
        self.assertIsNone(elig_by["kucoin"]["apiFuturesEligible"])

        # Key V4.4 UTC+8 settlement schedule assertions (unknowns strictly None / empty CSV cell)
        self.assertEqual(sett_by["binance"]["settlementScheduleUtc8"], "Every 1-3 hours")
        self.assertEqual(sett_by["okx"]["settlementScheduleUtc8"], "Channel estimate: hourly")
        self.assertEqual(sett_by["bybit"]["settlementScheduleUtc8"], "Monday afternoons")
        self.assertIsNone(sett_by["bitget"]["settlementScheduleUtc8"])
        self.assertIn("No fixed payout hour", sett_by["bitget"]["notes"])
        for venue in ("binance", "okx", "bitget", "hyperliquid"):
            self.assertIsNone(elig_by[venue]["apiSpotEligible"])
            self.assertIsNone(elig_by[venue]["apiFuturesEligible"])
        self.assertIsNone(sett_by["gate"]["settlementScheduleUtc8"])
        self.assertIn("not payout times", sett_by["gate"]["notes"])
        self.assertEqual(sett_by["hyperliquid"]["settlementScheduleUtc8"], "At execution")
        for ex_id in ("mexc", "kucoin", "htx", "backpack"):
            self.assertIsNone(sett_by[ex_id]["settlementScheduleUtc8"])
            self.assertIsNone(sett_by[ex_id]["notes"])

        # Zero CJK and zero leaks across data/, kaggle/, and huggingface/
        for folder in (DATA, KAGGLE, ROOT / "datasets/huggingface"):
            for stem in (ELIGIBILITY, SETTLEMENT):
                for ext in ("json", "csv"):
                    text = (folder / f"{stem}.{ext}").read_text(encoding="utf-8")
                    assert_clean_research_text(text, f"{folder.name}/{stem}.{ext}")
                    assert_no_cjk(text, f"{folder.name}/{stem}.{ext}")

        # Verify parity against rebate-sites neutral English dist outputs when present locally
        upstream_dir = ROOT.parent / "rebate-sites/dist/cryptorebate-app/data"
        if (upstream_dir / "rebate-eligibility.json").exists():
            up_elig = load_json(upstream_dir / "rebate-eligibility.json")
            self.assertEqual(elig["updatedAt"], up_elig["updatedAt"])
            self.assertEqual(elig["exchanges"], up_elig["exchanges"])
        if (upstream_dir / "rebate-settlement.json").exists():
            up_sett = load_json(upstream_dir / "rebate-settlement.json")
            self.assertEqual(sett["updatedAt"], up_sett["updatedAt"])
            self.assertEqual(sett["exchanges"], up_sett["exchanges"])

    def test_retired_okx_code_purged_outside_sanitization_guard(self):
        guard_rel = Path("tools/sync_datasets.py")
        for path in sorted(ROOT.rglob("*")):
            if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            rel = path.relative_to(ROOT)
            if rel == guard_rel:
                self.assertIn(RETIRED_OKX_CODE, path.read_text(encoding="utf-8"))
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertNotIn(RETIRED_OKX_CODE, text, f"Retired OKX code leaked in {rel}")

        for fake in ("null", "NULL", "None", "N/A", "undefined"):
            with self.subTest(fake_csv=fake), self.assertRaises(ValueError):
                assert_clean_csv_rows([{"maxEligibleVolumeUsd": fake}], "csv-test")
            with self.subTest(fake_json=fake), self.assertRaises(ValueError):
                assert_clean_json_rows([{"effectiveDate": fake}], "json-test")

        with self.assertRaises(ValueError):
            assert_clean_json_rows([{"nativeTokenSymbol": ""}], "json-empty-test")

        for folder in (KAGGLE, ROOT / "datasets/huggingface"):
            readme_path = folder / "README.md"
            with self.subTest(file=str(readme_path.relative_to(ROOT))):
                readme_text = readme_path.read_text(encoding="utf-8")
                self.assertIn("https://cryptorebate.app/", readme_text)
                self.assertIn("tierRebatePct", readme_text)
                self.assertIn("tools/costs.py binance --vip 2", readme_text)
                readme_low = readme_text.lower()
                for term in (*MIRRORS, "xiaoyi20rebatepct", "xiaoyi50", "xiaoyi20", "555bn", "ref=",
                             "/join/", "/share/", "sharecode=", "invite_code=", "referral=",
                             "xiaoyi.app/rebate/", "xiaoyi.club"):
                    self.assertNotIn(term, readme_low, f"{term!r} leaked into {readme_path}")

        metadata_text = (KAGGLE / "dataset-metadata.json").read_text(encoding="utf-8")
        self.assertIn("https://cryptorebate.app/", metadata_text)
        self.assertIn("tierRebatePct", metadata_text)
        metadata_low = metadata_text.lower()
        for term in (*MIRRORS, "xiaoyi20rebatepct", "referralcode", "signupurl", "signuppaused",
                     "xiaoyi50", "xiaoyi20", "555bn", "ref=", "/join/", "/share/", "xiaoyi.app/rebate/",
                     "xiaoyi.club"):
            self.assertNotIn(term, metadata_low, f"{term!r} leaked into dataset-metadata.json")

    def test_mirror_checksums(self):
        for folder in (KAGGLE, ROOT / "datasets/huggingface"):
            rows = (folder / "SHA256SUMS.txt").read_text().splitlines()
            expected = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
                        for p in folder.glob("*-2026.*") if p.suffix in (".csv", ".json")]
            self.assertEqual(len(expected), 10)
            self.assertCountEqual(rows, expected)

    def test_kaggle_metadata(self):
        metadata = load_json(KAGGLE / "dataset-metadata.json")
        self.assertEqual(metadata["licenses"], [{"name": "MIT"}])
        resources = metadata["resources"]
        self.assertCountEqual(
            [r["path"] for r in resources],
            [f"{name}.csv" for name in (RESEARCH, CHANNEL, TIERS, ELIGIBILITY, SETTLEMENT)],
        )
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
            "gate": ("XIAOYIYI", "https://www.gatesites.net/share/xiaoyi", "50%/70%"),
            "mexc": ("mexc-xiaoyi", "https://www.mexc.com/zh-MY/acquisition/custom-sign-up?shareCode=mexc-xiaoyi", "20% → 70%"),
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
            ("docs/zh-CN/gate.md", "https://www.gatesites.net/share/xiaoyi", "gate.tv/share/xiaoyi"),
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
        self.assertEqual(mexc_pub["displayedRate"], "20% → 70%")
        for venue, field, url in [("binance", "web3Wallet", "https://web3.binance.com/referral?ref=XIAOYI50"),
                                  ("okx", "okxDex", "https://web3.okx.com/join/XIAOYIYI")]:
            self.assertEqual(next(r for r in public_data["exchanges"] if r["id"] == venue)[field]["registrationURL"], url)
            for doc in ("README.md", "README.en.md"):
                self.assertIn(url, (ROOT / doc).read_text(encoding="utf-8"))
        self.assertIn("20%", mexc_pub["rateMeaning"])
        self.assertIn("20%", mexc_pub["catalogNote"])
        self.assertIn("现货 API", mexc_pub["rateMeaning"])
        self.assertIn("合约 API", mexc_pub["rateMeaning"])

        zh_mexc = (ROOT / "docs/zh-CN/mexc.md").read_text(encoding="utf-8")
        en_mexc = (ROOT / "docs/en/mexc.md").read_text(encoding="utf-8")
        self.assertIn("20%", zh_mexc)
        self.assertIn("现货 API 无返佣", zh_mexc)
        self.assertIn("合约 API 无返佣", zh_mexc)
        self.assertIn("20%", en_mexc)
        self.assertIn("Spot API excluded", en_mexc)
        self.assertIn("Futures API excluded", en_mexc)

        badges_readme = (ROOT / "badges/README.md").read_text(encoding="utf-8")
        self.assertIn("MEXC Futures Net · 0.016% initial · 0.006% after adjustment", badges_readme)
        self.assertNotIn("0.012% (-70%)", badges_readme)
        self.assertIn("HTX Futures Net · ≥0.024% (-60%)", badges_readme)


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

    def test_binance_r1_base_vs_r2_conditional_simulation_layers(self):
        snapshot = dataset()
        layers = snapshot["dataLayers"]
        self.assertEqual(layers["r1"]["layer"], "R1_official_base_fees")
        self.assertEqual(layers["r1"]["assumedRebatePct"], R1_BASE_REBATE_PERCENT)
        self.assertEqual(layers["r1"]["assumedRebatePct"], "0")
        self.assertEqual(layers["r2"]["layer"], "R2_conditional_simulation")
        self.assertEqual(layers["r2"]["assumedRebatePct"], R2_CONDITIONAL_REBATE_PERCENT)
        self.assertEqual(layers["r2"]["assumedRebatePct"], "20")
        self.assertEqual(layers["r2"]["referralVipCutoff"], 3)
        self.assertIn("xiaoyi20RebatePct", layers["r2"]["columns"])

        # R1 columns match default 0% neutral binance() calculations; R2 matches explicit 20% simulation.
        for row in snapshot["rows"]:
            vip, market = row["vipLevel"], row["market"]
            r1_plain = binance(vip, market)
            r1_bnb = binance(vip, market, bnb=True)
            r2_plain = binance(vip, market, rebate_percent="20")
            r2_bnb = binance(vip, market, bnb=True, rebate_percent="20")
            self.assertEqual((row["baseMakerPct"], row["baseTakerPct"]),
                             (r1_plain["netMakerPercent"], r1_plain["netTakerPercent"]))
            self.assertEqual((row["bnbMakerPct"], row["bnbTakerPct"]),
                             (r1_bnb["netMakerPercent"], r1_bnb["netTakerPercent"]))
            self.assertEqual((row["netNoBnbMakerPct"], row["netNoBnbTakerPct"]),
                             (r2_plain["netMakerPercent"], r2_plain["netTakerPercent"]))
            self.assertEqual((row["netBnbRebateMakerPct"], row["netBnbRebateTakerPct"]),
                             (r2_bnb["netMakerPercent"], r2_bnb["netTakerPercent"]))

        # Neutral 0% simulation triggers zero VIP 3 cliffs across all 30 rows.
        neutral = dataset(r2_rebate_percent="0")
        self.assertEqual(neutral["dataLayers"]["r2"]["assumedRebatePct"], "0")
        self.assertFalse(any(row["rebateCliffWarning"] for row in neutral["rows"]))

        # Extreme 100% simulation formats zero net taker cleanly as 0.0000% (not 000000%) with null relative delta.
        full_rebate = dataset(r2_rebate_percent="100")
        self.assertEqual(full_rebate["cliffSummary"]["usdt_m_futures"]["vip2"]["netTaker"], "0.0000%")
        self.assertIsNone(full_rebate["cliffSummary"]["usdt_m_futures"]["vip3"]["vsVip2"])

        # Sanitized ML mirrors rename xiaoyi20RebatePct -> tierRebatePct in both rows and metadata.
        sanitized = sanitize_binance_snapshot(snapshot)
        self.assertIn("tierRebatePct", sanitized["dataLayers"]["r2"]["columns"])
        self.assertNotIn("xiaoyi20RebatePct", sanitized["dataLayers"]["r2"]["columns"])
        for folder in (KAGGLE, ROOT / "datasets/huggingface"):
            ml_tiers = load_json(folder / f"{TIERS}.json")
            self.assertEqual(ml_tiers["dataLayers"]["r1"]["assumedRebatePct"], "0")
            self.assertEqual(ml_tiers["dataLayers"]["r2"]["assumedRebatePct"], "20")
            self.assertIn("tierRebatePct", ml_tiers["dataLayers"]["r2"]["columns"])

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
        self.assertEqual(snapshot["web3WalletReferralCode"], "XIAOYI50")
        self.assertEqual(snapshot["web3WalletReferralUrl"], "https://web3.binance.com/referral?ref=XIAOYI50")
        self.assertEqual(snapshot["web3WalletDiscountPct"], "30")
        self.assertIn("Do not use 555BN from older posts", snapshot["brandDisambiguation"])
        self.assertIn("Spot and Futures at VIP 3+", snapshot["brandDisambiguation"])
        self.assertIn("1-3 hours UTC+8", snapshot["brandDisambiguation"])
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
                    "XIAOYI50", "XIAOYI20", "https://web3.binance.com/referral?ref=XIAOYI50", "EEA", "Binance Japan",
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
                    guide = f"https://{host}/guides/{slug}/"
                    if lang == "en" and slug == "binance-china-mirror-subaccount-api-guide":
                        self.assertNotIn(guide, content)
                        self.assertIn(f"https://{host}/research/quant-api-fees/", content)
                    else:
                        self.assertIn(guide, content)
                for tool in ("old-account-checker", "rebate-truth-checker", "fee-calculator"):
                    self.assertIn(f"https://{host}/tools/{tool}/", content)
                for forbidden in (
                    "ref=555BN", 'data-copy="555BN"', "&lt;", "&gt;", "xiaoyi.app/rebate/",
                    "web3.binance.com/referral?ref=XIAOYI)", "`XIAOYI`",
                    "注销", "Account deletion", "account closure", "f02c2640a1cd44e58de68e4a49d599f6",
                ):
                    self.assertNotIn(forbidden, content)

    def test_binance_readme_links(self):
        for filename in ("README.md", "README.en.md"):
            with self.subTest(filename=filename):
                content = (ROOT / filename).read_text(encoding="utf-8")
                for fragment in (
                    "data/binance-fee-tiers-2026.csv", "data/binance-fee-tiers-2026.json",
                    "tools/costs.py binance --vip 2", "tools/costs.py binance --vip 3",
                    "https://web3.binance.com/referral?ref=XIAOYI50", "XIAOYI50", "XIAOYI20",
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
