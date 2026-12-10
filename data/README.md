# 公开数据字段 / Public data fields

[public-exchanges.json](public-exchanges.json) 是 2026-12-10 更新的 11 家交易所公开规则与返佣方案快照；[exchanges-fees-2026.csv](exchanges-fees-2026.csv) 与 [exchanges-fees-2026.json](exchanges-fees-2026.json) 提供标准 VIP0 现货/合约挂吃单费率与折后净吃单费率对照表。官网（`xiaoyi.app` / `xiaoyi.club` / `cryptorebate.app`）为主要办理入口，数据文件供复用与核对；不含账户实际归属或到账数据。

| 字段 | 含义 / Meaning |
| --- | --- |
| `referralCode`, `registrationURL` | 官网现有公开邀请码与注册入口；不保证每个地区均可用。 |
| `displayedBenefit`, `displayedRate`, `rateMeaning` | 保留现有方案原文和含义。空比例是未知，MEXC 等“邀请返佣”不能解释成注册用户自动优惠。 |
| `catalogNote` | 官网原有方案补充说明；当前账户是否适用须单独确认。 |
| `offerSnapshotDate` | 方案快照日期，不是账户生效日期。 |
| `publicRuleSummaries`, `officialSources` | 双语短摘要、官方来源、适用范围与核实状态。 |
| `reviewedAt` | 指定来源被核对或同日快照的日期，不表示整套规则永久有效。 |
| `accountEligibilityVerified`, `offerActivationVerified`, `paymentVerified` | 均为 false：本资料没有核验任何读者个人账户。 |
| `requiresConfirmation` | 地区、产品、账户及结算方面仍需确认的事项。 |

Review statuses:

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

2026-12-10：同步 Binance（`XIAOYI20` 自动减免 20%）、OKX（`XIAOYI20` 自动减免 20%，老账户 `1899951` 路径单独保留）、Bitget（`XIAOYI60` 合伙人自动减免 49%/59%）三组新用户主入口方案，并新增 `exchanges-fees-2026.csv` / `exchanges-fees-2026.json` 公开费率对比数据集（明确标记 KuCoin / HTX 的 `requiresPartnerSetup` 与 Hyperliquid 前 2,500 万美元累计交易量封顶 `maxEligibleVolumeUsd`）。
