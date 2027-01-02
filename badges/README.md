# Live Crypto Exchange Net-Fee Badges (Shields.io Embed)

Quant developers, trading bot authors, and tutorial writers can embed **live, auto-updated VIP-0 net futures taker fee badges** directly in any GitHub `README.md`, documentation site, or blog post.

All badge endpoints are served as static JSON from the [English](https://cryptorebate.app/badges/summary.json) and [Chinese](https://xiaoyi.club/badges/summary.json) sites, updated automatically whenever `data/exchanges-fees-2026.json` changes. Zero tracking scripts, MIT-licensed open data.

The Bitget badge models 60% on eligible futures fees after confirmed manual setup (at the initial 20% rebate, 0.06% base gives 0.048%). The MEXC badge shows both manual futures tiers: 0.016% at the automatic 20% rebate, then 0.006% after the 70% tier activates. Spot and futures API orders are excluded. The HTX badge models up to 60% futures after partner confirmation.

## Quick Copy-Paste Markdown Badges (English)

| Exchange | Live Badge Preview | Markdown Snippet |
| :--- | :--- | :--- |
| **12-Exchange Summary** | `12 Exchanges · 4%–70% if eligible` | `[![Crypto Exchange Net Fees 2026](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/summary.json)](https://cryptorebate.app/)` |
| **Binance** | `Binance Futures Net · 0.040% (-20%)` | `[![Binance Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/binance.json)](https://cryptorebate.app/exchanges/binance/)` |
| **OKX** | `OKX Futures Net · 0.040% (-20%)` | `[![OKX Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/okx.json)](https://cryptorebate.app/exchanges/okx/)` |
| **Bybit** | `Bybit Futures Net · 0.03685% (-33%)` | `[![Bybit Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/bybit.json)](https://cryptorebate.app/exchanges/bybit/)` |
| **Bitget** | `Bitget · 0.048% initial · 0.024% after manual setup` | `[![Bitget Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/bitget.json)](https://cryptorebate.app/exchanges/bitget/)` |
| **Gate** | `Gate Futures Net · ≥0.015% (-70%)` | `[![Gate Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/gate.json)](https://cryptorebate.app/exchanges/gate/)` |
| **MEXC** | `MEXC Futures Net · 0.016% initial · 0.006% after adjustment` | `[![MEXC Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/mexc.json)](https://cryptorebate.app/exchanges/mexc/)` |
| **KuCoin** | `KuCoin Futures Net · ≥0.021% (-65%)` | `[![KuCoin Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/kucoin.json)](https://cryptorebate.app/exchanges/kucoin/)` |
| **HTX** | `HTX Futures Net · ≥0.024% (-60%)` | `[![HTX Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/htx.json)](https://cryptorebate.app/exchanges/htx/)` |
| **Hyperliquid** | `Hyperliquid Perp Net · 0.0432% (-4%)` | `[![Hyperliquid Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/hyperliquid.json)](https://cryptorebate.app/exchanges/hyperliquid/)` |
| **Backpack** | `Backpack Futures Net · 0.0325% (-35%)` | `[![Backpack Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/backpack.json)](https://cryptorebate.app/exchanges/backpack/)` |
| **Aster DEX** | `Aster Perp Net · 0.036% (-10%)` | `[![Aster Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/aster.json)](https://cryptorebate.app/exchanges/aster/)` |
| **Lighter** | `Lighter · Standard regular 0% · Advanced 0.0252%` | `[![Lighter Net Fee](https://img.shields.io/endpoint?url=https://cryptorebate.app/badges/lighter.json)](https://cryptorebate.app/exchanges/lighter/)` |

## 中文徽章（适合知乎 / 量化教程 / 中文开源项目 README）

```markdown
[![12家交易所适用返佣范围](https://img.shields.io/endpoint?url=https://xiaoyi.club/badges/summary.json)](https://xiaoyi.club/)
[![币安合约折后净费率](https://img.shields.io/endpoint?url=https://xiaoyi.club/badges/binance.json)](https://xiaoyi.club/exchanges/binance/)
[![OKX合约折后净费率](https://img.shields.io/endpoint?url=https://xiaoyi.club/badges/okx.json)](https://xiaoyi.club/exchanges/okx/)
[![Bitget合约折后净费率](https://img.shields.io/endpoint?url=https://xiaoyi.club/badges/bitget.json)](https://xiaoyi.club/exchanges/bitget/)
```

## Direct JSON API (Zero Auth, CORS Enabled)

- Full 12-exchange dataset (Global URLs): `https://cryptorebate.app/data/exchanges-fees-2026.json`
- Full 12-exchange CSV: `https://cryptorebate.app/data/exchanges-fees-2026.csv`
- Chinese mirror dataset: `https://xiaoyi.club/data/exchanges-fees-2026.json`
