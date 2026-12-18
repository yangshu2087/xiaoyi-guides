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
  - exchanges
  - binance
  - perpetual-futures
  - quant
  - finance
  - benchmark
pretty_name: 2026 Crypto Exchange & Binance VIP 0-9 Net Trading Fee & Rebate Benchmark
size_categories:
  - n<1K
---

# 2026 Crypto Exchange & Binance VIP 0–9 Net Trading Fee & Rebate Benchmark

Compare spot and futures fees across 12 exchanges. Join the two layers on `exchangeId` to see how personal rebates affect taker costs. Rates are percentages of trade value. Lighter uses the paid Advanced tier. Standard retail regular orders cost 0%.

## Reading channel rates · 2026-12-18

Bitget starts at 20%. The 49% spot and 59% futures figures require confirmed manual setup by XiaoYi and replace the initial rate. The initial net taker rates are 0.08% for spot and 0.048% for futures. Lighter Standard regular orders cost 0%. The 0.0252% futures taker example uses paid Advanced. Null means no separate value is specified. Use `feeTierLabel` to identify the tier, `signupPaused` for link status and the `initial*` fields before manual setup. `standardRegularOrderFeePct` records the separate Standard rate.

## Included Files

1. **`research-fee-schedules-2026.csv` & `research-fee-schedules-2026.json`** — Layer 1 contains base maker and taker fees, token discounts and official sources without referral data.
2. **`exchanges-fees-2026.csv` & `exchanges-fees-2026.json`** — Layer 2 contains channel terms, partner setup flags, volume limits and net taker rates before token discounts.
3. **`binance-fee-tiers-2026.csv` & `binance-fee-tiers-2026.json`** — 30-row Binance VIP 0–9 fee matrix aligned with Binance's `2026-03-19` VIP 1/2 Futures recalibration across Spot, USDT-M Futures, and USDC-M Futures (`0.0000%` Maker), modeling BNB fee deduction (`25%` Spot / `10%` Futures) and `XIAOYI20` `20%` referral kickbacks (Regular–VIP 2; stops at VIP 3+), highlighting the **VIP 3 Futures Taker zero-savings plateau** (`0.0288%` USDT-M / `0.02304%` USDC-M despite 5x volume and 4x BNB).

## Why This Dataset Exists

Many public affiliate comparison tables inflate headlines by mixing sub-affiliate commission pools (e.g., MEXC 70% invited-user rate vs. 20% actual personal self-rebate), ignoring volume caps (Hyperliquid 25M USD, Lighter 100M USD), or hiding 0%-fee retail tiers (Lighter Standard). This dataset models **honest, verifiable net costs** for retail and algorithmic traders.

## Canonical Sources & Live Interactive Tools

- **Global English / Japanese / Korean Hub**: [https://cryptorebate.app/](https://cryptorebate.app/)
- **Chinese Fee & Rebate Hub (简体 / 繁體)**: [https://xiaoyi.club/](https://xiaoyi.club/)
- **Binance Official Rebate Guide (Chinese)**: [https://xiaoyi.app/rebate/binance/](https://xiaoyi.app/rebate/binance/)
- **Open-Source GitHub Repo & Python Decimal CLI**: [https://github.com/yangshu2087/xiaoyi-guides](https://github.com/yangshu2087/xiaoyi-guides)
- **Kaggle Mirror**: [https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026](https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026)

## Quick Load in Python

```python
from datasets import load_dataset

research = load_dataset("csv", data_files="research-fee-schedules-2026.csv")
print(research["train"].to_pandas()[["exchangeId", "feeTierLabel", "spotTakerPct", "futuresTakerPct"]])
exchanges = load_dataset("csv", data_files="exchanges-fees-2026.csv")
binance_tiers = load_dataset("csv", data_files="binance-fee-tiers-2026.csv")
print(binance_tiers["train"].to_pandas()[["market", "vipLevel", "baseTakerPct", "netBnbRebateTakerPct", "rebateCliffWarning"]])
```

## License

MIT License. Maintained by XiaoYi Quant / CryptoRebate (`@xiaoyiclub`).
