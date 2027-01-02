"""Build sanitized ML distribution packages (Kaggle & Hugging Face) from public snapshots."""

import csv
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REBATE_SITES_EN_DATA = ROOT.parent / "rebate-sites/dist/cryptorebate-app/data"

# Public output schemas. Row order also defines the distribution CSV headers.
ALLOWED_R1_TOP_KEYS = (
    "schemaVersion", "layer", "dataLayer", "assumedRebatePct", "containsReferralData",
    "updatedAt", "license", "methodology", "exchanges",
)
ALLOWED_R1_ROW_FIELDS = (
    "exchangeId", "exchangeName", "tier", "venueType", "feeTierLabel",
    "spotMakerPct", "spotTakerPct", "futuresMakerPct", "futuresTakerPct",
    "nativeTokenSymbol", "nativeTokenSpotDiscountPct", "nativeTokenFuturesDiscountPct",
    "officialFeeScheduleUrl", "officialFuturesFeeUrl", "effectiveDate", "reviewedAt", "changelogNote",
)
ALLOWED_R2_CHANNEL_TOP_KEYS = (
    "updatedAt", "layer", "dataLayer", "containsReferralData", "researchLayerFile",
    "simulationNote", "exchanges",
)
ALLOWED_R2_CHANNEL_ROW_FIELDS = (
    "id", "name", "nameZh", "tier", "listedBenefitEn", "listedBenefitZh",
    "personalSpotRebatePct", "personalFuturesRebatePct", "requiresPartnerSetup", "maxEligibleVolumeUsd",
    "spotMakerPct", "spotTakerPct", "netSpotTakerPct", "futuresMakerPct", "futuresTakerPct",
    "netFuturesTakerPct", "checkedAt", "exchangeId", "officialFeeScheduleUrl", "feeTierLabel",
    "initialRebatePct", "initialNetSpotTakerPct", "initialNetFuturesTakerPct", "standardRegularOrderFeePct",
)
ALLOWED_R2_BINANCE_TOP_KEYS = (
    "updatedAt", "exchange", "feeScheduleEffectiveDate", "dataLayers", "referralVipCutoff",
    "cliffSummary", "officialSources", "rows", "containsReferralData",
)
ALLOWED_R2_BINANCE_ROW_FIELDS = (
    "vipLevel", "tierLabel", "market", "bnbDiscountPct", "referralEligible", "tierRebatePct",
    "baseMakerPct", "baseTakerPct", "bnbMakerPct", "bnbTakerPct",
    "netNoBnbMakerPct", "netNoBnbTakerPct", "netBnbRebateMakerPct", "netBnbRebateTakerPct",
    "vsVip2NetTakerDeltaPct", "rebateCliffWarning",
)
ALLOWED_R2_ELIGIBILITY_TOP_KEYS = (
    "updatedAt", "layer", "dataLayer", "containsReferralData", "researchLayerFile",
    "methodology", "exchanges",
)
ALLOWED_R2_ELIGIBILITY_ROW_FIELDS = (
    "id", "vipCutoff", "apiSpotEligible", "apiFuturesEligible", "manualEligible",
    "evidenceTier", "notes",
)
ALLOWED_R2_SETTLEMENT_TOP_KEYS = (
    "updatedAt", "layer", "dataLayer", "containsReferralData", "researchLayerFile",
    "methodology", "exchanges",
)
ALLOWED_R2_SETTLEMENT_ROW_FIELDS = (
    "id", "settlementScheduleUtc8", "evidenceTier", "notes",
)
ALLOWED_C1_CHANNEL_TOP_KEYS = (
    "updatedAt", "layer", "researchLayerFile", "exchanges",
)
ALLOWED_C1_CHANNEL_ROW_FIELDS = (
    "id", "name", "nameZh", "tier", "referralCode", "signupUrl", "signupUrlGlobal",
    "listedBenefitEn", "listedBenefitZh", "personalSpotRebatePct", "personalFuturesRebatePct",
    "requiresPartnerSetup", "maxEligibleVolumeUsd", "spotMakerPct", "spotTakerPct", "netSpotTakerPct",
    "futuresMakerPct", "futuresTakerPct", "netFuturesTakerPct", "checkedAt", "exchangeId",
    "officialFeeScheduleUrl", "signupPaused", "feeTierLabel", "initialRebatePct",
    "initialNetSpotTakerPct", "initialNetFuturesTakerPct", "standardRegularOrderFeePct",
)

CJK_PATTERN = re.compile(r"[\u3000-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af\uf900-\ufaff\uff00-\uffef]")
URL_PATTERN = re.compile(r"https?://", re.IGNORECASE)
R1_REFERRAL_REBATE_PATTERN = re.compile(r"referral[\s-]*rebate", re.IGNORECASE)

STRIPPED_EXCHANGE_FIELDS = (
    "referralCode",
    "signupUrl",
    "signupUrlGlobal",
    "signupPaused",
)

STRIPPED_BINANCE_METADATA = (
    "officialReferralCode",
    "legacyOfficialReferralCode",
    "officialSignupUrlChina",
    "officialSignupUrlGlobal",
    "web3WalletReferralCode",
    "web3WalletReferralUrl",
    "web3WalletDiscountPct",
    "brandDisambiguation",
)

FAKE_MISSING_STRINGS = frozenset({"null", "none", "n/a", "na", "undefined", "nan"})

RESEARCH_FORBIDDEN_KEYS = frozenset({
    *STRIPPED_EXCHANGE_FIELDS,
    *STRIPPED_BINANCE_METADATA,
    "xiaoyi20RebatePct",
    "partnerPrograms",
    "helperRebatePct",
})

# Strict zero-code / zero-commercial-link / zero-mirror / zero-compliance-leak patterns
# enforced across every R1/R2 research dataset file (JSON and CSV).
RESEARCH_FORBIDDEN_PATTERNS = (
    # Referral codes & legacy group/code IDs
    ("referral_code_xiaoyi50", re.compile(r"xiaoyi50", re.IGNORECASE)),
    ("referral_code_xiaoyi33", re.compile(r"xiaoyi33", re.IGNORECASE)),
    ("referral_code_xiaoyi60", re.compile(r"xiaoyi60", re.IGNORECASE)),
    ("referral_code_xiaoyi20", re.compile(r"xiaoyi20", re.IGNORECASE)),
    ("referral_code_xiaoyiyi", re.compile(r"xiaoyiyi", re.IGNORECASE)),
    ("referral_code_xiaoyiclub", re.compile(r"xiaoyiclub", re.IGNORECASE)),
    ("referral_code_mexc_xiaoyi", re.compile(r"mexc-xiaoyi", re.IGNORECASE)),
    ("referral_code_1899951", re.compile(r"(?<![0-9])1899951(?![0-9])")),
    ("referral_code_j6l2r5", re.compile(r"(?<![A-Za-z0-9])j6l2r5(?![A-Za-z0-9])", re.IGNORECASE)),
    ("referral_code_431284", re.compile(r"(?<![0-9])431284(?![0-9])")),
    ("referral_code_555bn", re.compile(r"(?<![A-Za-z0-9])555bn(?![A-Za-z0-9])", re.IGNORECASE)),
    ("referral_code_99297690", re.compile(r"(?<![0-9])99297690(?![0-9])")),
    ("referral_code_xiaoyi", re.compile(r"(?<![A-Za-z0-9])xiaoyi(?![A-Za-z0-9])", re.IGNORECASE)),
    # Commercial signup/affiliate URL fragments & commercial portals
    ("commercial_ref_param", re.compile(r"ref=", re.IGNORECASE)),
    ("commercial_join_path", re.compile(r"/join/", re.IGNORECASE)),
    ("commercial_share_path", re.compile(r"/share/", re.IGNORECASE)),
    ("commercial_sharecode", re.compile(r"sharecode=", re.IGNORECASE)),
    ("commercial_invite_code", re.compile(r"invite_code=", re.IGNORECASE)),
    ("commercial_referral_param", re.compile(r"referral=", re.IGNORECASE)),
    ("commercial_vipcode", re.compile(r"vipcode=", re.IGNORECASE)),
    ("commercial_partner_fields", re.compile(r"partnerPrograms|helperRebatePct", re.IGNORECASE)),
    ("commercial_partner_bybit", re.compile(r"partner\.bybit\.com", re.IGNORECASE)),
    ("commercial_partner_bitget", re.compile(r"partner\.bitget\.", re.IGNORECASE)),
    ("commercial_affiliates_bitget", re.compile(r"affiliates\.bitget\.site", re.IGNORECASE)),
    ("commercial_kucoin_r", re.compile(r"kucoin\.com/r/", re.IGNORECASE)),
    ("commercial_binance_register", re.compile(r"binance\.com/en/register", re.IGNORECASE)),
    ("commercial_binance_web3_ref", re.compile(r"web3\.binance\.com/referral", re.IGNORECASE)),
    ("commercial_xiaoyi_club", re.compile(r"xiaoyi\.club", re.IGNORECASE)),
    ("commercial_xiaoyi_app", re.compile(r"xiaoyi\.app", re.IGNORECASE)),
    ("commercial_cryptorebate", re.compile(r"cryptorebate\.app", re.IGNORECASE)),
    ("commercial_51taoli", re.compile(r"51taoli\.com", re.IGNORECASE)),
    # Mainland China mirror domains (active & retired)
    ("mirror_bsmkweb", re.compile(r"bsmkweb\.(?:net|cc)", re.IGNORECASE)),
    ("mirror_gatesites", re.compile(r"gatesites\.net", re.IGNORECASE)),
    ("mirror_gate_tv", re.compile(r"gate\.tv", re.IGNORECASE)),
    ("mirror_htx_org_pl", re.compile(r"htx\.org\.pl", re.IGNORECASE)),
    ("mirror_htx_legacy", re.compile(r"htx\.com\.(?:ve|gt)", re.IGNORECASE)),
    ("mirror_ouydl", re.compile(r"ouydl\.org", re.IGNORECASE)),
    # Compliance firewall: multi-ID, Palau/overseas Chinese KYC, private/agent UIDs & legacy group IDs
    ("compliance_palau", re.compile(r"palau|帕劳", re.IGNORECASE)),
    ("compliance_multi_id", re.compile(r"多证件|换证件|overseas\s+chinese|海外华人", re.IGNORECASE)),
    ("compliance_alt_account", re.compile(r"开小号|邀小号")),
    ("compliance_multi_kyc", re.compile(r"multi[-_\s]?(?:id|account)s?(?![a-z])", re.IGNORECASE)),
    # Reject numeric identifiers without embedding private samples in source.
    # The only large integer amounts in these research exports are USD volume caps.
    ("compliance_private_uid", re.compile(
        r"(?:uid|group[_ -]?id)[\s:=#-]*[0-9]+|(?<![a-zA-Z0-9.])(?!(?:25000000|100000000)\b)[0-9]{6,}(?![a-zA-Z0-9])",
        re.IGNORECASE,
    )),
)


def csv_cell(value):
    """Serialize a JSON scalar for CSV: None -> empty cell, bool -> lowercase, never fake 'null' or containers."""
    if isinstance(value, (dict, list)):
        raise ValueError(f"CSV cell must be a scalar, got {type(value).__name__}")
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    return json.dumps(value)


def write_clean_csv(path, fieldnames, rows):
    """Write RFC 4180 CSV where missing/not-applicable values are empty cells."""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fieldnames), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: csv_cell(row[key]) for key in fieldnames})


def _iter_json_keys(obj):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield key
            yield from _iter_json_keys(value)
    elif isinstance(obj, list):
        for item in obj:
            yield from _iter_json_keys(item)


def _select_fields(source, fields, **derived):
    """Only explicitly rebuilt fields may contain nested data."""
    selected = {}
    for key in fields:
        if key in derived:
            selected[key] = derived[key]
        elif key in source:
            if isinstance(source[key], (dict, list)):
                raise ValueError(f"Expected a scalar for {key!r}")
            selected[key] = source[key]
    return selected


def _clean_rows(rows, fields, label):
    """Project required columns in CSV order, normalizing missing values to JSON null."""
    cleaned = []
    for idx, row in enumerate(rows):
        selected = _select_fields(row, fields)
        for key in fields:
            if key not in selected:
                raise ValueError(f"{label} row {idx} missing required column {key!r}")
            value = selected[key]
            if isinstance(value, str):
                stripped = value.strip()
                if not stripped or stripped.lower() in FAKE_MISSING_STRINGS:
                    selected[key] = None
        cleaned.append(selected)
    return cleaned


def assert_clean_json_rows(rows, label):
    """Ensure JSON rows use real null (None) instead of empty or fake-missing strings."""
    for idx, row in enumerate(rows):
        for key, value in row.items():
            if isinstance(value, str):
                stripped = value.strip()
                if stripped == "" or stripped.lower() in FAKE_MISSING_STRINGS:
                    raise ValueError(
                        f"{label} row {idx} field {key!r} has fake missing string {value!r}; use JSON null"
                    )


def assert_clean_csv_rows(rows, label):
    """Ensure CSV rows use empty cells '' rather than literal 'null'/'N/A'/'None' strings."""
    for idx, row in enumerate(rows):
        for key, value in row.items():
            if isinstance(value, str) and value.strip().lower() in FAKE_MISSING_STRINGS:
                raise ValueError(
                    f"{label} row {idx} column {key!r} has fake missing CSV cell {value!r}; use empty cell"
                )


def assert_no_cjk(text, label):
    """Raise ValueError if any CJK, Kana, Hangul, or fullwidth character appears in an English research file."""
    match = CJK_PATTERN.search(text)
    if match:
        raise ValueError(f"{label} contains non-Latin CJK/Kana/Hangul/fullwidth character {match.group(0)!r}")


def assert_no_urls_in_fields(rows, fields, label):
    """Forbid any http(s):// URL in non-URL prose columns such as notes or changelogNote."""
    for idx, row in enumerate(rows):
        for field in fields:
            value = row.get(field)
            if isinstance(value, str) and URL_PATTERN.search(value):
                raise ValueError(f"{label} row {idx} field {field!r} must not contain URLs: {value!r}")


def assert_clean_channel_source(raw_channel, label):
    """Enforce strict top-level and row field whitelisting on C1 data/exchanges-fees-2026.json."""
    extra_top = sorted(set(raw_channel.keys()) - set(ALLOWED_C1_CHANNEL_TOP_KEYS))
    if extra_top:
        raise ValueError(f"{label} contains non-whitelisted top-level keys: {extra_top}")
    missing_top = [k for k in ALLOWED_C1_CHANNEL_TOP_KEYS if k not in raw_channel]
    if missing_top:
        raise ValueError(f"{label} missing required top-level keys: {missing_top}")
    for idx, row in enumerate(raw_channel["exchanges"]):
        extra_row = sorted(set(row.keys()) - set(ALLOWED_C1_CHANNEL_ROW_FIELDS))
        if extra_row:
            raise ValueError(f"{label} row {idx} contains non-whitelisted fields: {extra_row}")
        missing_row = [k for k in ALLOWED_C1_CHANNEL_ROW_FIELDS if k not in row]
        if missing_row:
            raise ValueError(f"{label} row {idx} missing required fields: {missing_row}")
        for key, value in row.items():
            if isinstance(value, (dict, list)):
                raise ValueError(f"{label} row {idx} field {key!r} must be a scalar, got {type(value).__name__}")
    assert_clean_json_rows(raw_channel["exchanges"], label)


def assert_clean_research_text(text, label):
    """Raise ValueError if any referral code, commercial link, mirror domain, or compliance leak appears."""
    for rule_name, pattern in RESEARCH_FORBIDDEN_PATTERNS:
        if pattern.search(text):
            raise ValueError(f"{label} failed sanitization ({rule_name})")


def assert_clean_research_payload(payload, label):
    """Validate a research JSON payload for forbidden keys, clean null types, and zero leaks."""
    for key in _iter_json_keys(payload):
        if key in RESEARCH_FORBIDDEN_KEYS:
            raise ValueError(f"{label} contains forbidden key {key!r}")
        key_low = key.lower()
        for banned in ("xiaoyi", "signupurl", "referralcode"):
            if banned in key_low:
                raise ValueError(f"{label} contains forbidden key fragment {key!r}")
    rows = payload.get("exchanges") if "exchanges" in payload else payload.get("rows", [])
    assert_clean_json_rows(rows, label)
    serialized = json.dumps(payload, ensure_ascii=False)
    assert_clean_research_text(serialized, label)


def normalize_research_snapshot(raw_research):
    """Normalize R1 research snapshot so missing/not-applicable values are real JSON null."""
    label = "research-fee-schedules-2026.json"
    normalized = _select_fields(
        raw_research, ALLOWED_R1_TOP_KEYS,
        exchanges=_clean_rows(raw_research["exchanges"], ALLOWED_R1_ROW_FIELDS, label),
    )
    assert_clean_research_payload(normalized, label)
    assert_no_urls_in_fields(normalized["exchanges"], ("changelogNote",), label)
    serialized = json.dumps(normalized, ensure_ascii=False)
    if R1_REFERRAL_REBATE_PATTERN.search(serialized):
        raise ValueError(f"{label} must not contain referral-rebate prose in R1 official base schedules")
    return normalized


def sanitize_channel_snapshot(raw_channel):
    """Strip promotional referral codes and signup links, keeping R2 conditional rebate parameters."""
    label = "exchanges-fees-2026.json"
    cleaned = _select_fields(
        raw_channel, ALLOWED_R2_CHANNEL_TOP_KEYS,
        dataLayer="R2_conditional_simulation",
        containsReferralData=False,
        simulationNote=(
            "Conditional modeled rebate tier parameters joined to R1 official base schedules; "
            "contains no referral codes, signup links, or account-level guarantees."
        ),
        exchanges=_clean_rows(raw_channel["exchanges"], ALLOWED_R2_CHANNEL_ROW_FIELDS, label),
    )
    assert_clean_research_payload(cleaned, label)
    return cleaned


def sanitize_binance_snapshot(raw_tiers):
    """Strip promotional referral metadata and rename branded column xiaoyi20RebatePct -> tierRebatePct."""
    label = "binance-fee-tiers-2026.json"
    metadata = {}
    if "dataLayers" in raw_tiers:
        layers = {}
        for name in ("r1", "r2"):
            if name not in raw_tiers["dataLayers"]:
                continue
            layer = raw_tiers["dataLayers"][name]
            layers[name] = _select_fields(
                layer, ("layer", "assumedRebatePct", "referralVipCutoff", "description", "columns"),
                columns=[
                    "tierRebatePct" if col == "xiaoyi20RebatePct" else col
                    for col in layer["columns"]
                    if col == "xiaoyi20RebatePct" or col in ALLOWED_R2_BINANCE_ROW_FIELDS
                ],
            )
        metadata["dataLayers"] = layers
    if "cliffSummary" in raw_tiers:
        metadata["cliffSummary"] = {
            market: {
                vip: _select_fields(stats, ("netTaker", "vsVip2", "vsVip2Rounded", "rebateCliffWarning"))
                for vip, stats in tiers.items() if vip in ("vip1", "vip2", "vip3", "vip4", "vip5")
            }
            for market, tiers in raw_tiers["cliffSummary"].items()
            if market in ("spot", "usdt_m_futures", "usdc_m_futures")
        }
    if "officialSources" in raw_tiers:
        metadata["officialSources"] = [
            url for url in raw_tiers["officialSources"] if isinstance(url, str)
        ]
    rows = (
        dict(row, tierRebatePct=row["xiaoyi20RebatePct"]) if "xiaoyi20RebatePct" in row else row
        for row in raw_tiers["rows"]
    )
    cleaned = _select_fields(
        raw_tiers, ALLOWED_R2_BINANCE_TOP_KEYS, **metadata,
        rows=_clean_rows(rows, ALLOWED_R2_BINANCE_ROW_FIELDS, label),
        containsReferralData=False,
    )
    assert_clean_research_payload(cleaned, label)
    return cleaned


def sanitize_eligibility_snapshot(raw_eligibility):
    """Whitelist R2 VIP/API eligibility fields, enforcing JSON null types, zero leaks, and zero CJK."""
    label = "rebate-eligibility-2026.json"
    cleaned = _select_fields(
        raw_eligibility, ALLOWED_R2_ELIGIBILITY_TOP_KEYS,
        layer="rebate_eligibility_rules",
        dataLayer="R2_conditional_simulation",
        containsReferralData=False,
        researchLayerFile="research-fee-schedules-2026.json",
        methodology=(
            "Venue-level VIP rebate cutoffs and Spot/Futures API vs. manual execution eligibility joined on id. "
            "JSON null values (empty cells in CSV) indicate no recorded cutoff or unverified scope—never zero. "
            "Contains no referral codes, signup links, or partner-program terms."
        ),
        exchanges=_clean_rows(raw_eligibility["exchanges"], ALLOWED_R2_ELIGIBILITY_ROW_FIELDS, label),
    )
    assert_clean_research_payload(cleaned, label)
    assert_no_urls_in_fields(cleaned["exchanges"], ("notes",), label)
    assert_no_cjk(json.dumps(cleaned, ensure_ascii=False), label)
    return cleaned


def sanitize_settlement_snapshot(raw_settlement):
    """Whitelist R2 UTC+8 settlement schedule fields, enforcing JSON null types, zero leaks, and zero CJK."""
    label = "rebate-settlement-2026.json"
    cleaned = _select_fields(
        raw_settlement, ALLOWED_R2_SETTLEMENT_TOP_KEYS,
        layer="rebate_settlement_schedules",
        dataLayer="R2_conditional_simulation",
        containsReferralData=False,
        researchLayerFile="research-fee-schedules-2026.json",
        methodology=(
            "Observed or official rebate settlement cadence in UTC+8 joined on id. "
            "JSON null values (empty cells in CSV) mean settlement timing is not fixed or follows account backend records. "
            "Contains no referral codes, signup links, or partner-program terms."
        ),
        exchanges=_clean_rows(raw_settlement["exchanges"], ALLOWED_R2_SETTLEMENT_ROW_FIELDS, label),
    )
    assert_clean_research_payload(cleaned, label)
    assert_no_urls_in_fields(cleaned["exchanges"], ("notes",), label)
    assert_no_cjk(json.dumps(cleaned, ensure_ascii=False), label)
    return cleaned


def _load_neutral_source(source_name, local_name):
    upstream = REBATE_SITES_EN_DATA / source_name
    if upstream.exists():
        return json.loads(upstream.read_text(encoding="utf-8"))
    return json.loads((DATA / local_name).read_text(encoding="utf-8"))


def sync():
    raw_research = json.loads((DATA / "research-fee-schedules-2026.json").read_text(encoding="utf-8"))
    research = normalize_research_snapshot(raw_research)
    research_json = json.dumps(research, indent=2, ensure_ascii=False) + "\n"
    assert_no_cjk(research_json, "data/research-fee-schedules-2026.json")
    (DATA / "research-fee-schedules-2026.json").write_text(research_json, encoding="utf-8")
    research_rows = research["exchanges"]
    write_clean_csv(DATA / "research-fee-schedules-2026.csv", ALLOWED_R1_ROW_FIELDS, research_rows)
    assert_no_cjk((DATA / "research-fee-schedules-2026.csv").read_text(encoding="utf-8"), "data/research-fee-schedules-2026.csv")

    raw_channel = json.loads((DATA / "exchanges-fees-2026.json").read_text(encoding="utf-8"))
    assert_clean_channel_source(raw_channel, "data/exchanges-fees-2026.json")
    channel = sanitize_channel_snapshot(raw_channel)
    write_clean_csv(DATA / "exchanges-fees-2026.csv", ALLOWED_C1_CHANNEL_ROW_FIELDS, raw_channel["exchanges"])

    raw_tiers = json.loads((DATA / "binance-fee-tiers-2026.json").read_text(encoding="utf-8"))
    assert_clean_json_rows(raw_tiers["rows"], "data/binance-fee-tiers-2026.json")
    tiers = sanitize_binance_snapshot(raw_tiers)

    raw_eligibility = _load_neutral_source("rebate-eligibility.json", "rebate-eligibility-2026.json")
    eligibility = sanitize_eligibility_snapshot(raw_eligibility)
    (DATA / "rebate-eligibility-2026.json").write_text(
        json.dumps(eligibility, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    write_clean_csv(DATA / "rebate-eligibility-2026.csv", ALLOWED_R2_ELIGIBILITY_ROW_FIELDS, eligibility["exchanges"])
    assert_no_cjk((DATA / "rebate-eligibility-2026.csv").read_text(encoding="utf-8"), "data/rebate-eligibility-2026.csv")

    raw_settlement = _load_neutral_source("rebate-settlement.json", "rebate-settlement-2026.json")
    settlement = sanitize_settlement_snapshot(raw_settlement)
    (DATA / "rebate-settlement-2026.json").write_text(
        json.dumps(settlement, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    write_clean_csv(DATA / "rebate-settlement-2026.csv", ALLOWED_R2_SETTLEMENT_ROW_FIELDS, settlement["exchanges"])
    assert_no_cjk((DATA / "rebate-settlement-2026.csv").read_text(encoding="utf-8"), "data/rebate-settlement-2026.csv")

    for target in (ROOT / "datasets/kaggle", ROOT / "datasets/huggingface"):
        checksums = []
        for name, snapshot, rows, fields, english_only in (
            ("research-fee-schedules-2026", research, research_rows, ALLOWED_R1_ROW_FIELDS, True),
            ("exchanges-fees-2026", channel, channel["exchanges"], ALLOWED_R2_CHANNEL_ROW_FIELDS, False),
            ("binance-fee-tiers-2026", tiers, tiers["rows"], ALLOWED_R2_BINANCE_ROW_FIELDS, True),
            ("rebate-eligibility-2026", eligibility, eligibility["exchanges"], ALLOWED_R2_ELIGIBILITY_ROW_FIELDS, True),
            ("rebate-settlement-2026", settlement, settlement["exchanges"], ALLOWED_R2_SETTLEMENT_ROW_FIELDS, True),
        ):
            json_path = target / f"{name}.json"
            csv_path = target / f"{name}.csv"
            json_text = json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n"
            assert_clean_research_text(json_text, str(json_path.relative_to(ROOT)))
            if english_only:
                assert_no_cjk(json_text, str(json_path.relative_to(ROOT)))
            json_path.write_text(json_text, encoding="utf-8")

            write_clean_csv(csv_path, fields, rows)
            csv_text = csv_path.read_text(encoding="utf-8")
            assert_clean_research_text(csv_text, str(csv_path.relative_to(ROOT)))
            if english_only:
                assert_no_cjk(csv_text, str(csv_path.relative_to(ROOT)))
            with csv_path.open(encoding="utf-8", newline="") as handle:
                assert_clean_csv_rows(list(csv.DictReader(handle)), str(csv_path.relative_to(ROOT)))
            for path in (csv_path, json_path):
                checksums.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n")
        (target / "SHA256SUMS.txt").write_text("".join(checksums), encoding="ascii")


if __name__ == "__main__":
    sync()
