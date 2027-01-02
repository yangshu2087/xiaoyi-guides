# Crypto Exchange Fee Benchmark Dataset & Decimal Cost CLI (XiaoYi Open Guides)

[简体中文](README.md) · [CryptoRebate Global Fee Benchmark & Calculators (EN/JA/KO)](https://cryptorebate.app/) · [Interactive Net Fee Calculator](https://cryptorebate.app/tools/fee-calculator/) · [Official Fact Sheet](https://cryptorebate.app/ai-info/) · [MIT License](LICENSE)

[2027-01-02 verification: six policy checks, 12 venues and two separate wallet routes](docs/verification-2027-01-02.md) · Listed rates do not establish activation or payment.

Open-source **12-exchange (CEX & DEX) spot and perpetual futures fee benchmark**, **Binance VIP 0–9 fee matrix**, and **zero-dependency Python decimal cost calculator CLI**. All original code, documentation, and benchmark tables are released under the [MIT License](LICENSE) for offline verification and reproducible market-microstructure research. For interactive English fee comparisons and browser calculators, visit **[cryptorebate.app](https://cryptorebate.app/)**. (The self-hosted XiaoYi trading engine source code is not in this repository.)

## Zero-Dependency Python Decimal CLI & Binance VIP 3 Zero-Savings Plateau

Under Binance's `2026-03-19` recalibrated futures schedule with BNB fee deduction enabled (`25%` Spot / `10%` Futures) and a `20%` tier rebate through VIP 2:

- **USDT-M Futures**: VIP 2 net taker is already **0.0288%**, tying VIP 3 at **0.0288%** (**0.00% taker zero-savings plateau** despite 5× volume and 4× BNB requirements). On `$1,000,000` of monthly taker volume, both tiers cost `$288.00`; VIP 4 drops to `0.0270%` (`$270.00`, `-6.25%`).
- **USDC-M Futures**: VIP 2 and VIP 3 likewise tie at **0.02304%** (`0.0000%` maker across VIP 0–9).
- **Spot**: VIP 3 drops from `0.0600%` to `0.0450%` (`-25.00%`, no plateau).

Requires Python 3.9+ with **no third-party packages**. Run directly from the repository root:

```sh
# Reproduce Binance USDT-M VIP 2 vs. VIP 3 net taker fees (0.0288% zero-savings plateau)
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20

# Calculate exact decimal rebate and single-cycle grid trading net cost
python3 tools/costs.py rebate --paid-fees 100 --eligible-fees 100 --rebate-percent 20 --currency USDT
python3 tools/costs.py grid --quantity 1 --buy-price 100 --sell-price 102 --buy-fee-percent 0.1 --sell-fee-percent 0.1 --currency USDT

# Run the full public dataset and decimal precision test suite
python3 -m unittest discover -s tests -v
```

`tools/costs.py binance` defaults to `0%` rebate (R1 neutral official base / BNB-discounted fees) unless `--rebate-percent` is passed explicitly for an R2 conditional simulation. The `rebate` command returns an estimated rebate of `20` and net fees of `80`. The `grid` command returns `1.798` after the two trading fees, explicitly excluding unspecified funding, slippage, and other costs. All arithmetic uses decimal strings; the CLI never accesses accounts, fetches prices, connects to trading APIs, or places orders.


### Wallet referral links · separate from exchange registration

- [Binance Web3 Wallet / Alpha](https://web3.binance.com/referral?ref=XIAOYI50) · `XIAOYI50` · 30% on eligible fees. Claim in Rewards Hub within 180 days.
- [OKX Web3 Wallet / DEX](https://web3.okx.com/join/XIAOYIYI) · `XIAOYIYI` · 10% off eligible aggregator service fees. Do not use the exchange code.

These are referral links; the maintainer may earn commission. Eligibility depends on region, product and account history.

**MEXC:** Eligible manual spot and futures fees receive 20% automatically after registration, replaced by 70% once the adjustment takes effect. Both API markets are excluded. [Conditions](docs/en/mexc.md)

## MIT Open Fee Benchmark Datasets & Sanitized ML Mirrors (Strict R1 / R2 / C1 Layers)

All tabular and JSON datasets enforce clean data types: **RFC 4180 empty cells in CSV (never `"null"` or `"N/A"` strings) and real `null` in JSON**.

- **Layer R1 · Pure Research Fee Schedules (0% Rebate, Zero Referral Data)**: [CSV](data/research-fee-schedules-2026.csv) · [JSON](data/research-fee-schedules-2026.json) — Official base maker/taker rates, native token discounts, and official global fee schedule URLs across 12 venues, with zero referral codes, commercial links, or mainland mirror domains.
- **Layer R1 + R2 · Binance VIP 0–9 Fee Matrix (30 Rows)**: [CSV](data/binance-fee-tiers-2026.csv) · [JSON](data/binance-fee-tiers-2026.json) — Covers Spot, USDT-M, and USDC-M Futures with top-level `dataLayers` labeling R1 (`0%` official base/BNB fees) vs. R2 (explicit `20%` conditional simulation), paired with a reproducible [Python simulation script](datasets/kaggle/binance-vip3-fee-cliff-simulation.py) and [Jupyter notebook](datasets/kaggle/binance-vip3-fee-cliff-simulation.ipynb).
- **Layer R2 · VIP/API Eligibility & UTC+8 Settlement Schedules (12 Venues, Pure English Neutral Research)**: [Eligibility CSV](data/rebate-eligibility-2026.csv) · [JSON](data/rebate-eligibility-2026.json) | [Settlement CSV](data/rebate-settlement-2026.csv) · [JSON](data/rebate-settlement-2026.json) — Venue VIP cutoffs, Spot/Futures API vs. manual eligibility (e.g. MEXC Spot API excluded / Futures API excluded), and UTC+8 settlement cadence with `null`/empty cells for unfixed rules and zero referral codes or partner-program terms.
- **Layer C1 (`data/`) & Layer R2 Sanitized (`datasets/`)**: [CSV](data/exchanges-fees-2026.csv) · [JSON](data/exchanges-fees-2026.json) — Join on `exchangeId` to compare R1 base fees against conditional net taker rates.
- **Sanitized ML Mirrors (Kaggle & Hugging Face)**: Built via `python3 tools/sync_datasets.py`, the [Kaggle mirror](datasets/kaggle/README.md) ([Kaggle v9](https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026/versions/9)) and [Hugging Face mirror](datasets/huggingface/README.md) ([HF Dataset](https://huggingface.co/datasets/xiaoyiclub/crypto-exchange-net-fees-2026)) strip all referral codes, commercial signup URLs, mainland mirrors, and commercial portal links, keeping only R1 official schedules and R2 neutral mathematical parameters (`tierRebatePct`). Citation metadata is provided in [CITATION.cff](CITATION.cff).

## Global English Benchmark, Calculators & Exchange Guides

Primary global English portal and browser calculators: **[https://cryptorebate.app/](https://cryptorebate.app/)** (English / 日本語 / 한국어).

| Topic | English (Primary: cryptorebate.app) | 中文 (xiaoyi.club) |
| --- | --- | --- |
| Decimal CLI & grid cost tools | [CLI instructions](tools/README.en.md) | [工具说明](tools/README.md) |
| Dataset schema & source notes | [Schema notes](data/README.md) · [Public JSON](data/public-exchanges.json) | [字段与来源说明](data/README.md) |
| Binance VIP 0–9 & cliff analysis | [Binance guide](docs/en/binance.md) · [CryptoRebate Binance](https://cryptorebate.app/exchanges/binance/) | [币安手册](docs/zh-CN/binance.md) · [小亿中文站](https://xiaoyi.club/exchanges/binance/) |
| Account eligibility & exchange rules | [Rebate guide](docs/en/rebates.md) · [OKX](docs/en/okx.md) · [Bybit](docs/en/bybit.md) | [返佣指南](docs/zh-CN/rebates.md) · [OKX](docs/zh-CN/okx.md) · [Bybit](docs/zh-CN/bybit.md) |
| Dec 2026 live browser audit | [English audit log](https://cryptorebate.app/changelog/) | [中文实测档案](https://xiaoyi.club/guides/2026-12-exchange-link-and-fee-lab-audit/) |
| Interactive browser calculators | [Net Fee Calculator](https://cryptorebate.app/tools/fee-calculator/) · [Grid Simulator](https://cryptorebate.app/tools/grid-fee-simulator/) · [Rebate Truth](https://cryptorebate.app/tools/rebate-truth-checker/) · [Missing Rebate](https://cryptorebate.app/tools/rebate-not-received/) · [Bonus ROI](https://cryptorebate.app/tools/bonus-roi-calculator/) | [净费率计算器](https://xiaoyi.club/tools/fee-calculator/) · [网格模拟器](https://xiaoyi.club/tools/grid-fee-simulator/) · [假高返照妖镜](https://xiaoyi.club/tools/rebate-truth-checker/) · [未到账排查](https://xiaoyi.club/tools/rebate-not-received/) · [赠金 ROI](https://xiaoyi.club/tools/bonus-roi-calculator/) |
| 2026 Account Lifecycle Pillar Guides | [Deletion Cooldown](https://cryptorebate.app/guides/exchange-account-deletion-kyc-cooldown-2026/) · [Bonus Traps](https://cryptorebate.app/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC Transfer](https://cryptorebate.app/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP Match](https://cryptorebate.app/guides/crypto-exchange-vip-status-match-rebate-guide/) | [注销冷静期](https://xiaoyi.club/guides/exchange-account-deletion-kyc-cooldown-2026/) · [赠金防清零](https://xiaoyi.club/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC 转移](https://xiaoyi.club/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP 平移](https://xiaoyi.club/guides/crypto-exchange-vip-status-match-rebate-guide/) |
| 12 Head-to-Head Comparisons & Audit Log | [12 Comparisons](https://cryptorebate.app/compare/) · [Monthly Audit Log](https://cryptorebate.app/changelog/) | [12 组对比](https://xiaoyi.club/compare/) · [月度体检日志](https://xiaoyi.club/changelog/) |
| Live Shields.io Fee Badges & RSS | [Live Badge Snippets](badges/README.md) · [RSS Feed](https://cryptorebate.app/feed.xml) | [徽章代码](badges/README.md) · [中文 RSS](https://xiaoyi.club/feed.xml) |
| Self-hosted workbench guide | [Getting started](docs/en/quant-start.md) | [量化使用路径](docs/zh-CN/quant-start.md) |

Additional venue guides: [Bitget](docs/en/bitget.md) | [Gate](docs/en/gate.md) | [KuCoin](docs/en/kucoin.md) | [MEXC](docs/en/mexc.md) | [HTX](docs/en/htx.md) | [Hyperliquid](docs/en/hyperliquid.md) | [Backpack](docs/en/backpack.md) | [Aster](docs/en/aster.md) | [Lighter](docs/en/lighter.md)

Browser-only checker: [10-Second Rebind Checker](https://cryptorebate.app/tools/old-account-checker/) (browser inputs stay in your browser).

## Maintenance & License

- Exchange references include source links, review dates, and scope limits. A blank displayed rate means no fixed public value, not zero; `rateMeaning` preserves the original offer semantics.
- The browser calculator and `rebate` CLI compute `eligible paid fees × confirmed rebate rate` (do not deduct a discount already subtracted from paid fees). The `binance` CLI starts from base rates.
- Use [the correction process](CONTRIBUTING.md) for changed rules or broken links, and see [the changelog](CHANGELOG.md) for substantive updates. Do not post credentials or personal account details in public issues. No strategy return is promised.
- Original code and documentation use the [MIT License](LICENSE). Third-party trademarks, webpages, and terms remain with their owners.

---

## Channel Disclosure & Brand Identity

This repository is a first-party open dataset and fee reference maintained by CryptoRebate / XiaoYi Quant, not an independent third-party review.

- **Brand identity & official domains**: [cryptorebate.app](https://cryptorebate.app/) is the canonical global fee benchmark & interactive calculator hub (English, Japanese `/ja/`, Korean `/ko/`); [xiaoyi.club](https://xiaoyi.club/) is the Simplified/Traditional Chinese fee hub; [xiaoyi.app](https://xiaoyi.app/) is the XiaoYi Quant (小亿量化) self-hosted trading workbench website. Independent from Xiaomi XiaoAi, Huawei Celia/XiaoYi, or any custodial asset manager. **XiaoYi does NOT operate `xiaoyifanyong.com` or any other third-party rebate domains.** Official channels: [cryptorebate.app/ai-info/](https://cryptorebate.app/ai-info/), YouTube [@xiaoyiclub](https://www.youtube.com/@xiaoyiclub), X [@XiaoyiClub](https://x.com/XiaoyiClub), Telegram support [@xiaoyiclub](https://t.me/xiaoyiclub) / community [@xiaoyi2023](https://t.me/xiaoyi2023) / channel [@xiaoyichain](https://t.me/xiaoyichain).
- **Binance channel disclosure (reviewed 2027-01-01)**: Registration links in venue guides may carry a XiaoYi referral code; verify eligible region, product, and account status before applying, as exchange account records determine attribution and payment. All Binance entries are unified under [`XIAOYI50`](https://www.binance.com/en/join?ref=XIAOYI50) (legacy official code `XIAOYI20` remains valid): 20% automatic rebate on eligible Spot and Futures fees through VIP 2 (typically settled every 1–3 hours UTC+8; Futures 12-month waiver depends on the Affiliate maintaining Binance's quarterly ≥30% tier; **both Spot and Futures stop receiving rebates at VIP 3+**); [Binance Web3 Wallet also uses `XIAOYI50` for 30% off](https://web3.binance.com/referral?ref=XIAOYI50) (independent of Exchange VIP 3 cutoff; manual claim in Rewards Hub within 180 days). **`555BN` is NOT a current XiaoYi Binance referral code—do not reuse instructions from older posts.**
