"""Build sanitized ML distribution packages (Kaggle & Hugging Face) from public snapshots."""

import csv
import json
from pathlib import Path
from shutil import copyfile


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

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


def sanitize_channel_snapshot(raw_channel):
    """Strip promotional referral codes and signup links, keeping Layer 1 fees and neutral rebate parameters."""
    cleaned_rows = [
        {k: v for k, v in row.items() if k not in STRIPPED_EXCHANGE_FIELDS}
        for row in raw_channel["exchanges"]
    ]
    return {
        "updatedAt": raw_channel["updatedAt"],
        "layer": raw_channel["layer"],
        "containsReferralData": False,
        "researchLayerFile": raw_channel["researchLayerFile"],
        "exchanges": cleaned_rows,
    }


def sanitize_binance_snapshot(raw_tiers):
    """Strip promotional referral metadata and rename branded column xiaoyi20RebatePct -> tierRebatePct."""
    cleaned = {k: v for k, v in raw_tiers.items() if k not in STRIPPED_BINANCE_METADATA}
    cleaned["containsReferralData"] = False
    cleaned["rows"] = [
        {("tierRebatePct" if k == "xiaoyi20RebatePct" else k): v for k, v in row.items()}
        for row in raw_tiers["rows"]
    ]
    return cleaned


def sync():
    raw_channel = json.loads((DATA / "exchanges-fees-2026.json").read_text(encoding="utf-8"))
    channel = sanitize_channel_snapshot(raw_channel)

    raw_tiers = json.loads((DATA / "binance-fee-tiers-2026.json").read_text(encoding="utf-8"))
    tiers = sanitize_binance_snapshot(raw_tiers)

    for target in (ROOT / "datasets/kaggle", ROOT / "datasets/huggingface"):
        for name in ("research-fee-schedules-2026.csv", "research-fee-schedules-2026.json"):
            copyfile(DATA / name, target / name)

        for name, snapshot in (("exchanges-fees-2026.json", channel), ("binance-fee-tiers-2026.json", tiers)):
            (target / name).write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        with (target / "exchanges-fees-2026.csv").open("w", encoding="utf-8", newline="") as handle:
            rows = channel["exchanges"]
            csv.writer(handle, lineterminator="\n").writerow(rows[0])
            writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
            for row in rows:
                writer.writerow(v if isinstance(v, str) else json.dumps(v) for v in row.values())

        with (target / "binance-fee-tiers-2026.csv").open("w", encoding="utf-8", newline="") as handle:
            tier_rows = tiers["rows"]
            writer = csv.DictWriter(handle, fieldnames=list(tier_rows[0]), lineterminator="\n")
            writer.writeheader()
            for row in tier_rows:
                writer.writerow({k: str(v).lower() if isinstance(v, bool) else v for k, v in row.items()})


if __name__ == "__main__":
    sync()
