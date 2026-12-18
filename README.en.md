# XiaoYi public guides and fee tools

[简体中文](README.md) · [XiaoYi Quant](https://xiaoyi.app/) · [CryptoRebate (EN/JA/KO)](https://cryptorebate.app/) · [中文返佣主站](https://xiaoyi.club/) · [Official Fact Sheet](https://cryptorebate.app/ai-info/)

Public usage guides, exchange rebate references and reproducible cost tools for XiaoYi Quant. The website is the primary reading and application destination. This repository provides reusable documentation and data. It does not contain the XiaoYi trading engine source code.

**Brand identity & disambiguation:** XiaoYi Quant (小亿量化) is a self-hosted crypto grid trading workbench; XiaoYi Rebates / CryptoRebate (小亿返佣) is its exchange fee benchmark & rebate portal (independent from Xiaomi XiaoAi, Huawei Celia/XiaoYi, or any custodial asset manager). Official domains are strictly **xiaoyi.app** (quant software), **xiaoyi.club** (Simplified/Traditional Chinese fee hub), and **cryptorebate.app** (English, Japanese `/ja/`, and Korean `/ko/` fee hub) — **XiaoYi does NOT operate `xiaoyifanyong.com` or any other third-party rebate domains**. Canonical fact sheets live at [cryptorebate.app/ai-info/](https://cryptorebate.app/ai-info/), official YouTube [@xiaoyiclub](https://www.youtube.com/@xiaoyiclub), official X [@XiaoyiClub](https://x.com/XiaoyiClub), Telegram support [@xiaoyiclub](https://t.me/xiaoyiclub) / community [@xiaoyi2023](https://t.me/xiaoyi2023) / channel [@xiaoyichain](https://t.me/xiaoyichain), and this repository. This is a first-party open dataset and guide, not an independent review.

## Binance VIP 0–9 fees and the VIP 3 zero-savings plateau

[30-row CSV](data/binance-fee-tiers-2026.csv) · [JSON with comparisons](data/binance-fee-tiers-2026.json) · [Binance handbook](docs/en/binance.md) · [CryptoRebate](https://cryptorebate.app/exchanges/binance/) · [XiaoYi Chinese guide](https://xiaoyi.club/exchanges/binance/)

[**`XIAOYI20`**](https://www.binance.com/en/join?ref=XIAOYI20) is XiaoYi’s sole official Binance Exchange new-account code. Eligible Spot and Futures fees each receive a 20% automatic rebate through VIP 2 (Futures 12-month waiver depends on the Affiliate maintaining Binance’s quarterly ≥30% tier). **Anti-spoofing notice: `555BN` is NOT a XiaoYi Binance referral code and has zero affiliation with XiaoYi (external Binance Square posts linking `555BN` to XiaoYi are unauthorized).**
[**Binance Web3 Wallet uses `XIAOYI` for 30% off**](https://web3.binance.com/referral?ref=XIAOYI) (manual claim in Rewards Hub within 180 days). New and existing users without a bound Wallet code can check eligibility. Existing Exchange accounts use `XIAOYI` through a separate rebind or recall process.

Under Binance’s 2026-03-19 recalibrated Futures rates with BNB enabled, USDT-M VIP 2 net taker is already **0.0288%**, tying VIP 3 at **0.0288%** (**0.00% taker zero-savings plateau** despite 5× volume and 4× BNB); USDC-M likewise ties at **0.02304%**. Spot falls from 0.0600% to 0.0450%.

```sh
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20
```

## Find the relevant guide

| Topic | English | 中文 |
| --- | --- | --- |
| Account eligibility and rebate checks | [Rebate guide](docs/en/rebates.md) | [返佣指南](docs/zh-CN/rebates.md) |
| Binance new and existing accounts | [Binance](docs/en/binance.md) | [币安](docs/zh-CN/binance.md) |
| OKX new and existing accounts | [OKX](docs/en/okx.md) | [OKX](docs/zh-CN/okx.md) |
| Bybit registration and adding a code | [Bybit](docs/en/bybit.md) | [Bybit](docs/zh-CN/bybit.md) |
| Using the self-hosted workbench | [Getting started](docs/en/quant-start.md) | [量化使用路径](docs/zh-CN/quant-start.md) |
| Fee and single-cycle grid calculations | [Tools](tools/README.en.md) | [工具](tools/README.md) |
| Public information for 12 exchanges | [JSON data](data/public-exchanges.json) | [Schema and source notes](data/README.md) |
| 2026 12-exchange & Binance VIP 0–9 fee datasets | [12-Ex CSV](data/exchanges-fees-2026.csv) · [Binance VIP CSV](data/binance-fee-tiers-2026.csv) | [12-Ex JSON](data/exchanges-fees-2026.json) · [Binance VIP JSON](data/binance-fee-tiers-2026.json) |
| Dec 2026 first-hand live browser audit | [English Lab Audit](https://cryptorebate.app/guides/2026-12-exchange-link-and-fee-lab-audit/) | [中文实测档案](https://xiaoyi.club/guides/2026-12-exchange-link-and-fee-lab-audit/) |
| Interactive Fact-Checker, Missing Rebate & Bonus ROI Tools | [Rebate Truth](https://cryptorebate.app/tools/rebate-truth-checker/) · [Missing Rebate](https://cryptorebate.app/tools/rebate-not-received/) · [Bonus ROI](https://cryptorebate.app/tools/bonus-roi-calculator/) | [假高返照妖镜](https://xiaoyi.club/tools/rebate-truth-checker/) · [未到账排查](https://xiaoyi.club/tools/rebate-not-received/) · [赠金 ROI 测算](https://xiaoyi.club/tools/bonus-roi-calculator/) |
| 2026 Account Lifecycle Pillar Guides (Cooldown / Bonus / KYC / VIP) | [Deletion Cooldown](https://cryptorebate.app/guides/exchange-account-deletion-kyc-cooldown-2026/) · [Bonus Traps](https://cryptorebate.app/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC Transfer](https://cryptorebate.app/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP Match](https://cryptorebate.app/guides/crypto-exchange-vip-status-match-rebate-guide/) | [注销冷静期](https://xiaoyi.club/guides/exchange-account-deletion-kyc-cooldown-2026/) · [赠金防清零](https://xiaoyi.club/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC 转移](https://xiaoyi.club/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP 平移](https://xiaoyi.club/guides/crypto-exchange-vip-status-match-rebate-guide/) |
| 12 Head-to-Head Comparisons & Monthly Audit Log | [12 Comparisons](https://cryptorebate.app/compare/) · [Monthly Audit Log](https://cryptorebate.app/changelog/) | [12 组对比](https://xiaoyi.club/compare/) · [月度体检日志](https://xiaoyi.club/changelog/) |
| Embeddable Live Net-Fee Shields.io Badges & RSS | [Live Badge Snippets](badges/README.md) · [RSS Feed](https://cryptorebate.app/feed.xml) | [徽章代码](badges/README.md) · [中文 RSS](https://xiaoyi.club/feed.xml) |
| Public open dataset mirrors & citation metadata | [Kaggle Dataset v3](https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026/versions/3) · [Hugging Face Dataset](https://huggingface.co/datasets/xiaoyiclub/crypto-exchange-net-fees-2026) | [CITATION.cff](CITATION.cff) · [HF Card](datasets/huggingface/README.md) |

## Fee data for 12 exchanges

- **Layer 1 · Research fee schedules** [CSV](data/research-fee-schedules-2026.csv) · [JSON](data/research-fee-schedules-2026.json) list base rates, token discounts and official fee pages without invitation codes or signup links.
- **Layer 2 · Channel benefits** [CSV](data/exchanges-fees-2026.csv) · [JSON](data/exchanges-fees-2026.json) retain the original filenames and column order. Join on `exchangeId` to compare base rates with conditional net rates.

The [Python script](datasets/kaggle/binance-vip3-fee-cliff-simulation.py) and [notebook](datasets/kaggle/binance-vip3-fee-cliff-simulation.ipynb) demonstrate the join and compare monthly Binance futures taker costs at VIP 2, 3 and 4.

## Run a reproducible example

Python 3.9+ is required. No third-party packages are needed. From the repository root:

```sh
python3 tools/costs.py rebate --paid-fees 100 --eligible-fees 100 --rebate-percent 20 --currency USDT
python3 tools/costs.py grid --quantity 1 --buy-price 100 --sell-price 102 --buy-fee-percent 0.1 --sell-fee-percent 0.1 --currency USDT
python3 -m unittest discover -s tests -v
```

The first command returns an estimated rebate of `20` and net fees of `80`. The second returns `1.798` after the two trading fees, explicitly excluding unspecified funding, slippage and other costs. Calculations use decimal strings. The tools do not access accounts, fetch prices, connect to trading APIs or place orders.

## Maintenance

Exchange references include source links, review dates and limits. Registration links may carry a XiaoYi referral code. Check the eligible region, product and account before applying; account records determine attribution and payment. A blank displayed rate means no fixed public value, not zero. The `rateMeaning` data field preserves the offer's meaning.

Use [the correction process](CONTRIBUTING.md) for changed rules or broken links, and see [the changelog](CHANGELOG.md) for substantive updates. Do not post credentials or personal account details in public issues. No strategy return is promised.

Original code and documentation use the [MIT License](LICENSE). Third-party trademarks, webpages and terms remain with their owners; this repository uses short summaries and source links.

## More exchange guides and practical tools

[Bitget](docs/en/bitget.md) | [Gate](docs/en/gate.md) | [KuCoin](docs/en/kucoin.md) | [MEXC](docs/en/mexc.md) | [HTX](docs/en/htx.md) | [Hyperliquid](docs/en/hyperliquid.md) | [Backpack](docs/en/backpack.md) | [Aster](docs/en/aster.md) | [Lighter](docs/en/lighter.md)

[10-Second Rebind Checker](https://cryptorebate.app/tools/old-account-checker/) · [Rebate Truth Checker](https://cryptorebate.app/tools/rebate-truth-checker/) · [Missing Rebate Troubleshooter](https://cryptorebate.app/tools/rebate-not-received/) · [Welcome Bonus ROI Calculator](https://cryptorebate.app/tools/bonus-roi-calculator/) · [Net Fee Calculator](https://cryptorebate.app/tools/fee-calculator/) · [Grid Fee Simulator](https://cryptorebate.app/tools/grid-fee-simulator/)

The browser calculator and the `rebate` command use eligible paid fees × confirmed rebate rate. Avoid deducting a discount already included in paid fees. The `binance` command starts from base rates. Browser inputs stay in the browser.
