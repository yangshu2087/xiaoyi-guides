# Hyperliquid: referral attribution and fee checks

[English](../en/hyperliquid.md) · [简体中文](../zh-CN/hyperliquid.md)

XiaoYi Quant (小亿量化) maintains this public summary for XiaoYi Rebates / CryptoRebate. [English Hyperliquid Guide](https://cryptorebate.app/exchanges/hyperliquid/) · [Chinese Guide](https://xiaoyi.club/exchanges/hyperliquid/).

Document updated: 2027-01-02. Direct registration: [Open Hyperliquid with code XIAOYI](https://app.hyperliquid.xyz/join/XIAOYI) (**4%** protocol fee discount on the first $25M main-wallet volume). Source-specific review dates appear below; unchanged December 2 references have not been relabeled.

[Fee tiers](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees) use rolling 14-day volume at UTC day end. Spot counts double and sub-account volume counts for tiering, not for sharing the discount. Creating a code requires $10,000 of volume. Referrers earn 10% of discounted fees on the first $1B and can claim over $1 to spot.

[API checks](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint): verify referredBy, activeReferralDiscount and the actual fill fee, which already includes builderFee.

## Before applying

- The official referral page accepts a referral code or invitation link. The 4% fee discount applies to the first USD 25 million in volume; vaults and subaccounts are excluded.

## Existing accounts

Use the main account to check referral attribution and eligible volume. Do not assume an existing referral relationship can be changed.

## Scope and remaining checks

The account’s actual plan, region, product and offer settings determine eligibility. General terms are not proof of approval or payment. The website retains the existing XiaoYi offer; this summary does not change a rate.

## Official references

- [Hyperliquid Official Referrals Documentation](https://hyperliquid.gitbook.io/hyperliquid-docs/referrals) — 2026-12-02 · `current_official_read`

[Existing-account checker](https://cryptorebate.app/tools/old-account-checker/) · [Missing-rebate troubleshooter](https://cryptorebate.app/tools/rebate-not-received/) · [Online net-fee calculator](https://cryptorebate.app/tools/fee-calculator/)
