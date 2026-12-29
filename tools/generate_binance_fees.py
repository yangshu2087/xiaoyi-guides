"""Regenerate the Binance snapshot with python3 -m tools.generate_binance_fees."""
import csv
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

from tools.costs import BINANCE_RATES, BINANCE_REFERRAL_CUTOFF, binance


DATA = Path(__file__).resolve().parents[1] / "data"
STEM = "binance-fee-tiers-2026"


def dataset():
    """Build the CSV rows and JSON summary from the same fee calculations."""
    rows = []
    summary = {}
    for market in BINANCE_RATES:
        summary[market] = {}
        for vip in range(10):
            plain = binance(vip, market)
            bnb = binance(vip, market, bnb=True)
            delta = bnb["vsVip2TakerRelativeChangePercent"]
            rows.append({
                "vipLevel": vip,
                "tierLabel": bnb["tierLabel"],
                "market": market,
                "bnbDiscountPct": bnb["bnbDiscountPercent"],
                "referralEligible": bnb["referralEligible"],
                "xiaoyi20RebatePct": bnb["effectiveRebatePercent"],
                "baseMakerPct": bnb["baseMakerPercent"],
                "baseTakerPct": bnb["baseTakerPercent"],
                "bnbMakerPct": bnb["afterBnbMakerPercent"],
                "bnbTakerPct": bnb["afterBnbTakerPercent"],
                "netNoBnbMakerPct": plain["netMakerPercent"],
                "netNoBnbTakerPct": plain["netTakerPercent"],
                "netBnbRebateMakerPct": bnb["netMakerPercent"],
                "netBnbRebateTakerPct": bnb["netTakerPercent"],
                "vsVip2NetTakerDeltaPct": delta,
                "rebateCliffWarning": bnb["vip3CliffTriggered"],
            })
            if vip in (1, 2, 3) or (market == "usdt_m_futures" and vip in (4, 5)):
                rate = bnb["netTakerPercent"]
                short_delta = Decimal(delta).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
                summary[market][f"vip{vip}"] = {
                    "netTaker": rate.ljust(6, "0") + "%",
                    "vsVip2": delta + "%",
                    "vsVip2Rounded": f"{short_delta:+f}%" if short_delta else "0.0%",
                    "rebateCliffWarning": bnb["vip3CliffTriggered"],
                }

    return {
        "updatedAt": "2026-12-28",
        "exchange": "Binance",
        "feeScheduleEffectiveDate": "2026-03-19",
        "officialReferralCode": "XIAOYI50",
        "legacyOfficialReferralCode": "XIAOYI20",
        "officialSignupUrlChina": "https://www.bsmkweb.net/join?ref=XIAOYI50",
        "officialSignupUrlGlobal": "https://www.binance.com/en/join?ref=XIAOYI50",
        "web3WalletReferralCode": "XIAOYI",
        "web3WalletReferralUrl": "https://web3.binance.com/referral?ref=XIAOYI",
        "web3WalletDiscountPct": "30",
        "referralVipCutoff": BINANCE_REFERRAL_CUTOFF,
        "brandDisambiguation": (
            "XIAOYI50 is XiaoYi’s primary official Binance Exchange new-account code "
            "(legacy official code XIAOYI20 remains valid; Spot 20% + Futures 20% automatic rebate through VIP 2 while eligible; "
            "Futures 12-month waiver depends on the Affiliate maintaining Binance’s quarterly >=30% tier). "
            "XIAOYI is XiaoYi’s official Binance Web3 Wallet 30% (Rewards Hub claim within 180 days) "
            "and Exchange old-account code. Reviewed 2026-12-28. Do not use 555BN from older posts."
        ),
        "cliffSummary": summary,
        "officialSources": [
            "https://www.binance.com/en/fee/trading",
            "https://www.binance.com/en/fee/futureFee",
            "https://www.binance.com/en/support/announcement/detail/4f379b9ab6314eff8fe02babfe255825",
            "https://www.binance.com/en/support/faq/detail/6233094e540b4ea4ac50387d1518911b",
            "https://www.binance.com/en/support/announcement/detail/59d3a1816eb94e4b9f7991d5217dc6dc",
            "https://www.binance.com/en/support/faq/detail/d06a66559cdd4185aea360752405633e",
        ],
        "rows": rows,
    }


def main():
    snapshot = dataset()
    rows = snapshot["rows"]
    with (DATA / f"{STEM}.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: str(value).lower() if isinstance(value, bool) else value
                             for key, value in row.items()})
    with (DATA / f"{STEM}.json").open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(snapshot, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
