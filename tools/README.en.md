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

## Import and test

```python
from tools.costs import rebate, grid

assert rebate("100", "80", "20", "USDT")["estimatedRebate"] == "16"
assert grid("1", "100", "102", "0.1", "0.1", "USDT", extra_costs="2")["resultAfterSpecifiedCosts"] == "-0.202"
```

```sh
python3 -m unittest discover -s tests -v
```

Use ordinary non-negative decimal strings. Negative values, empty values, NaN, Infinity, scientific notation, commas, percentage signs and Python floats are rejected. Invalid function inputs raise `ValueError`; invalid CLI inputs produce exit code 2 and a field-specific message.

Reference: [Python Decimal documentation](https://docs.python.org/3/library/decimal.html).
