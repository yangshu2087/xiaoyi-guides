---
pretty_name: Crypto Exchange Fees, API Eligibility and Binance VIP Tiers
license: mit
language: [en, zh]
size_categories: [n<1K]
tags: [finance, tabular, cryptocurrency, market-microstructure, transaction-costs, trading-fees, perpetual-futures, binance]
configs:
  - config_name: default
    default: true
    data_files:
      - split: train
        path: research-fee-schedules-2026.csv
  - config_name: conditional_fees
    data_files:
      - split: train
        path: exchanges-fees-2026.csv
  - config_name: binance_vip
    data_files:
      - split: train
        path: binance-fee-tiers-2026.csv
  - config_name: eligibility
    data_files:
      - split: train
        path: rebate-eligibility-2026.csv
  - config_name: settlement
    data_files:
      - split: train
        path: rebate-settlement-2026.csv
---

# Crypto exchange fees: manual vs API orders and Binance VIP tiers

**Release 2027-01-02 · 12 venues · 5 tables · 78 rows · CSV and JSON · MIT.** This is a historical cost benchmark, not a live quote. Base schedules were reviewed on 2026-12-16, tier snapshots on 2026-12-28 and order rules on 2027-01-02. Check each record and the official schedule before using a rate. No account data, invitation codes or registration links are included.

## Does a higher VIP tier always lower trading costs?

At $1,000,000 of taker volume on Binance USDT-M futures, VIP 2 costs **$360** and VIP 3 costs **$288** with BNB deduction only. If a trader also qualifies for the modeled 20% reduction through VIP 2, **both tiers cost $288**. The example assumes constant volume, not that the volume qualifies an account for a tier.

| USDT-M taker cost | VIP 2 | VIP 3 | VIP 4 |
|---|---:|---:|---:|
| Base fee | $400 | $320 | $300 |
| With 10% BNB reduction | $360 | $288 | $270 |
| With BNB and conditional tier | $288 | $288 | $270 |

Rates are percentages of notional: `0.05` means 0.05%, or 5 basis points. Cost = notional × base rate / 100 × (1 − token discount / 100) × (1 − eligible reduction / 100). Apply discounts in sequence, not by addition. Excludes spread, funding, slippage and withdrawal costs.

## Which orders qualify?

- **MEXC:** Eligible manual spot and futures fees receive **20% automatically** after registration. The **70% rate replaces 20%** only once the adjustment is confirmed and effective. Both API markets receive **0%**. On a $100,000 futures taker fill at 0.02%, costs are $16 initially, $6 after adjustment or $20 via API, before token discounts. No MX discount applies to futures API orders.
- **Bitget:** 20% initial example; the 50% spot / 60% futures case replaces it only after activation. **Gate:** 50% / 70% is a conditional scenario, not automatic. **HTX:** partner figures do not verify an individual's allocation.
- **Lighter:** Standard regular orders have zero fees. The paid Advanced example is separate. **Hyperliquid:** the example applies to the first $25M of eligible volume on the main wallet.
- Blank CSV cells and JSON `null` mean unspecified or not applicable. Unknown eligibility is **not** approval. A blank settlement time is not instant payment. Dashboard refresh times are not payment deadlines.

## How to join the tables

The default R1 table assumes 0% rebates. Join R2 examples by `exchangeId`, then match `id` in the order and settlement tables. Filter by execution mode, account status and limits **before** using a net rate. Binance tiers have a separate composite key (`market`, `vipLevel`); `tierRebatePct` is 20 through VIP 2 and zero from VIP 3 in the simulation. Do not merge VIP rows into the venue table without filtering.

| Table | File (JSON uses the same stem) | Rows × fields | HF configuration |
|---|---|---:|---|
| Base fees, no rebates | `research-fee-schedules-2026.csv` | 12 × 17 | `default` |
| Conditional fee examples | `exchanges-fees-2026.csv` | 12 × 24 | `conditional_fees` |
| Binance VIP 0–9 | `binance-fee-tiers-2026.csv` | 30 × 16 | `binance_vip` |
| Order eligibility | `rebate-eligibility-2026.csv` | 12 × 7 | `eligibility` |
| Settlement windows | `rebate-settlement-2026.csv` | 12 × 4 | `settlement` |

Use `officialFeeScheduleUrl`, `officialFuturesFeeUrl` and the Binance JSON `officialSources` for primary references. `official` denotes a public rule; `channel_observed` records an observation, not an account entitlement. Local product and region restrictions take precedence.

## Reproduce and verify

Run `python3 binance-vip3-fee-cliff-simulation.py` next to the five CSVs or open the [companion notebook](https://github.com/yangshu2087/xiaoyi-guides/blob/main/datasets/kaggle/binance-vip3-fee-cliff-simulation.ipynb). In the [source repository](https://github.com/yangshu2087/xiaoyi-guides), compare `python3 tools/costs.py binance --vip 2 --market futures --bnb` with the same command plus `--rebate-percent 20`.

Verify all ten data files from the download directory: `shasum -a 256 -c SHA256SUMS.txt`. Cite **CryptoRebate, Crypto Exchange Fees and Binance VIP Tiers, 2027-01-02**, including the platform revision and table used. The compilation and example code use the MIT License; venue terms still apply to original fee materials. [Project website](https://cryptorebate.app/) · [Source and changes](https://github.com/yangshu2087/xiaoyi-guides).

## Load one table at a time

```python
from datasets import load_dataset

repo = "xiaoyiclub/crypto-exchange-net-fees-2026"
base = load_dataset(repo, "default", split="train")
print(base.select_columns(["exchangeId", "feeTierLabel", "spotTakerPct", "futuresTakerPct"])[:3])
tiers = load_dataset(repo, "binance_vip", split="train")
print(tiers.select_columns(["market", "vipLevel", "baseTakerPct", "netBnbRebateTakerPct", "rebateCliffWarning"])[:3])
```

[Kaggle mirror](https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026).

## Data dictionary · 68 columns across five tables

### Base fees, no rebates

| Field | Type | Meaning |
|---|---|---|
| `exchangeId` | string | Unique venue key shared by the research and benchmark tier tables. |
| `exchangeName` | string | Display name of the exchange. |
| `tier` | integer | Editorial grouping from 1 to 3, independent of the account fee tier. |
| `venueType` | string | CEX for a centralized exchange or DEX for a decentralized exchange. |
| `feeTierLabel` | string | Reference account level used for the four base rates. |
| `spotMakerPct` | decimal | Base spot fee for adding liquidity, in percent of trade value. |
| `spotTakerPct` | decimal | Base spot fee for removing liquidity, in percent of trade value. |
| `futuresMakerPct` | decimal | Base futures maker fee, in percent of notional. |
| `futuresTakerPct` | decimal | Base futures taker fee, in percent of notional. |
| `nativeTokenSymbol` | string | Ticker used for token discounts, blank if none is modeled. |
| `nativeTokenSpotDiscountPct` | decimal | Percentage reduction in eligible spot fees using the venue token. |
| `nativeTokenFuturesDiscountPct` | decimal | Percentage reduction in eligible futures fees using the venue token. |
| `officialFeeScheduleUrl` | url | Global exchange page for the base fee schedule. |
| `officialFuturesFeeUrl` | url | Official futures fee source, shared with spot where applicable. |
| `effectiveDate` | datetime | Known schedule start date, blank when unspecified. |
| `reviewedAt` | datetime | Date the research snapshot was checked. |
| `changelogNote` | string | Rate changes, product scope or restrictions affecting interpretation. |

### Conditional fee examples

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Legacy venue identifier, equal to exchangeId. |
| `name` | string | Exchange display name in English. |
| `nameZh` | string | Exchange display name in Chinese. |
| `tier` | integer | Editorial grouping from 1 to 3, independent of the account fee tier. |
| `listedBenefitEn` | string | English summary of the modeled rebate tier structure. |
| `listedBenefitZh` | string | Chinese summary of the modeled rebate tier structure. |
| `personalSpotRebatePct` | decimal | Modeled share of eligible spot fees in percent. Not proof of approval or personal payout. |
| `personalFuturesRebatePct` | decimal | Modeled share of eligible futures fees in percent. Not proof of approval or personal payout. |
| `requiresPartnerSetup` | boolean | True if the modeled tier arrangement requires manual partner setup. |
| `maxEligibleVolumeUsd` | integer | Cumulative eligible volume limit in USD. Blank in CSV (null in JSON) means no cap recorded. |
| `spotMakerPct` | decimal | Base spot fee for adding liquidity, in percent of trade value. |
| `spotTakerPct` | decimal | Base spot fee for removing liquidity, in percent of trade value. |
| `netSpotTakerPct` | decimal | Spot taker rate after modeled personal rebate, before token discounts, in percent. |
| `futuresMakerPct` | decimal | Base futures maker fee, in percent of notional. |
| `futuresTakerPct` | decimal | Base futures taker fee, in percent of notional. |
| `netFuturesTakerPct` | decimal | Futures taker rate after modeled personal rebate, before token discounts, in percent. |
| `checkedAt` | datetime | Fee benchmark snapshot date. |
| `exchangeId` | string | Unique venue key shared by the research and benchmark tier tables. |
| `officialFeeScheduleUrl` | url | Global exchange page for the base fee schedule. |
| `feeTierLabel` | string | Fee schedule for the maker, taker and adjusted net rate columns. |
| `initialRebatePct` | decimal | Initial rebate before manual setup, in percent where specified. |
| `initialNetSpotTakerPct` | decimal | Initial spot taker fee in percent before manual setup, if specified. |
| `initialNetFuturesTakerPct` | decimal | Initial futures taker fee in percent before manual setup, if specified. |
| `standardRegularOrderFeePct` | decimal | Standard regular order fee in percent where a separate paid tier is modeled. |

### Binance VIP 0–9

| Field | Type | Meaning |
|---|---|---|
| `vipLevel` | integer | Binance account level from 0 (Regular) to 9. |
| `tierLabel` | string | Human-readable name of the Binance account level. |
| `market` | string | Market identifier for spot, USDT-M futures or USDC-M futures. |
| `bnbDiscountPct` | decimal | Fee reduction from BNB payment, in percent of fees. |
| `referralEligible` | boolean | True for levels below VIP 3 in this model. |
| `tierRebatePct` | decimal | Modeled tier rebate percentage on eligible fees (20 percent through VIP 2 and zero thereafter). |
| `baseMakerPct` | decimal | Maker rate before any reductions, in percent of notional. |
| `baseTakerPct` | decimal | Taker rate before any reductions, in percent of notional. |
| `bnbMakerPct` | decimal | Maker rate after BNB payment only, in percent of notional. |
| `bnbTakerPct` | decimal | Taker rate after BNB payment only, in percent of notional. |
| `netNoBnbMakerPct` | decimal | Maker rate after the applicable rebate without BNB, in percent of notional. |
| `netNoBnbTakerPct` | decimal | Taker rate after the applicable rebate without BNB, in percent of notional. |
| `netBnbRebateMakerPct` | decimal | Maker rate after BNB payment and the applicable rebate, in percent of notional. |
| `netBnbRebateTakerPct` | decimal | Taker rate after BNB payment and the applicable rebate, in percent of notional. |
| `vsVip2NetTakerDeltaPct` | decimal | Relative percent change in net taker rate versus VIP 2 in this market, with BNB. |
| `rebateCliffWarning` | boolean | True when VIP 3 or above has a net taker rate at least as high as VIP 2 with BNB. |

### Order eligibility

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Unique venue key shared with exchangeId across all benchmark tables. |
| `vipCutoff` | integer | Lowest VIP tier at which standard fee rebates stop; blank in CSV (null in JSON) when no personal VIP cutoff is recorded. |
| `apiSpotEligible` | boolean | Whether Spot API fills qualify for rebates; blank in CSV (null in JSON) when unverified or plan-dependent. |
| `apiFuturesEligible` | boolean | Whether Futures API fills qualify for rebates; blank in CSV (null in JSON) when unverified or plan-dependent. |
| `manualEligible` | boolean | Whether ordinary manual orders may qualify, subject to the account and product restrictions in notes. |
| `evidenceTier` | string | official: public venue documentation; channel_observed: observed terms, not an exchange-wide guarantee. |
| `notes` | string | Concise English scope notes on VIP caps, locks, or API exclusions; blank when none. |

### Settlement windows

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Unique venue key shared with exchangeId across all benchmark tables. |
| `settlementScheduleUtc8` | string | Indicative settlement cadence in UTC+8. Blank when not fixed or not documented. |
| `evidenceTier` | string | official: public venue documentation; channel_observed: observed terms, not an exchange-wide guarantee. |
| `notes` | string | Concise English settlement window notes; blank in CSV (null in JSON) when none. |
