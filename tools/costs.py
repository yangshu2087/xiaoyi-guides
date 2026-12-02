#!/usr/bin/env python3
"""Local, exact-decimal fee examples. No account access or network operations."""
import argparse
from decimal import Decimal, Inexact, Rounded, localcontext
import json
import re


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
    args = vars(parser.parse_args())
    command = args.pop("command")
    try:
        result = rebate(**args) if command == "rebate" else grid(**args)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
