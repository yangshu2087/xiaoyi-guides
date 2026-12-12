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
  - perpetual-futures
  - quant
  - finance
  - benchmark
pretty_name: 2026 Crypto Exchange Net Trading Fee & Rebate Benchmark (12 Exchanges)
size_categories:
  - n<1K
---

# 2026 Crypto Exchange Net Trading Fee & Rebate Benchmark (12 Exchanges)

An open, reproducible, browser-verified dataset comparing **VIP-0 Spot & Perpetual Futures Maker/Taker fees**, **verified personal referral fee kickbacks**, **net effective trading costs**, and **strict boundary rules** across 12 centralized and decentralized exchanges:

- **Tier 1 CEX**: Binance, OKX, Bybit, Bitget
- **Tier 2 High-Rebate CEX**: Gate, MEXC, KuCoin, HTX (Huobi)
- **Tier 3 Perp DEX & Points Venues**: Hyperliquid, Backpack, Aster DEX, Lighter

## Why This Dataset Exists

Many public affiliate comparison tables inflate headlines by mixing sub-affiliate commission pools (e.g., MEXC 70% invited-user rate vs. 20% actual personal self-rebate), ignoring volume caps (Hyperliquid 25M USD, Lighter 100M USD), or hiding 0%-fee retail tiers (Lighter Standard). This dataset models **honest, verifiable net costs** for retail and algorithmic traders.

## Files Included

- `exchanges-fees-2026.csv` — Tabular benchmark with exact 5-decimal net fee precision (e.g., Bybit `0.055% × (1 - 0.33) = 0.03685%`).
- `exchanges-fees-2026.json` — Structured JSON including `requiresPartnerSetup`, `maxEligibleVolumeUsd`, `signupUrl`, and `signupUrlGlobal`.

## Live Interactive Tools & Source Attribution

- **English / Japanese / Korean Hub**: [https://cryptorebate.app/](https://cryptorebate.app/)
- **Chinese Hub (简体 / 繁體)**: [https://xiaoyi.club/](https://xiaoyi.club/)
- **Interactive Calculators & Fact-Checkers**: [Rebate Truth Checker](https://cryptorebate.app/tools/rebate-truth-checker/) · [Missing Rebate Troubleshooter](https://cryptorebate.app/tools/rebate-not-received/) · [Net Fee Calculator](https://cryptorebate.app/tools/fee-calculator/)
- **Canonical GitHub Repository**: [https://github.com/yangshu2087/xiaoyi-guides](https://github.com/yangshu2087/xiaoyi-guides)

## Quick Load in Python

```python
from datasets import load_dataset
ds = load_dataset("csv", data_files="exchanges-fees-2026.csv")
print(ds["train"].to_pandas()[["name", "futuresTakerPct", "personalFuturesRebatePct", "netFuturesTakerPct"]])
```

## License

MIT License. Maintained by XiaoYi Quant / CryptoRebate (`@xiaoyiclub`).
