---
license: mit
task_categories:
  - tabular-regression
  - question-answering
language:
  - en
  - zh
tags:
  - crypto
  - trading-fees
  - exchange-fees
  - fee-benchmark
  - market-microstructure
  - binance
  - perpetual-futures
  - quant-research
  - trading-cost-analysis
  - finance
pretty_name: 2026 Crypto Exchange & Binance VIP 0-9 Net Trading Fee Benchmark
size_categories:
  - n<1K
---

# 2026 Crypto Exchange & Binance VIP 0–9 Net Trading Fee Benchmark

Sanitized, MIT-licensed tabular benchmark of spot and perpetual futures trading fees across 12 centralized and decentralized crypto exchanges, paired with a 30-row Binance VIP 0–9 fee matrix. **This ML mirror contains zero referral codes and zero commercial signup links**—only official fee schedules, public source URLs, and neutral mathematical rebate-tier parameters.

## Key Empirical Finding: Binance VIP 3 Zero-Savings Plateau

Under Binance's `2026-03-19` recalibrated futures fee schedule with BNB fee deduction enabled (`10%` Futures / `25%` Spot) and a modeled `20%` tier rebate parameter (`tierRebatePct`: `20` for Regular–VIP 2, `0` at VIP 3+):

- **USDT-M Futures**: VIP 2 net taker (`0.0288%`) equals VIP 3 net taker (`0.0288%`) — a **0.00% zero-savings plateau** despite 5× volume and 4× BNB requirements (`$288.00` per `$1M` taker volume at both tiers; VIP 4 drops to `0.0270%` / `$270.00`, `-6.25%`).
- **USDC-M Futures**: VIP 2 net taker (`0.02304%`) equals VIP 3 net taker (`0.02304%`) with `0.0000%` Maker across VIP 0–9.
- **Spot**: VIP 3 drops from `0.0600%` to `0.0450%` (`-25.00%`).

Verify locally using the zero-dependency Python decimal CLI in the source repository (`tools/costs.py binance` defaults to `0%` neutral official base fees; pass `--rebate-percent 20` explicitly for the R2 conditional simulation):

```sh
# R1 official base / BNB-discounted fees (default 0% rebate)
python3 tools/costs.py binance --vip 2 --market futures --bnb
# R2 explicit 20% conditional rebate simulation (VIP 3 zero-savings plateau)
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20
```

## Reading Modeled Tier Parameters · 2026-12-28

Join Layer R1 and Layer R2 on `exchangeId` to compare official base fees against modeled personal rebate tiers. Rates are percentages of traded notional (`0.05` means `0.05%`). Bitget starts at `20%` (`initialRebatePct`, giving `0.08%` spot and `0.048%` futures initial net taker rates); the `50%` spot and `60%` futures parameters require confirmed partner manual setup and replace the initial rate. Lighter Standard regular orders cost `0%` (`standardRegularOrderFeePct`), while the `0.0252%` futures taker example uses the paid `Advanced` tier (`feeTierLabel`). Empty cells in CSV (`null` in JSON) mean no separate value is specified.

## Included Files (Sanitized R1 / R2 Research Schema)

1. **`research-fee-schedules-2026.csv` & `research-fee-schedules-2026.json`** — **R1** official base maker and taker fees (`0%` rebate), native token discounts, and official venue fee schedule URLs without referral data.
2. **`exchanges-fees-2026.csv` & `exchanges-fees-2026.json`** — **R2** neutral mathematical conditional-rebate parameters, partner-setup flags, cumulative volume limits, and conditional net taker rates before token discounts (no referral codes or registration URLs).
3. **`binance-fee-tiers-2026.csv` & `binance-fee-tiers-2026.json`** — 30-row Binance VIP 0–9 fee matrix aligned with Binance's `2026-03-19` VIP 1/2 Futures recalibration across Spot, USDT-M Futures, and USDC-M Futures, separating **R1** official base/BNB fees (`0%` rebate) from **R2** explicit `20%` conditional simulation using neutral `tierRebatePct` (`20` through VIP 2; `0` at VIP 3+).
4. **`rebate-eligibility-2026.csv` & `rebate-eligibility-2026.json`** — 12-exchange VIP rebate cutoffs (`vipCutoff`) and Spot API vs. Futures API vs. manual execution eligibility (`evidenceTier` marks `official` vs. `channel_observed`), strictly English-only with zero referral codes or partner-program terms.
5. **`rebate-settlement-2026.csv` & `rebate-settlement-2026.json`** — 12-exchange observed/official UTC+8 settlement schedules (`settlementScheduleUtc8`), using RFC 4180 empty CSV cells (`null` in JSON) whenever timing is unfixed or follows backend records.

## Why This Dataset Exists

Many public fee comparison tables inflate headline numbers by omitting partner manual-setup prerequisites (`requiresPartnerSetup`), ignoring cumulative volume caps (Hyperliquid `$25M` USD, Lighter `$100M` USD), or omitting 0%-fee retail tiers (Lighter Standard). This benchmark models **verifiable net trading costs** for quantitative researchers and algorithmic traders.

## Global English Benchmark, Online Calculators & Mirrors

- **Primary Global English Fee Benchmark & Online Calculators**: [https://cryptorebate.app/](https://cryptorebate.app/)
- **Interactive Net Fee Calculator & Binance VIP 0–9 Analysis**: [Fee Calculator](https://cryptorebate.app/tools/fee-calculator/) · [Binance Fee Schedule](https://cryptorebate.app/exchanges/binance/) · [Canonical Fact Sheet](https://cryptorebate.app/ai-info/)
- **Open-Source GitHub Repo & Dependency-Free Python Decimal CLI**: [https://github.com/yangshu2087/xiaoyi-guides](https://github.com/yangshu2087/xiaoyi-guides)
- **Kaggle Mirror**: [Kaggle dataset v7](https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026/versions/7)

## Quick Load in Python

```python
from datasets import load_dataset

research = load_dataset("csv", data_files="research-fee-schedules-2026.csv")
print(research["train"].to_pandas()[["exchangeId", "feeTierLabel", "spotTakerPct", "futuresTakerPct"]])
exchanges = load_dataset("csv", data_files="exchanges-fees-2026.csv")
binance_tiers = load_dataset("csv", data_files="binance-fee-tiers-2026.csv")
print(binance_tiers["train"].to_pandas()[["market", "vipLevel", "tierRebatePct", "baseTakerPct", "netBnbRebateTakerPct", "rebateCliffWarning"]])
```

## License

MIT License. Maintained by CryptoRebate / XiaoYi Quant (`https://cryptorebate.app/`).
