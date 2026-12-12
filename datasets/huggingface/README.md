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

An open, reproducible, browser-verified 2026 dataset comparing **VIP-0 Spot & Perpetual Futures Maker/Taker fees**, **verified personal referral fee kickbacks**, **net effective trading costs**, and **strict boundary rules** across 12 centralized and decentralized crypto exchanges — plus a complete **30-row Binance Regular (VIP 0) to VIP 9** Spot, USDT-M Futures, and USDC-M Futures fee matrix.

## Included Files

1. **`exchanges-fees-2026.csv` & `exchanges-fees-2026.json`** — 12-exchange VIP-0 fee, verified personal rebate, cap, and net taker cost benchmark (Binance, OKX, Bybit, Bitget, Gate, MEXC, KuCoin, HTX, Hyperliquid, Backpack, Aster DEX, Lighter).
2. **`binance-fee-tiers-2026.csv` & `binance-fee-tiers-2026.json`** — 30-row Binance VIP 0–9 fee matrix aligned with Binance's `2026-03-19` VIP 1/2 Futures recalibration across Spot, USDT-M Futures, and USDC-M Futures (`0.0000%` Maker), modeling BNB fee deduction (`25%` Spot / `10%` Futures) and `XIAOYI20` `20%` referral kickbacks (Regular–VIP 2; stops at VIP 3+), highlighting the **VIP 3 Futures Taker zero-savings plateau** (`0.0288%` USDT-M / `0.02304%` USDC-M despite 5x volume and 4x BNB).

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

exchanges = load_dataset("csv", data_files="exchanges-fees-2026.csv")
binance_tiers = load_dataset("csv", data_files="binance-fee-tiers-2026.csv")
print(binance_tiers["train"].to_pandas()[["market", "vipLevel", "baseTakerPercent", "netTakerPercent", "rebateCliffWarning"]])
```

## License

MIT License. Maintained by XiaoYi Quant / CryptoRebate (`@xiaoyiclub`).
