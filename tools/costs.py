#!/usr/bin/env python3
"""Local, exact-decimal fee examples. No account access or network operations."""
import argparse
from decimal import Decimal, Inexact, ROUND_HALF_UP, Rounded, localcontext
import json
import re


# Maker and taker percentages, indexed by VIP level (Regular = 0).
BINANCE_RATES = {
    "spot": (
        ("0.1000", "0.1000"), ("0.0900", "0.1000"), ("0.0800", "0.1000"),
        ("0.0400", "0.0600"), ("0.0400", "0.0520"), ("0.0250", "0.0310"),
        ("0.0200", "0.0290"), ("0.0190", "0.0280"), ("0.0160", "0.0250"),
        ("0.0110", "0.0230"),
    ),
    # Post-2026-03-19 recalibrated USD-M Futures rates (VIP 1/2 base updated).
    "usdt_m_futures": (
        ("0.0200", "0.0500"), ("0.0180", "0.0500"), ("0.0160", "0.0400"),
        ("0.0120", "0.0320"), ("0.0100", "0.0300"), ("0.0080", "0.0270"),
        ("0.0060", "0.0250"), ("0.0040", "0.0220"), ("0.0020", "0.0200"),
        ("0.0000", "0.0170"),
    ),
    # USDC perpetual promotion (2025-12-10) with 2026-03-19 VIP 1/2 calibration.
    "usdc_m_futures": (
        ("0.0000", "0.0400"), ("0.0000", "0.0400"), ("0.0000", "0.0320"),
        ("0.0000", "0.0256"), ("0.0000", "0.0165"), ("0.0000", "0.0149"),
        ("0.0000", "0.0138"), ("0.0000", "0.0121"), ("0.0000", "0.0110"),
        ("0.0000", "0.0094"),
    ),
}
BINANCE_ALIASES = {"futures": "usdt_m_futures", "usdt-m": "usdt_m_futures", "usdc-m": "usdc_m_futures"}
BINANCE_REFERRAL_CUTOFF = 3


def amount(value, field, *, percent=False, positive=False):
    """Validate once at the public function boundary; never construct from float."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value.strip()):
        raise ValueError(field + ": use a non-negative decimal string such as '0.1'")
    result = Decimal(value.strip())
    if positive and result <= 0:
        raise ValueError(field + ": must be greater than zero")
    if percent and result > 100:
        raise ValueError(field + ": percentage must be between 0 and 100")
    return result


def unit(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("currency: provide the common quote currency, such as USDT")
    return value.strip()


def exact_context(context, values):
    # These formulas use only sums, differences, products and division by 100.
    # This digit budget covers aligned decimal scales and all product digits.
    context.prec = sum(len(v.as_tuple().digits) + abs(v.as_tuple().exponent) for v in values) + 16
    context.traps[Inexact] = True
    context.traps[Rounded] = True


def display(value):
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def rebate(paid_fees, eligible_fees, rebate_percent, currency):
    """F paid, E eligible, p in percentage points: rebate=E*p/100, net=F-rebate."""
    paid = amount(paid_fees, "paid_fees")
    eligible = amount(eligible_fees, "eligible_fees")
    percent = amount(rebate_percent, "rebate_percent", percent=True)
    currency = unit(currency)
    if eligible > paid:
        raise ValueError("eligible_fees: cannot exceed paid_fees")
    with localcontext() as context:
        exact_context(context, [paid, eligible, percent])
        returned = eligible * percent / 100
        net = paid - returned
    return {
        "currency": currency,
        "paidFees": display(paid),
        "eligibleFees": display(eligible),
        "rebatePercent": display(percent),
        "estimatedRebate": display(returned),
        "netFees": display(net),
        "formula": "estimatedRebate = eligibleFees * rebatePercent / 100; netFees = paidFees - estimatedRebate",
        "note": "Calculation only; not a payment confirmation. Paid fees must already include any discounts applied at execution. Funding, slippage and other costs are outside this fee calculation.",
    }


def grid(quantity, buy_price, sell_price, buy_fee_percent, sell_fee_percent,
         currency, eligible_fees="0", rebate_percent="0", extra_costs=None):
    """One buy/sell pair of the same quantity, all money in a common quote unit."""
    quantity = amount(quantity, "quantity", positive=True)
    buy = amount(buy_price, "buy_price", positive=True)
    sell = amount(sell_price, "sell_price", positive=True)
    buy_percent = amount(buy_fee_percent, "buy_fee_percent", percent=True)
    sell_percent = amount(sell_fee_percent, "sell_fee_percent", percent=True)
    eligible = amount(eligible_fees, "eligible_fees")
    rebate_pct = amount(rebate_percent, "rebate_percent", percent=True)
    extra = amount(extra_costs, "extra_costs") if extra_costs is not None else Decimal("0")
    currency = unit(currency)
    values = [quantity, buy, sell, buy_percent, sell_percent, eligible, rebate_pct, extra]
    with localcontext() as context:
        exact_context(context, values)
        buy_notional = quantity * buy
        sell_notional = quantity * sell
        price_difference = sell_notional - buy_notional
        buy_fee = buy_notional * buy_percent / 100
        sell_fee = sell_notional * sell_percent / 100
        total_fees = buy_fee + sell_fee
        if eligible > total_fees:
            raise ValueError("eligible_fees: cannot exceed calculated buy and sell fees")
        returned = eligible * rebate_pct / 100
        result = price_difference - total_fees + returned - extra
    return {
        "currency": currency,
        "quantity": display(quantity),
        "buyPrice": display(buy),
        "sellPrice": display(sell),
        "buyFeePercent": display(buy_percent),
        "sellFeePercent": display(sell_percent),
        "buyNotional": display(buy_notional),
        "sellNotional": display(sell_notional),
        "priceDifference": display(price_difference),
        "buyFee": display(buy_fee),
        "sellFee": display(sell_fee),
        "totalFees": display(total_fees),
        "eligibleFees": display(eligible),
        "rebatePercent": display(rebate_pct),
        "estimatedRebate": display(returned),
        "extraCosts": display(extra) if extra_costs is not None else None,
        "extraCostsIncluded": extra_costs is not None,
        "resultAfterSpecifiedCosts": display(result),
        "formula": "quantity*(sellPrice-buyPrice) - buyFee - sellFee + estimatedRebate - specifiedExtraCosts",
        "note": "One illustrative equal-quantity buy/sell pair, not a strategy return or annualized yield."
                + (" Extra costs include only the amount explicitly supplied."
                   if extra_costs is not None else " Funding, slippage and other extra costs are not supplied and are excluded."),
    }


def binance(vip, market="futures", bnb=False, rebate_percent="0"):
    """Compare a Binance tier with VIP 2 under the same BNB and rebate settings (default 0% neutral base fees)."""
    if isinstance(vip, str) and re.fullmatch(r"[0-9]", vip):
        vip = int(vip)
    if type(vip) is not int or not 0 <= vip <= 9:
        raise ValueError("vip: use a single integer from 0 to 9")
    market = market.strip().lower() if isinstance(market, str) else ""
    market = BINANCE_ALIASES.get(market, market)
    if market not in BINANCE_RATES:
        raise ValueError("market: use spot, futures, usdt-m, usdt_m_futures, usdc-m or usdc_m_futures")
    if not isinstance(bnb, bool):
        raise ValueError("bnb: use True or False")
    requested = amount(rebate_percent, "rebate_percent", percent=True)
    eligible = vip < BINANCE_REFERRAL_CUTOFF
    effective = requested if eligible else Decimal("0")
    discount = Decimal("25" if market == "spot" else "10") if bnb else Decimal("0")
    rates = BINANCE_RATES[market]
    maker, taker = map(Decimal, rates[vip])
    ref_maker, ref_taker = map(Decimal, rates[2])
    with localcontext() as context:
        exact_context(context, [maker, taker, ref_maker, ref_taker, requested, discount])
        bnb_factor = 1 - discount / 100
        after_maker, after_taker = maker * bnb_factor, taker * bnb_factor
        rebate_factor = 1 - effective / 100
        net_maker, net_taker = after_maker * rebate_factor, after_taker * rebate_factor
        ref_factor = bnb_factor * (1 - requested / 100)
        vip2_maker, vip2_taker = ref_maker * ref_factor, ref_taker * ref_factor
        difference = net_taker - vip2_taker
        cliff = not eligible and difference >= 0

        # Only the relative comparison can require rounding. A 100% rebate
        # makes the reference zero, so there is no relative percentage.
        relative = None
        summary = "relative change undefined at a zero reference"
        if vip2_taker:
            context.traps[Inexact] = context.traps[Rounded] = False
            change = difference * 100 / vip2_taker
            rounded = change.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            relative = format(rounded, "+f") if rounded else "0.00"
            summary = f"{relative}% (about {change.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP):+f}%)"

    warning = None
    if cliff:
        if difference == 0:
            warning = (f"VIP 3+ referral cutoff plateau: VIP {vip} net taker {display(net_taker)}% "
                       f"equals VIP 2 at {display(vip2_taker)}% (0.00% taker savings despite higher volume/BNB requirements).")
        else:
            warning = (f"VIP 3+ referral cutoff: VIP {vip} net taker {display(net_taker)}% "
                       f"exceeds VIP 2 at {display(vip2_taker)}%, {summary}.")
    return {
        "vipLevel": vip,
        "tierLabel": f"VIP {vip}" if vip else "Regular",
        "market": market,
        "bnbDiscountApplied": bnb,
        "bnbDiscountPercent": display(discount),
        "requestedRebatePercent": display(requested),
        "effectiveRebatePercent": display(effective),
        "referralEligible": eligible,
        "baseMakerPercent": display(maker),
        "baseTakerPercent": display(taker),
        "afterBnbMakerPercent": display(after_maker),
        "afterBnbTakerPercent": display(after_taker),
        "netMakerPercent": display(net_maker),
        "netTakerPercent": display(net_taker),
        "vip2ReferenceNetMakerPercent": display(vip2_maker),
        "vip2ReferenceNetTakerPercent": display(vip2_taker),
        "vip3CliffTriggered": cliff,
        "vsVip2TakerDiffPercentPoints": ("+" if difference > 0 else "") + display(difference),
        "vsVip2TakerRelativeChangePercent": relative,
        "cliffWarning": warning,
        "formula": "net = base * (1 - bnbDiscountPercent / 100) * (1 - effectiveRebatePercent / 100)",
        "note": "2026-12-12 fee model. VIP 3+ excludes referrals. Check account eligibility and promotions separately.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    fees = commands.add_parser("rebate", help="Estimate a rebate from actual paid fees")
    fees.add_argument("--paid-fees", required=True)
    fees.add_argument("--eligible-fees", required=True)
    fees.add_argument("--rebate-percent", required=True, help="20 means 20%, not 0.20")
    fees.add_argument("--currency", required=True)
    cycle = commands.add_parser("grid", help="Calculate one equal-quantity buy/sell pair")
    for name in ["quantity", "buy-price", "sell-price", "buy-fee-percent", "sell-fee-percent", "currency"]:
        cycle.add_argument("--" + name, required=True)
    cycle.add_argument("--eligible-fees", default="0")
    cycle.add_argument("--rebate-percent", default="0", help="20 means 20%, not 0.20")
    cycle.add_argument("--extra-costs", help="If omitted, extra costs are explicitly excluded")
    tiers = commands.add_parser("binance", help="Compare Binance maker and taker rates with VIP 2")
    tiers.add_argument("--vip", required=True, help="0 (Regular) through 9")
    tiers.add_argument("--market", default="futures", help="spot, futures (usdt-m) or usdc-m")
    tiers.add_argument("--bnb", action="store_true", help="Apply the BNB fee discount")
    tiers.add_argument("--rebate-percent", default="0", help="Requested percentage (default 0 for official base fees), disabled at VIP 3+")
    args = vars(parser.parse_args())
    command = args.pop("command")
    try:
        result = {"rebate": rebate, "grid": grid, "binance": binance}[command](**args)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
