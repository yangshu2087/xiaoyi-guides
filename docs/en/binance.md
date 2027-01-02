# Binance fees, VIP tiers and referral rebates

[简体中文](../zh-CN/binance.md) · [CryptoRebate](https://cryptorebate.app/exchanges/binance/) · [XiaoYi Chinese guide](https://xiaoyi.club/exchanges/binance/)

Fee snapshot dated 2026-12-28 · [Download CSV](../../data/binance-fee-tiers-2026.csv) · [Download JSON](../../data/binance-fee-tiers-2026.json) · [Field definitions](../../data/README.md)

**Moving from VIP 2 to VIP 3 hits a Futures taker zero-savings plateau.** Under Binance’s fee schedule effective 2026-03-19, a USDT-M VIP 2 trader with BNB and a 20% rebate already pays **0.0288%** net taker—identical to VIP 3’s **0.0288%** after referral cutoff (`0.00%` taker savings despite 5× volume `$50M vs $10M` and 4× BNB `100 vs 25`). USDC-M likewise plateaus at **0.02304%**, while Spot falls from 0.0600% to 0.0450% (-25.00%).

**Regular tiers, not a status match.** [Futures VIP 1/2/3](https://www.binance.com/en/support/announcement/detail/4f379b9ab6314eff8fe02babfe255825) require $5M/$10M/$50M in 30 days plus 5/25/100 BNB, respectively. Trials require separate confirmation.

**Promotion is separate.** [Referral Pro](https://www.binance.com/en/support/faq/detail/6233094e540b4ea4ac50387d1518911b) uses 20/30/41/50% for Spot and Margin and 10/30/40/50% for Futures. The inviter must open Futures first. Commissions normally convert hourly to USDC and reach Spot within six hours of generation.

## **Brand Entity Disambiguation**

These are XiaoYi’s published offers. Binance sets program eligibility. Confirm the code, rate and activation status in your own account.

| Where to apply | Official XiaoYi code | Offer and eligibility |
| --- | --- | --- |
| [New Binance Exchange account](https://www.binance.com/en/join?ref=XIAOYI50) | **`XIAOYI50`** | XiaoYi’s current Exchange code (legacy official code `XIAOYI20` remains valid), Exchange dashboard invitee allocation, subject to account eligibility: **Spot 20% + Futures 20% automatic rebate** (VIP 0–2 eligible net fees; **both Spot and Futures stop receiving rebates at VIP 3+**; channel observation **every 1–3 hours UTC+8**, not a deadline, separate from XiaoYi’s 10 USDT manual-payout floor). |
| [Binance Web3 Wallet / Alpha](https://web3.binance.com/referral?ref=XIAOYI50) | **`XIAOYI50`** | **Up to 30% fee discount** (10% base + 0–20% inviter share) for eligible new and existing Binance users without a bound Wallet code (independent of the Exchange VIP 3 cutoff). Rewards must be **claimed manually in Rewards Hub within 180 days** (unclaimed rewards may be revoked). |
| Existing Exchange account rebind, reactivation or Helper program (40%+) | **`XIAOYI50`** | All Binance entries are unified under **`XIAOYI50`**. Check the applicable route first. Manual partner payouts below 10 USDT per month are unpaid; this threshold applies only to the manual arrangement. |

**Reviewed 2026-12-28. Do not reuse `555BN` from earlier posts.**

Duration and settlement basis: standard retail Tier 0 referrers earn Futures commissions for 12 months from the day the invitee opens a Futures account.
Under the [Referral Pro FAQ](https://www.binance.com/en/support/faq/detail/6233094e540b4ea4ac50387d1518911b), waiving the 12-month Futures cap is **conditional** on the inviter maintaining a **≥ 30% Futures commission tier across Binance’s quarterly evaluations** (not an unconditional lifetime guarantee). Eligible referral kickbacks are calculated on net fees after deducting applicable market-maker rebates and converted to USDC hourly by default and credited to Spot within **6 hours of commission generation**, not execution.
The inviter’s quarterly commission tier and the trader’s VIP level are separate. **Both Spot and Futures Exchange referral rebates stop at VIP 3 and above** (Web3 Wallet is independent); this model sets Exchange referral rebates to 0% at VIP 3+.

## 2025–2026 official policy timeline

| Date | Binance policy | What to check |
| --- | --- | --- |
| 2025-08-01 | [Referral Pro and Affiliate structure update](https://www.binance.com/en/support/announcement/detail/cd17b963330c47e189e374cf8d845102) | Qualifying Futures referrers can earn commissions beyond the standard 12 months. |
| 2025-10-25 | Referral Pro introduced a Futures kickback of up to 20% | Qualifying Affiliates retain the time-limit exemption. Check the share set for your link. |
| 2025-12-10 | [USDC-M perpetual promotion](https://www.binance.com/en/support/announcement/detail/03180947641b414ebcb9a6c407fe80e2) | Maker 0.0000% for VIP 0–9, Regular taker 0.0400%. Check that the promotion still applies. |
| 2026-03-19 | [VIP 1–3 BNB & Futures VIP 1/2 fee recalibration](https://www.binance.com/en/support/announcement/detail/4f379b9ab6314eff8fe02babfe255825) | Expanded Futures referral through VIP 2, cut VIP 1–3 BNB thresholds to 5/25/100 BNB, and recalibrated USDT-M VIP 1/2 base rates to `0.018%/0.050%` and `0.016%/0.040%` (USDC-M taker `0.040%/0.032%`), turning VIP 3 into a 0.00% taker zero-savings plateau. |
| 2026-03-24 | [Inactive-user recall](https://www.binance.com/en/support/faq/detail/a502d59af1f74566a983a6a011aec371) | Account-age (> 90 days) and inactivity windows shortened from 180 to 90 days. |
| 2026-07-01 | [European Economic Area (EEA) exclusion](https://www.binance.com/en/support/faq/detail/d06a66559cdd4185aea360752405633e) | The exclusion covers the entire Exchange referral program, for both referrers and invitees. |
| 2026-09-28 | [Affiliate existing-account rebind FAQ](https://www.binance.com/en/support/faq/detail/185520b0cb3d43d2a1ab0d12ba223d35) | Binance checks eligibility before assessing $150k of qualifying volume within 30 days of application. |

## How the fee discounts multiply

A maker adds liquidity to the order book. A taker consumes available liquidity.
A limit order can execute immediately as a taker. Use the role recorded for each fill when reconciling a partially filled order.

**Net rate = base rate × (1 − BNB discount) × (1 − effective rebate)**.
The Regular examples below assume sufficient BNB, an active fee-payment setting and full eligibility for the advertised rebate.

| Market | Calculation | Net fee per side |
| --- | --- | --- |
| Spot maker or taker | 0.10% × 0.75 (BNB 25%) × 0.80 (XIAOYI50 20%) | 0.0600% |
| USDT-M Futures maker / taker | 0.02% / 0.05%, each × 0.90 (BNB 10%) × 0.80 (rebate 20%) | 0.0144% / 0.0360% |
| USDC-M perpetual maker | 0.0000% × 0.90 × 0.80 | 0.0000% |
| USDC-M perpetual taker | 0.0400% × 0.90 × 0.80 | 0.0288% |

For each $100 of base Spot fees, BNB saves $25. The 20% rebate on the remaining $75 saves another $15. That totals **40%** off. Adding the percentages to claim 45% overstates the saving.
The USDT-M taker example of 0.0360% is below the Bybit example of 0.03685% in the [12-exchange comparison](../../data/exchanges-fees-2026.csv).
This comparison covers trading fees under the stated offers. Funding, spreads, slippage and the cost of holding BNB are separate.

## The VIP 3 Futures zero-savings plateau across three markets

These are net rates after BNB using Binance’s 2026-03-19 recalibrated schedule. Spot and USDT-M show maker / taker. The USDC-M promotion has zero maker fees at every tier.
The calculation includes a 20% referral rebate through VIP 2. At VIP 3–9 only the BNB discount remains.

| Tier | Rebate | Spot maker / taker | USDT-M maker / taker | USDT-M taker vs VIP 2 | USDC-M taker |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regular (VIP 0) | 20% | 0.0600% / 0.0600% | 0.0144% / 0.0360% | +25.00% | 0.0288% |
| VIP 1 | 20% | 0.0540% / 0.0600% | 0.01296% / 0.0360% | +25.00% | 0.0288% |
| VIP 2 | 20% | 0.0480% / 0.0600% | 0.01152% / **0.0288%** | **0.00%** | **0.02304%** |
| VIP 3 | 0% | 0.0300% / 0.0450% | 0.0108% / **0.0288%** | **0.00% (plateau)** | **0.02304%** |
| VIP 4 | 0% | 0.0300% / 0.0390% | 0.0090% / **0.0270%** | -6.25% | 0.01485% |
| VIP 5 | 0% | 0.01875% / 0.02325% | 0.0072% / **0.0243%** | -15.63% | 0.01341% |

- At USDT-M VIP 1, base fees are 0.0180% / 0.0500% (**0.01296% / 0.0360%** after BNB 10% + 20% rebate). At VIP 2, base fees are 0.0160% / 0.0400% (**0.01152% / 0.0288%** net).
- At VIP 3, base fees are 0.0120% / 0.0320%, and referral rebates drop to 0%, leaving **0.0108% / 0.0288%** after BNB 10%—**0.00% taker savings** vs VIP 2 despite requiring 5× futures volume ($50M vs $10M) and 4× BNB (100 vs 25 BNB). VIP 4 (`0.0270%`, `-6.25%`) is the first tier with a lower net taker rate than VIP 2.
- USDC-M shows the same plateau: VIP 2 is 0.0320% × 0.90 × 0.80 = **0.02304%**, tying VIP 3 at 0.0256% × 0.90 = **0.02304%** (`0.00%` taker savings).
- Policy context: prior to 2026-03-19, Binance Futures referrals only covered up to VIP 1; on 2026-03-19 Binance expanded Futures referrals to VIP 2 while setting USDT-M VIP 2 base taker to `0.0400%` (and USDC-M to `0.0320%`), creating the exact `0.0288%` / `0.02304%` (`0.00%` savings) VIP 3 taker plateau.
- Spot VIP 3 at 0.0450% is cheaper than VIP 2 at 0.0600%. The change is **-25.00%**, so there is no Spot plateau or cliff.

### Reproduce the comparison from the repository root

```sh
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20
```

Check that `effectiveRebatePercent` drops from 20 to 0 while `netTakerPercent` stays at `0.0288`, matching `vip2ReferenceNetTakerPercent`.
The tool sets `vip3CliffTriggered` whenever VIP ≥ 3 and the net taker rate is **≥** VIP 2 under the same settings (zero-savings plateau or inversion).
Remove `--bnb` to model payment without BNB. Switch to `spot` or `usdc-m` for the other markets. See the [tool guide](../../tools/README.en.md).

### Spot volume and BNB requirements

Binance [reduced the VIP 1–3 BNB requirements on 2026-03-19](https://www.binance.com/en/support/announcement/detail/4f379b9ab6314eff8fe02babfe255825). The earlier figures help identify older schedules.
The Spot trading route considers 30-day volume and holdings together. Paying fees with BNB is a separate setting.

| Tier | 30-day Spot volume (USD) | Previous BNB | Revised BNB | Base maker / taker |
| --- | ---: | ---: | ---: | ---: |
| Regular | < 1,000,000 | 0 | 0 | 0.1000% / 0.1000% |
| VIP 1 | ≥ 1,000,000 | ≥ 25 | ≥ 5 | 0.0900% / 0.1000% |
| VIP 2 | ≥ 5,000,000 | ≥ 100 | ≥ 25 | 0.0800% / 0.1000% |
| VIP 3 | ≥ 20,000,000 | ≥ 250 | ≥ 100 | 0.0400% / 0.0600% |
| VIP 4 | ≥ 75,000,000 | ≥ 500 | ≥ 500 | 0.0400% / 0.0520% |
| VIP 5 | ≥ 150,000,000 | ≥ 1,000 | ≥ 1,000 | 0.0250% / 0.0310% |
| VIP 6 | ≥ 400,000,000 | ≥ 1,750 | ≥ 1,750 | 0.0200% / 0.0290% |
| VIP 7 | ≥ 800,000,000 | ≥ 3,000 | ≥ 3,000 | 0.0190% / 0.0280% |
| VIP 8 | ≥ 2,000,000,000 | ≥ 4,500 | ≥ 4,500 | 0.0160% / 0.0250% |
| VIP 9 | ≥ 4,000,000,000 | ≥ 5,500 | ≥ 5,500 | 0.0110% / 0.0230% |

Other VIP programs may also determine your tier. Enter the level shown in your account. The calculator does not predict qualification.

## Binance Web3 Wallet 30% and Alpha guide

If your Exchange account already has a referrer and cannot be rebound, check Binance Wallet separately. A Wallet code leaves the Exchange referral relationship unchanged.

1. Sign in with your own Binance account and open the [Web3 Wallet referral page](https://web3.binance.com/referral?ref=XIAOYI50).
2. Check that you have never bound a Wallet referral code. New and existing Binance users can qualify. A confirmed Wallet code cannot be replaced.
3. Verify **`XIAOYI50`** and the displayed 30% before confirming. The default 10% and inviter’s 20% share apply to the same eligible Wallet fee.
4. Check the client, token category and fee breakdown in the swap preview (not every Alpha trade charges 0.01%).
5. Rewards are **not auto-deposited** to your wallet at T+1: per the [Web3 Wallet referral terms](https://www.binance.com/en/support/faq/detail/68e304ad69744396a4cd0cfe64b2ba53), you must **claim rewards manually in Binance Wallet Rewards Hub within 180 days**, or unclaimed rewards may be revoked.

| Eligible Wallet transaction (by client & pair) | Base service fee | Net rate (30% off) | Net cost per $1,000 |
| --- | ---: | ---: | ---: |
| Alpha charged web/eligible pairs | 0.01% | 0.007% | $0.07 |
| Eligible App stablecoin Alpha swaps | 0% (fee-free) | 0% (no rebate) | $0.00 |
| Standard DEX Swap for other charged tokens | 0.5% | 0.35% | $3.50 |

Per the [Binance Wallet fee FAQ](https://www.binance.com/en/support/faq/detail/87cbb1ca0df34a348eaecb73c26167d7), Alpha service fees vary by client and pair, and 0%-fee swaps generate no rebate. Network costs, liquidity pool fees and slippage are separate. Check the [Wallet program FAQ](https://www.binance.com/en/learn/binance-wallet-referral-program) and the transaction preview.

## Three routes for existing Exchange accounts

Check your main account for a current referrer first. An established referral generally cannot be removed or changed. Each route has its own qualification test.

### 1. Unused account within 30 days of registration

- Within 30 days of signup (check the exact cutoff on day 30), main account only, no referrer, deposits or trades.
- Your identity details must not have been used on another account in the preceding 180 days. Binance also checks for abnormal activity.
- Use the post-registration binding option in the [Referral Pro FAQ](https://www.binance.com/en/support/faq/detail/6233094e540b4ea4ac50387d1518911b) to check your eligibility.

### 2. Affiliate rebind for a verified, low-activity main account

- You need no existing referrer and total volume below $5,000 over the previous 90 days. Both parties must pass identity verification. Regional and compliance checks apply.
- Open the Affiliate’s application link, review `XIAOYI50` and submit it yourself. Track approval separately from submission.
- The 30-day assessment starts on submission day. Binance requires $150,000 of qualifying main-account volume across Spot, Futures, Convert, Margin and copy trading.
- Sub-account and zero-fee pair volume are excluded. The bStocks 3x multiplier does not apply. Check progress against the [rebind rules](https://www.binance.com/en/support/faq/detail/185520b0cb3d43d2a1ab0d12ba223d35). Avoid taking extra risk to reach the threshold.

### 3. Reactivation after 90 days of inactivity

- The account must be strictly **older than 90 days (> 90 days)**, have no previous referrer and have no trading or product use in the past 90 days.
- Sign in through the Affiliate’s eligible recall link, verify `XIAOYI50` and confirm the relationship yourself. Typing the code alone cannot complete recall.

## Regional eligibility and regulatory boundaries

- **European Economic Area (EEA)** accounts registered in EEA countries have been excluded from the entire Exchange referral program since **2026-07-01**. This covers commissions and rebates across new accounts, rebinds and recall.
- **Japan** residents should check the [local terms of Binance Japan](https://www.binance.com/ja/terms), the FSA-licensed exchange. Of the markets compared here, only Spot applies locally. Binance Global Futures and other derivatives are unavailable through that local offering.
- **Hong Kong (HK)** residency of the invitee excludes both parties from commissions. **Singapore (SG)** residents cannot participate in either role.
- **United Kingdom (UK)** retail users face restrictions on trading incentives. The **United States (US)** is restricted for global Affiliate promotions. Local platform terms are separate.
- Review the [regional exclusions](https://www.binance.com/en/support/faq/detail/d06a66559cdd4185aea360752405633e) and [restricted countries guide](https://www.binance.com/en/support/faq/detail/4e65bc209c08424f85fec35accb0c8b0). Language, mirror domains and link accessibility do not change eligibility.

## Sub-accounts, API trading and zero-fee pairs

- Reconcile sub-account fees and rebates separately. Sub-account volume does not count toward the main account’s rebind assessment.
- For quantitative trading via API, match fills by market, trade ID, timestamp and fee asset. Check the actual maker/taker role, BNB deduction and rebate entry.
- The Referral Lite $100 trading fee voucher excludes API trades. Check ordinary referral eligibility under the relevant product terms.
- Zero-fee pairs generate no rebate on free fills. If only one side is free, calculate rebates on the fees actually charged.
- If a statement already reflects a discount, use the [paid-fee calculator](../../tools/README.en.md) on the remaining eligible fees to avoid double counting.

## FAQ

**1. Can I combine Spot 20% and Futures 20% into 40%?** Each applies only to eligible fees in its own market. A fill counts once.

**2. Why did I pay full fees despite holding BNB?** Check the fee-payment switch for that market, the available balance and the fee asset on the fill.

**3. Does upgrading to VIP 3 save Futures taker fees?** Under the 2026-03-19 schedule with BNB + 20% rebate, USDT-M (`0.0288%`) and USDC-M (`0.02304%`) net taker rates at VIP 3 tie VIP 2 (`0.00%` savings plateau), while Spot drops from 0.0600% to 0.0450%.

**4. How do I model no referral rebate?** Pass `--rebate-percent 0`. The VIP 2 reference will also use zero, making VIP 3 cheaper than VIP 2.

**5. Why is VIP 1 more expensive than VIP 2 without a warning?** The warning only covers VIP ≥ 3 accounts whose referral cutoff leaves net taker fees flat (zero-savings plateau) or higher than VIP 2.

**6. Can I use a Wallet code if Exchange rebind is unavailable?** Check `XIAOYI50` separately if you have never bound a Wallet code and local rules permit it.

**7. Are Wallet rewards auto-deposited at T+1?** No. You must **claim them manually in Binance Wallet Rewards Hub within 180 days**, or unclaimed rewards may be revoked.

**8. Does the 10 USDT minimum apply to automatic rebates?** No. Only the partner’s manual monthly payout has this threshold.

**9. Can I apply the new rate immediately after submitting a rebind?** Wait for confirmed attribution and check eligible fills from the effective time.

## Deep-dive guides, tools and official sources

[CryptoRebate Binance guide](https://cryptorebate.app/exchanges/binance/) · [XiaoYi Chinese guide](https://xiaoyi.club/exchanges/binance/) · [Back to the rebate guide](rebates.md)

- [Futures referral eligibility and duration](https://cryptorebate.app/guides/binance-futures-referral-rebate-rules-2026/)
- [VIP fee schedule and rebate cliff calculations](https://cryptorebate.app/guides/binance-vip-fee-schedule-rebate-cliff-math/)
- [Existing-account rebind and reactivation](https://cryptorebate.app/guides/binance-existing-account-referral-rebind-guide/)
- [Web3 Wallet referral and Alpha fees](https://cryptorebate.app/guides/binance-web3-wallet-referral-alpha-fee-guide/)
- [Quant API fees and attribution rules](https://cryptorebate.app/research/quant-api-fees/)

[Existing-account checker](https://cryptorebate.app/tools/old-account-checker/) · [Rebate truth checker](https://cryptorebate.app/tools/rebate-truth-checker/) · [Fee calculator](https://cryptorebate.app/tools/fee-calculator/)

See the Binance [Spot fee schedule](https://www.binance.com/en/fee/trading) and [Futures fee schedule](https://www.binance.com/en/fee/futureFee). Sign in to confirm pair-specific rates and promotion dates.
For eligibility, consult [Referral Pro](https://www.binance.com/en/support/faq/detail/6233094e540b4ea4ac50387d1518911b), the [Wallet referral announcement](https://www.binance.com/en/support/announcement/detail/59d3a1816eb94e4b9f7991d5217dc6dc) and [regional rules](https://www.binance.com/en/support/faq/detail/d06a66559cdd4185aea360752405633e).
