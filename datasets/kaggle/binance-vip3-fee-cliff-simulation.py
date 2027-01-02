"""Compare Binance futures tiers at fixed volume and join the two exchange tables."""

import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


DATA = Path(__file__).resolve().parent


def read_rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


# Recalculate net rates from the two successive fee reductions.
rates = {}
for row in read_rows("binance-fee-tiers-2026.csv"):
    if row["market"] == "spot":
        continue
    factor = (1 - Decimal(row["bnbDiscountPct"]) / 100) * (1 - Decimal(row["tierRebatePct"]) / 100)
    maker = Decimal(row["baseMakerPct"]) * factor
    taker = Decimal(row["baseTakerPct"]) * factor
    rates.setdefault(row["market"], {})[int(row["vipLevel"])] = (maker, taker)

for market, tiers in rates.items():
    print(f"\n{market} | VIP | net maker | net taker | taker vs VIP 2")
    baseline = tiers[2][1]
    for vip in range(10):
        maker, taker = tiers[vip]
        delta = ((taker / baseline - 1) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        print(f"{market} | {vip} | {maker.normalize()}% | {taker.normalize()}% | {delta}%")
    if tiers[3][1] == baseline:
        print(f"VIP 3 zero-savings plateau: VIP 2 = VIP 3 = {baseline.normalize()}% (taker)")

# Hold monthly taker volume fixed across tiers. Volume alone does not determine VIP status.
print("\nMarket | monthly taker volume (USD) | VIP 2 fee | VIP 3 fee | VIP 4 fee (USD)")
for market, tiers in rates.items():
    for volume in (1_000_000, 10_000_000, 100_000_000):
        fees = [volume * tiers[vip][1] / 100 for vip in (2, 3, 4)]
        print(f"{market} | {volume:,} | " + " | ".join(f"{fee:,.2f}" for fee in fees))

# Compare base and channel taker rates without applying token discounts.
channels = {r["exchangeId"]: r for r in read_rows("exchanges-fees-2026.csv")}
print("\nexchangeId | reference tier | spot base / channel | futures base / channel | partner setup")
for base in read_rows("research-fee-schedules-2026.csv"):
    key = base["exchangeId"]
    channel = channels[key]
    print(f"{key} | {base['feeTierLabel']} | {base['spotTakerPct']}% / {channel['netSpotTakerPct']}% | "
          f"{base['futuresTakerPct']}% / {channel['netFuturesTakerPct']}% | {channel['requiresPartnerSetup']}")

# Require a complete, consistent five-table snapshot.
rules = {r["id"]: r for r in read_rows("rebate-eligibility-2026.csv")}
windows = {r["id"]: r for r in read_rows("rebate-settlement-2026.csv")}
assert len(channels) == 12 and channels.keys() == rules.keys() == windows.keys()
assert {r["exchangeId"] for r in read_rows("research-fee-schedules-2026.csv")} == channels.keys()
print("\nMEXC futures taker cost per $100,000 (no token discount)")
fee = channels["mexc"]
rule = rules["mexc"]
assert rule["apiSpotEligible"] == rule["apiFuturesEligible"] == "false"
assert rule["manualEligible"] == "true"
base = Decimal("100000") * Decimal(fee["futuresTakerPct"]) / 100
assert fee["requiresPartnerSetup"] == "true"
initial = base * (1 - Decimal(fee["initialRebatePct"]) / 100)
adjusted = base * (1 - Decimal(fee["personalFuturesRebatePct"]) / 100)
assert (initial, adjusted, base) == (Decimal("16"), Decimal("6"), Decimal("20"))
print(f"Automatic: ${initial:.2f} | Adjusted: ${adjusted:.2f} | API: ${base:.2f}")
print("UTC+8 schedule:", windows["mexc"]["settlementScheduleUtc8"] or "not specified")
