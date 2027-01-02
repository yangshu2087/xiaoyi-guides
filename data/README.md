# 公开数据字段 / Public data fields

## 12 家交易所的两层数据（2026-12-18）

渠道表保留原 22 列，末尾新增 6 列。研究层沿用原核对日期。空值表示未单独列明，不能按零计算。

- `signupPaused` 为注册入口是否暂停，`false` 表示入口开放，账户资格另行核实。
- `feeTierLabel` 标明费率档位。Lighter 主列采用付费 Advanced 档，合约吃单净费率为 0.0252%。标准档普通订单的 0% 单列在 `standardRegularOrderFeePct`。
- Bitget 的 `initialRebatePct` 为 20%，初始现货和合约吃单净费率 `initialNetSpotTakerPct`、`initialNetFuturesTakerPct` 分别为 0.08% 和 0.048%。联系小亿手动调整并确认后，才按主列的现货 50%、合约 60% 计算。两个阶段不叠加。

每层每家交易所一行，按 `exchangeId` 一一关联。`tier` 沿用目录分组，实际费率档位见 `feeTierLabel`。所有 `Pct` 值均为百分数，`0.05` 表示 0.05%。

1. **纯研究费率（R1 官方基础费率，0% 返佣）** [CSV](research-fee-schedules-2026.csv) · [JSON](research-fee-schedules-2026.json) 记录现货和合约的基础挂单、吃单费率，单列平台币抵扣比例，不含邀请码或注册链接。`officialFeeScheduleUrl` 与 `officialFuturesFeeUrl` 指向全球官方来源，共用费率页时两列相同。缺失/不适用字段（如 `effectiveDate`、`nativeTokenSymbol`）在 CSV 中留空单元格、在 JSON 中写 `null`。`reviewedAt` 为快照核对日期。
2. **渠道权益** [CSV](exchanges-fees-2026.csv) · [JSON](exchanges-fees-2026.json) 保留原有 20 列，末尾追加 `exchangeId`（等于 `id`）和 `officialFeeScheduleUrl`。净吃单费率 = 基础吃单费率 ×（1 − 对应个人返还比例 ÷ 100），未叠加平台币抵扣。Bitget、Gate、KuCoin、HTX 的 `requiresPartnerSetup` 为真（MEXC 自动返佣 20%，调档生效后 70%），缺失/不适用数值字段在 CSV 中留空单元格、在 JSON 中写 `null`。`checkedAt` 保留渠道快照日期。

[Lighter 标准账户普通订单](https://docs.lighter.xyz/trading/trading-fees)费率为 0%，表中使用付费 Advanced 档的 0.004% 挂单和 0.028% 吃单。[MEXC 的 MX 合约抵扣](https://www.mexc.com/learn/article/how-to-use-mx-for-trading-fee-discounts/1)不适用于 API 订单。交易对和地区可能影响实际费率。

从仓库根目录运行 `python3 tools/sync_datasets.py` 可重建 Kaggle 和 Hugging Face 的十份脱敏 ML 镜像文件（含新增的 [VIP/API 资格表](rebate-eligibility-2026.csv) 与 [UTC+8 结算时间表](rebate-settlement-2026.csv)）：通过显式字段白名单自动剥离 `referralCode`、`signupUrl`、`signupUrlGlobal`、`signupPaused`、`partnerPrograms` 及币安顶层推广字段，将镜像中 `binance-fee-tiers-2026` 的 `xiaoyi20RebatePct` 重命名为中性列名 `tierRebatePct`，并对纯英文研究表强制零 CJK 字符、RFC 4180 空单元格与真实 JSON `null` 校验。运行 `python3 datasets/kaggle/binance-vip3-fee-cliff-simulation.py` 可比较两层费率并复算合约费用。

## 公开规则快照

[public-exchanges.json](public-exchanges.json) 是 12 家交易所公开规则与返佣方案快照。官网（`xiaoyi.app` / `xiaoyi.club` / `cryptorebate.app`）为主要办理入口，数据文件不含账户实际归属或到账数据。

| 字段 | 含义 / Meaning |
| --- | --- |
| `referralCode`, `registrationURL` | 官网现有公开邀请码与注册入口；不保证每个地区均可用。 |
| `displayedBenefit`, `displayedRate`, `rateMeaning` | 保留现有方案原文和含义。空比例是未知，MEXC 的 70% 必须确认调档已生效，不是注册自动档。 |
| `catalogNote` | 官网原有方案补充说明；当前账户是否适用须单独确认。 |
| `offerSnapshotDate` | 方案快照日期，不是账户生效日期。 |
| `publicRuleSummaries`, `officialSources` | 双语短摘要、官方来源、适用范围与核实状态。 |
| `reviewedAt` | 指定来源被核对或同日快照的日期，不表示整套规则永久有效。 |
| `accountEligibilityVerified`, `offerActivationVerified`, `paymentVerified` | 均为 false：本资料没有核验任何读者个人账户。 |
| `requiresConfirmation` | 地区、产品、账户及结算方面仍需确认的事项。 |

## Binance VIP 0–9 费率表 / Binance fee tiers

[binance-fee-tiers-2026.csv](binance-fee-tiers-2026.csv) 和 [binance-fee-tiers-2026.json](binance-fee-tiers-2026.json) 是 2026-12-12 的模型快照，并在顶层 `dataLayers` 明确区分 **R1（官方基础费率，0% 返佣）** 与 **R2（显式 20% 条件模拟，VIP 0–2 适用、VIP 3+ 归零）**。
两份文件按现货、USDT-M 合约、USDC-M 永续合约排列，每个市场按 VIP 0–9 升序列出，共 30 行。用 `(market, vipLevel)` 唯一定位一行。
CSV 使用 UTF-8、逗号分隔、首行字段名。JSON 的 `rows` 同序同字段，等级为整数，标志为布尔值，CSV 中写作 `true` 或 `false`。
所有比例都是十进制字符串，单位为百分数，`0.0288` 表示 0.0288%，`20` 表示 20%。读取时保留文本或使用 `Decimal`。

| 字段 | 含义 / Meaning |
| --- | --- |
| `vipLevel`, `tierLabel` | 0 对应 Regular，1–9 对应 VIP 1–9。直接取账户等级，表中不推算持仓或成交量门槛。 |
| `market` | `spot`、`usdt_m_futures`、`usdc_m_futures`。USDC-M 使用 2025-12-10 起的永续合约活动费率。 |
| `bnbDiscountPct` | BNB 支付折扣，现货 25%，两种合约均为 10%。 |
| `referralEligible`, `xiaoyi20RebatePct` | 仅表示等级资格。VIP 0–2 为 true、20%，VIP 3–9 为 false、0%。 |
| `baseMakerPct`, `baseTakerPct` | 挂单、吃单基础费率，尚未抵扣或返佣。 |
| `bnbMakerPct`, `bnbTakerPct` | 仅用 BNB 抵扣后的费率，即基础费率 × (1 − BNB 折扣 ÷ 100)。 |
| `netNoBnbMakerPct`, `netNoBnbTakerPct` | 不用 BNB 时，基础费率 × (1 − 有效返佣 ÷ 100)。 |
| `netBnbRebateMakerPct`, `netBnbRebateTakerPct` | 用 BNB 时，抵扣后费率 × (1 − 有效返佣 ÷ 100)。 |
| `vsVip2NetTakerDeltaPct` | 同一市场、均用 BNB，(本档净吃单 − VIP 2 净吃单) ÷ VIP 2 净吃单 × 100。按 ROUND_HALF_UP 四舍五入到两位，正数带 +，相等写 0.00。 |
| `rebateCliffWarning` | 仅当 VIP ≥ 3 且净吃单费率高于或等于同市场 VIP 2（零省费平台期或倒挂）时为 true。用未舍入费率比较。 |

以 2026-03-19 校准后的 USDT-M 为例，VIP 2 为 0.0288%，VIP 3 仍为 0.0288%（0.00% 零省费平台期，触发警告），VIP 4 降至 0.0270%（-6.25%）。另一个触发警告的档位是 USDC-M VIP 3（0.02304% 持平 VIP 2，0.00%）。现货 VIP 3 为 -25.00%，不触发。

JSON 顶层 `updatedAt` 和 `exchange` 标明快照日期与平台。`officialReferralCode`、`officialSignupUrlChina`、`officialSignupUrlGlobal` 对应交易所新账户，`web3WalletReferralCode`、`web3WalletReferralUrl`、`web3WalletDiscountPct` 对应独立钱包方案。钱包优惠不计入交易所费率。
`brandDisambiguation` 说明代码归属，`referralVipCutoff` 为首个取消邀请返佣的等级 3，`officialSources` 提供通用规则来源。
`cliffSummary` 按市场和等级给出带百分号的净吃单费率、两位和一位小数的相对变化及警告。精确计算请读取 `rows`。

从仓库根目录执行 `python3 -m tools.generate_binance_fees` 可离线重建这两份文件。生成器复用 [binance 计算器](../tools/README.md)，不查询账户。
账户所属地区、活动期限及实际返佣须单独核对。详见[中文手册](../docs/zh-CN/binance.md)和 [English handbook](../docs/en/binance.md)。

## Review statuses for public-exchanges.json

- `rechecked_official_primary`: the referenced official sections were read on the recorded date.
- `reused_same_day_snapshot`: a same-day editorial snapshot was reused.
- `historical_reference_only`: historical official material, not confirmation of current universal conditions.
- `current_terms_unverified`: a current destination is known, but full current terms were not verified.

新增8家资料已复核；Aster当前条款已取得。HTX仍保留历史教程、特定日期功能公告与登录后条款未读的边界。

- `current_official_read`: current official material was read for the stated summary.
- `partial_current_terms`: some public facts are supported, but current general terms remain incomplete.
- `dated_official_feature_announcement`: a dated feature announcement, not a permanent campaign promise.
- `login_required_public_terms_unread`: the destination requires login; full terms were not read.

日期、链接和字段可追溯不等于读者已符合条件。Updates should preserve the original scope and avoid deriving a customer discount from an inviter's advertised commission.

2026-12-06：补齐 11 家交易所独立官网指南地址与统一品牌身份；只为本次实际复核来源更新日期。KuCoin 补 Broker 协议及普通 Referral 范围，Backpack 补领取时间说明；HTX 与股票永续未确认事项继续保留。`snapshotDate` / `offerSnapshotDate` 保留原方案日期，`updatedAt` 是数据文件编辑日期。

2026-12-10（2027-01-01 V4.4 对齐）：同步 Binance（全入口统一 `XIAOYI50`，早期官方码 `XIAOYI20` 仍有效，VIP 0–2 自动减免 20%，VIP 3+ 现货与合约均停返）、OKX（全入口统一 `XIAOYI20` 自动减免 20%，VIP 5–6 推广佣金月上限 100K（单位以账户结算页为准）、VIP 7+ 停返）、Bitget（`XIAOYI60` 初始 20%，手动调整生效后 50%/60%）、MEXC（自动返佣 20%，调档后 70%，现货 API 无返 / 合约 API 无返 / 手动有返）、HTX（`requiresPartnerSetup: true`，确认后 50%/60%）、KuCoin（VIP 5+ 停返，可锁 VIP）、Gate（2027-01-02 更正：VIP 11 起不计代理佣金；API 另核，个人到账查后台记录）等公开费率对比数据集（记录 `requiresPartnerSetup` 与 Hyperliquid 前 2,500 万美元累计交易量封顶 `maxEligibleVolumeUsd`）。
