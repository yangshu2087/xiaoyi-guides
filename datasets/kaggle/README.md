# Crypto Exchange Fees and Binance VIP Tiers 2026 (Kaggle Mirror)

Sanitized, MIT-licensed open benchmark of spot and perpetual futures trading fees across 12 centralized and decentralized crypto exchanges, paired with a 30-row Binance VIP 0–9 fee matrix and reproducible Python simulation. **This ML mirror contains zero referral codes and zero commercial signup URLs.**

## Key Empirical Finding: Binance VIP 3 Zero-Savings Plateau

Under Binance's `2026-03-19` recalibrated futures fee schedule with BNB fee deduction enabled (`10%` Futures / `25%` Spot) and a modeled `20%` tier rebate (`tierRebatePct`) through VIP 2:

- **USDT-M Futures**: VIP 2 net taker is **0.0288%**, tying VIP 3 at **0.0288%** (`0.00%` taker savings despite 5× volume and 4× BNB requirements). On `$1,000,000` of monthly taker volume, both VIP 2 and VIP 3 pay `$288.00`; VIP 4 drops to `$270.00` (`-6.25%`).
- **USDC-M Futures**: VIP 2 net taker is **0.02304%**, tying VIP 3 at **0.02304%** (`0.00%` plateau; `0.0000%` maker across VIP 0–9).
- **Spot**: VIP 3 drops from `0.0600%` to `0.0450%` (`-25.00%`, no plateau).

Reproduce locally with the zero-dependency Python decimal CLI from the repository root or run the companion script directly in this folder:

```sh
# R1 neutral official base fees (default 0% rebate)
python3 tools/costs.py binance --vip 2 --market futures --bnb
# R2 explicit 20% conditional rebate simulation (VIP 3 zero-savings plateau)
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20
python3 datasets/kaggle/binance-vip3-fee-cliff-simulation.py
```

## Included Files (Sanitized R1 / R2 Research Schema)

Missing or not-applicable values use RFC 4180 empty cells in CSV and real `null` in JSON.

1. **`research-fee-schedules-2026.csv` & `.json`** — **R1** pure official base maker/taker schedules (`0%` rebate), native token discounts, and official venue schedule URLs for 12 exchanges.
2. **`exchanges-fees-2026.csv` & `.json`** — **R2** neutral mathematical conditional-rebate simulation parameters (`personalSpotRebatePct`, `personalFuturesRebatePct`, `requiresPartnerSetup`, `maxEligibleVolumeUsd`, `netSpotTakerPct`, `netFuturesTakerPct`, `initial*`, `standardRegularOrderFeePct`), joined to R1 via `exchangeId`. All commercial referral codes and registration links are stripped.
3. **`binance-fee-tiers-2026.csv` & `.json`** — 30-row Binance VIP 0–9 matrix across `spot`, `usdt_m_futures`, and `usdc_m_futures`, explicitly labeling **R1** official base/BNB rates (`0%` rebate) vs. **R2** conditional simulation using the neutral `tierRebatePct` column (`20` for VIP 0–2, `0` for VIP 3–9) and exact decimal strings.
4. **`rebate-eligibility-2026.csv` & `.json`** — 12-exchange VIP rebate cutoffs (`vipCutoff`) and Spot API vs. Futures API vs. manual execution eligibility (`apiSpotEligible`, `apiFuturesEligible`, `manualEligible`, `evidenceTier`), strictly English-only and free of referral codes or partner-program terms.
5. **`rebate-settlement-2026.csv` & `.json`** — 12-exchange observed/official UTC+8 settlement schedules (`settlementScheduleUtc8`, `evidenceTier`), using empty CSV cells / JSON `null` where timing follows account backend records.
6. **`binance-vip3-fee-cliff-simulation.py` & `.ipynb`** — Self-contained Python simulation joining Layer 1/2 and recomputing the Binance VIP 2 vs. VIP 3 vs. VIP 4 taker cost comparison.
7. **`dataset-metadata.json`** — Complete Kaggle 10/10 schema metadata aligned column-for-column with all five CSV files.

## Global English Benchmark & Interactive Calculators

- **Primary Global English Fee Benchmark & Online Calculators**: [https://cryptorebate.app/](https://cryptorebate.app/)
- **Interactive Net Fee Calculator**: [https://cryptorebate.app/tools/fee-calculator/](https://cryptorebate.app/tools/fee-calculator/)
- **Binance VIP 0–9 Fee Schedule & Cliff Analysis**: [https://cryptorebate.app/exchanges/binance/](https://cryptorebate.app/exchanges/binance/)
- **Open-Source Repository & Dependency-Free Python CLI**: [https://github.com/yangshu2087/xiaoyi-guides](https://github.com/yangshu2087/xiaoyi-guides)
- **Hugging Face Mirror**: [https://huggingface.co/datasets/xiaoyiclub/crypto-exchange-net-fees-2026](https://huggingface.co/datasets/xiaoyiclub/crypto-exchange-net-fees-2026)

## License

Released under the [MIT License](../../LICENSE). Exchange fee schedules remain subject to each venue's official terms linked in `officialFeeScheduleUrl` and `officialSources`.
