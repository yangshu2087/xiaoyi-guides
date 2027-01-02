# Local fee calculators

[简体中文](README.md) · [Contents](../README.en.md)

Python 3.9+, standard library only. Inputs are decimal strings parsed with `Decimal`; outputs are decimal strings. No network calls, account access or local credential/configuration reads are performed.

## Paid-fee calculation

Run from the repository root:

```sh
python3 tools/costs.py rebate --paid-fees 100 --eligible-fees 80 --rebate-percent 20 --currency USDT
```

`paid-fees` F is the actual fee paid for one period; `eligible-fees` E is the qualifying part, with 0 ≤ E ≤ F. `rebate-percent` p is a confirmed percentage: `20` means 20%, while `0.2` means 0.2%. Percentages must be within 0–100. `currency` is the common unit; do not combine different assets without a separately justified conversion.

Estimated rebate = E × p / 100. Net fees = F − estimated rebate. This example produces `16` and `84`. Do not deduct a discount again if it is already reflected in paid fees. Funding, slippage and other costs are outside this formula. An estimate is not a payment record.

## One equal-quantity buy/sell pair

```sh
python3 tools/costs.py grid --quantity 1 --buy-price 100 --sell-price 102 --buy-fee-percent 0.1 --sell-fee-percent 0.1 --currency USDT
```

Quantity and prices must be positive. Prices and fees use a common quote unit. Fee percentages are percentage points: `0.1` means 0.1%.

Optional `--eligible-fees` and `--rebate-percent` default to zero. Eligible fees cannot exceed calculated buy and sell fees. Optional `--extra-costs` is a non-negative cost amount. If omitted, it remains null in the output and funding, slippage and other extra costs are explicitly excluded; an explicit zero is distinguishable from an omitted value.

```text
Buy notional = Q * Pb
Sell notional = Q * Ps
Price difference = Q * (Ps - Pb)
Buy fee = Q * Pb * fb / 100
Sell fee = Q * Ps * fs / 100
Estimated rebate = E * p / 100
Result after specified costs = price difference - buy fee - sell fee + estimated rebate - specified extra costs
```

The example gives a price difference of 2, fees of 0.1 and 0.102, and a result of **1.798**. Adding `--extra-costs 2` changes the result to **-0.202**.

This is a single-pair illustration. It does not simulate execution, partial fills, position paths or a running strategy, and does not annualize returns. Exchange settlement rounding and fee-asset conversion rules are not modeled. Results are not silently rounded to two places.

## Binance VIP tiers and the rebate cliff

Use the tier shown in your account. This command starts with the base rates in the [VIP 0–9 snapshot](../data/binance-fee-tiers-2026.json) and compares against VIP 2 with the same market, BNB setting and requested rebate.

```sh
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20
```

| Tier | Effective rebate | Net maker / taker | Taker vs VIP 2 | Plateau/cliff warning |
| --- | ---: | ---: | ---: | --- |
| VIP 2 | 20% | 0.01152% / 0.0288% | 0.00% | No |
| VIP 3 | 0% | 0.0108% / 0.0288% | 0.00% | Yes (zero-savings plateau) |

- `--vip` requires a single integer from 0 (Regular) through 9.
- `--market` defaults to `futures`, equivalent to `usdt-m` or `usdt_m_futures`. Other options are `spot`, `usdc-m` and `usdc_m_futures`. Case and surrounding whitespace are ignored.
- `--bnb` multiplies Spot fees by 0.75 or Futures fees by 0.90. Omit it to skip BNB.
- `--rebate-percent` takes a decimal string from 0 to 100 and defaults to `0` (neutral official base fees). Pass `--rebate-percent 20` explicitly for conditional rebate simulations. At VIP ≥ 3, the tool retains the request and sets `effectiveRebatePercent` to `0`.

Net rate = base rate × BNB payment factor × (1 − effective rebate ÷ 100). The tool returns a `cliffWarning` at VIP ≥ 3 whenever the net taker rate ties (zero-savings plateau) or exceeds the VIP 2 reference.
`vsVip2TakerDiffPercentPoints` gives the exact difference in percentage points, here `0`. The relative change in `vsVip2TakerRelativeChangePercent` uses half-up rounding to two places.
A 100% rebate makes the VIP 2 reference zero, so the relative change is undefined and returns `null`. Account eligibility, Wallet discounts and funding are outside this model. See the [Binance handbook](../docs/en/binance.md).

## Import and test

```python
from tools.costs import binance, grid, rebate

# Default 0% rebate (R1 official base / BNB-discounted rates)
assert binance(2, bnb=True)["effectiveRebatePercent"] == "0"
assert binance(2, bnb=True)["netTakerPercent"] == "0.036"
# Explicit 20% conditional rebate simulation (R2 VIP 3 plateau check)
assert binance(2, bnb=True, rebate_percent="20")["netTakerPercent"] == "0.0288"
assert binance("3", "usdt-m", bnb=True, rebate_percent="20")["vip3CliffTriggered"] is True
assert rebate("100", "80", "20", "USDT")["estimatedRebate"] == "16"
assert grid("1", "100", "102", "0.1", "0.1", "USDT", extra_costs="2")["resultAfterSpecifiedCosts"] == "-0.202"
```

```sh
python3 -m unittest discover -s tests -v
```

Use ordinary non-negative decimal strings. Negative values, empty values, NaN, Infinity, scientific notation, commas, percentage signs and Python floats are rejected. Invalid function inputs raise `ValueError`; invalid CLI inputs produce exit code 2 and a field-specific message.

Reference: [Python Decimal documentation](https://docs.python.org/3/library/decimal.html).
