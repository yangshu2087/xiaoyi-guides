# Changelog

## 2027-01-02 — Eligibility corrections and [policy checks](docs/verification-2027-01-02.md)

- MEXC: 20% on eligible manual Spot and Futures trades. Neither Spot nor Futures API orders qualify. The 70% figure is for approved affiliates referring other traders only.
- Gate: VIP 11+ generates no affiliate commission. Dashboard updates are not payouts. Bitget: separate the initial and approved tiers. Neither exchange has a verified fixed payout hour here.
- Keep unknown API eligibility and settlement times null. The underlying fee snapshot date is unchanged. Listings and URL parameters do not establish code binding, account-specific rates or payment.

## 2027-01-01 (V4.4 Commercial Truth Alignment & Explicit Whitelist Sanitization)

- **V4.4 Eligibility & Settlement Research Datasets**: Added neutral English-only `rebate-eligibility-2026.{json,csv}` (VIP cutoffs & Spot/Futures API vs. manual eligibility) and `rebate-settlement-2026.{json,csv}` (UTC+8 settlement schedules) across `data/`, `datasets/kaggle/` (with updated `dataset-metadata.json` schema), and `datasets/huggingface/`, enforced by explicit field whitelists, RFC 4180 empty CSV cells, real JSON `null`, and zero-CJK / zero-commercial-leak guards.
- **Explicit Field Whitelisting (`tools/sync_datasets.py`)**: Upgraded R1/R2 sanitization from blacklist-only filtering to explicit top-level and row-field whitelists (`ALLOWED_R1_*`, `ALLOWED_R2_*`), guaranteeing `partnerPrograms` or unknown commercial metadata can never leak into Kaggle/Hugging Face mirrors, while keeping defense-in-depth forbidden-pattern guards.
- **Unified Codes & Retired Code Purge**: Unified all Binance entries (Exchange, existing account, Web3 Wallet 30%) to `XIAOYI50` and aligned the Binance handbook scope with V4.4 official referral & Web3 rules; unified all OKX Exchange entries to `XIAOYI20` and purged the retired legacy OKX old-account code from all non-guard files.
- **Historical channel snapshot (superseded on 2027-01-02):** Split personal and affiliate rates for MEXC, added partner setup for HTX and recorded VIP and settlement conditions. For current eligibility and timing use the corrections above and the dated datasets.

## 2027-01-01 (V4.2 R1/R2 Research Clean-Data Release)

- **Default 0% Neutral Fee Math (B5)**: Changed `tools/costs.py binance` (Python API & CLI) default `rebate_percent` from `"20"` to `"0"` so official base-fee research calculations default to neutral 0% net fees unless an explicit conditional rebate is passed.
- **Explicit R1 vs. R2 Layering (B8)**: Updated `tools/generate_binance_fees.py` to compute R1 (`0%` official base/BNB fees) and R2 (`20%` explicit conditional simulation through VIP 2, `0%` at VIP 3+) separately with top-level `dataLayers` metadata (renaming `xiaoyi20RebatePct` → `tierRebatePct` in sanitized Kaggle/HF mirrors).
- **Clean CSV/JSON Data Types & Strict Sanitization**: Replaced literal `"null"` CSV strings in `exchanges-fees-2026.csv` with RFC 4180 empty cells and normalized `nativeTokenSymbol: ""` to real JSON `null` in `research-fee-schedules-2026.json`; enforced ASCII-boundary sanitization guards in `tools/sync_datasets.py` and `tests/test_public_data.py` blocking all referral codes, commercial links, mainland mirrors, `xiaoyi.club` links in ML mirrors, and compliance-firewall leaks across all 3 public datasets.

## 2026-12-28

- Synced all 12 exchange commercial records and sanitized Kaggle/Hugging Face research mirrors (`updatedAt: 2026-12-28`): Binance primary signup code updated to `XIAOYI50` (legacy `XIAOYI20` remains valid), Bitget raised to 50% Spot / 60% Futures (`XIAOYI60`, after partner confirmation), Gate updated to 50% Spot / 70% Futures (`XIAOYIYI`), MEXC aligned to 70% (`mexc-xiaoyi`), and KuCoin maintained at 65% (`XIAOYICLUB`).
- Documented OKX DEX 10% (`XIAOYIYI`), BybitFi (same 33% main-account coverage), GateFi, and Lighter RH unified rules across bilingual guides; stripped remaining `/zh-CN/` and China-mirror leaks from `docs/en/*` and migrated legacy `xiaoyi.app/rebate/*` links to `xiaoyi.club` / `cryptorebate.app`.

## 2026-12-18

- Replaced the retired Bitget link with the official registration page. Added link status, fee tier and separate initial and Standard fee fields. No referral codes or rebate percentages changed.

## 2026-12-16

- Added a referral-free research layer ([CSV](data/research-fee-schedules-2026.csv), [JSON](data/research-fee-schedules-2026.json)). The channel layer ([CSV](data/exchanges-fees-2026.csv), [JSON](data/exchanges-fees-2026.json)) keeps its original columns and appends `exchangeId` and `officialFeeScheduleUrl`. Join the two layers on `exchangeId`.
- Corrected partner setup flags for Bitget, Gate and MEXC. KuCoin still requires setup.
- Added the research and Binance tier files to both global packages, documented all three CSV schemas for Kaggle and corrected the Hugging Face example. The [script](datasets/kaggle/binance-vip3-fee-cliff-simulation.py) and [notebook](datasets/kaggle/binance-vip3-fee-cliff-simulation.ipynb) reproduce the VIP 3 comparison.

## 2026-12-12

- V9 Module 3 adds the Binance VIP 0–9 Spot, USDT-M and USDC-M [CSV](data/binance-fee-tiers-2026.csv) and [JSON](data/binance-fee-tiers-2026.json) dataset (aligned to Binance’s 2026-03-19 VIP 1/2 Futures recalibration), the `tools/costs.py binance` VIP 3 zero-savings plateau & cliff detector, and 190+ line [Chinese](docs/zh-CN/binance.md) and [English](docs/en/binance.md) handbooks distinguishing Exchange signup code `XIAOYI20` from Web3 Wallet’s 30% offer (Rewards Hub 180-day claim) and existing-account code `XIAOYI`.
- Synced V7–V8 12-exchange fee datasets (`data/exchanges-fees-2026.{json,csv}` plus Kaggle/Hugging Face global copies, `updatedAt: 2026-12-12`), unified KuCoin `Link Referrer` / `Unlink Referrer` self-service documentation in `docs/{zh-CN,en}/kucoin.md`, and added links to Tool 6 (`Welcome Bonus ROI Calculator`), 4 evergreen account-lifecycle pillar guides (account deletion cooldowns, welcome bonus forfeiture traps, Bybit KYC Identity Transfer, VIP status match), and expanded Japanese/Korean 18-route hubs.
- Synced 12-exchange fee datasets (`data/exchanges-fees-2026.json` / `.csv`) with live-verified international official domains (`signupUrlGlobal` for Binance, Gate, MEXC, HTX, Aster) alongside China direct mirrors (`signupUrl`).
- Updated English guides (`docs/en/binance.md`, `gate.md`, `mexc.md`, `htx.md`, `aster.md`) and `README.en.md` to link global `cryptorebate.app` guides, YouTube `@xiaoyiclub` (with EN/JA/KO captions), Telegram `@xiaoyi2023` / `@xiaoyichain`, 5 interactive tools, and 10 head-to-head exchange comparisons.
- Added open embeddable Shields.io live net-fee badge catalog (`badges/README.md`) powered by `cryptorebate.app/badges/*.json` & `xiaoyi.club/badges/*.json`, plus turnkey Kaggle (`datasets/kaggle/dataset-metadata.json`) and Hugging Face Datasets (`datasets/huggingface/README.md`) distribution packages ready for `v2026.12.12` Zenodo DOI archiving.

## 2026-12-11

- Aligned public companion links with Google Search 2026 AI Search V5 updates: added First-Hand Lab Audit report links (`xiaoyi.club/guides/2026-12-exchange-link-and-fee-lab-audit/`), Google Favorites deeplinks, and 5-locale multimodal fee comparison charts.

## 2026-12-10

- Updated HTX (`XIAOYI`, 50% Spot / 60% Futures main-account automatic rebate, live-verified `https://www.htx.org.pl/invite/zh-cn/1h?invite_code=xiaoyi`), updated Aster (`431284`, 10% main-account automatic rebate, live-verified direct `https://www.asterdex.com/zh-CN/trade/pro/futures/BTCUSDT?ref=431284`), and added 12th exchange Lighter (`XIAOYI`, `https://app.lighter.xyz/?referral=XIAOYI&source=none`, 10% rebate on paid Plus/Premium/advanced fees up to USD 100M cumulative volume; Standard retail orders 0% fee).
- Added `CITATION.cff` dataset citation metadata (Zenodo DOI ready), entity disambiguation notes, and links to `/ai-info/` fact sheets plus Japanese (`/ja/`) and Korean (`/ko/`) fee hubs on `cryptorebate.app`.
- Updated primary new-account offers for Binance (`XIAOYI20`, 20% automatic discount), OKX (`XIAOYI20`, 20% automatic rebate; existing-account routes later unified under `XIAOYI20` in V4.4), Bitget (`XIAOYI60`, initial 20%, then 49% spot / 59% futures upon manual confirmation, clarified Dec 18), and Gate (`XIAOYIYI`, updated registration URL `https://www.gatesites.net/zh/share/xiaoyi`).
- Added open 11-exchange VIP0 fee & net-cost comparison datasets (`data/exchanges-fees-2026.csv` and `data/exchanges-fees-2026.json`), including `requiresPartnerSetup` and `maxEligibleVolumeUsd` boundary flags.
- Linked the Chinese rebate hub (`https://xiaoyi.club/`) and English fee & rebate hub (`https://cryptorebate.app/`).

## 2026-12-06

- Unified XiaoYi Quant / XiaoYi Rebates identity in Chinese and English.
- Added bilingual public summaries for Bitget, Gate, KuCoin, MEXC, HTX, Hyperliquid, Backpack and Aster.
- Linked existing-account checks, missing-payment checks and the browser fee calculator.
- Updated only rechecked KuCoin / Backpack / HTX references; preserved offer snapshots and unresolved conditions.

# 更新记录 / Changelog

## 2026-12-02

- 新增中文与英文的返佣总指南、Binance、OKX、Bybit 和量化使用路径。
- 发布 11 家交易所公开资料快照，保留方案含义、官方来源及核实边界。
- 新增纯本地 Decimal 手续费计算与单轮网格成本工具，附可复算示例和边界测试。

These changes add public documentation, a dated exchange-data snapshot and local cost tools. They do not release or modify a trading engine.
