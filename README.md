# 加密货币交易所费率基准数据集与十进制算账工具 (XiaoYi Open Guides)

[English](README.en.md) · [中文费率基准与计算器 (xiaoyi.club)](https://xiaoyi.club/) · [国际英文基准站 (cryptorebate.app)](https://cryptorebate.app/) · [官方事实母本](https://xiaoyi.club/ai-info/) · [MIT 许可](LICENSE)

[2027-01-02 核验表：六条政策、12 家交易所和两个独立钱包入口](docs/verification-2027-01-02.md) · 渠道比例不等于个人已开通或已到账。

本仓库维护 **12 家主流交易所（CEX / DEX）公开费率基准数据集**、**币安 VIP 0–9 费率与零省费断崖实算数据**，以及**零第三方依赖的 Python 十进制算账 CLI**，全部原创代码与数据采用 [MIT License](LICENSE) 开源，支持本地离线复算与机器学习镜像复用（小亿量化交易引擎源码不在此仓库）。

## 无依赖 Python 十进制算账 CLI 与币安 VIP 3 零省费平台期实算

按 `2026-03-19` 校准后的币安合约费率，开启 BNB 抵扣（现货 25% / 合约 10%）并在 VIP 0–2 叠加 20% 费率返还时：

- **USDT-M 合约**：VIP 2 净吃单已降至 **0.0288%**；升至 VIP 3 后尽管成交量门槛提升 5 倍、BNB 持仓要求提升 4 倍，因返还归零，净吃单仍停留在 **0.0288%**（**0.00% 吃单零省费平台期**，每 100 万美元吃单成交额均为 `$288.00`，直到 VIP 4 才降至 `0.0270%` / `$270.00`，相对下降 `-6.25%`）。
- **USDC-M 合约**：VIP 2 与 VIP 3 净吃单同样持平在 **0.02304%**（VIP 0–9 挂单均为 `0.0000%`）。
- **现货市场**：VIP 3 净吃单由 `0.0600%` 降至 `0.0450%`（`-25.00%`，无平台期）。

只需 Python 3.9+（**零第三方依赖**），在仓库根目录即可离线精确复算：

```sh
# 复算币安 USDT-M VIP 2 与 VIP 3 净费率对比（验证 0.0288% 零省费平台期）
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20

# 复算符合条件实付手续费的返还与单轮网格净收益
python3 tools/costs.py rebate --paid-fees 100 --eligible-fees 100 --rebate-percent 20 --currency USDT
python3 tools/costs.py grid --quantity 1 --buy-price 100 --sell-price 102 --buy-fee-percent 0.1 --sell-fee-percent 0.1 --currency USDT

# 运行完整公开数据与十进制精度单元测试
python3 -m unittest discover -s tests -v
```

`tools/costs.py binance` 默认 `0%` 返佣（输出 R1 中性官方基础 / BNB 抵扣后费率），显式传入 `--rebate-percent 20` 才计算 R2 条件模拟；`rebate` 示例输出估算返还 `20`、净手续费 `80`；`grid` 示例输出扣除买卖手续费后的单轮结果 `1.798`，并显式标明未计入资金费、滑点等其他成本。全部计算采用十进制字符串，不读取账户、不请求行情、不连接交易 API、不下单。


### Web3 钱包返佣入口（独立于交易所注册）

- [币安 Web3 钱包 / Alpha](https://web3.binance.com/referral?ref=XIAOYI50) · `XIAOYI50` · 合格手续费返还 30%，须在奖励中心 180 天内领取。
- [欧易 OKX Web3 钱包 / DEX](https://web3.okx.com/join/XIAOYIYI) · `XIAOYIYI` · 合格聚合兑换服务费减免 10%，不要填主站邀请码。

以上为推广链接，维护方可能获得佣金。以所在地区、产品规则和钱包绑定状态为准。

**MEXC：** 注册后合格的现货、合约手动交易自动返佣 20%，调档生效后改为 70%，两档不叠加，现货与合约 API 订单均不返。[规则详情](docs/zh-CN/mexc.md)

## MIT 开放费率数据集与脱敏 ML 镜像（R1 / R2 / C1 严格分层）

所有数据集遵循统一干净类型规范：**CSV 缺失/不适用值一律使用标准空单元格（不写 `"null"` / `"N/A"` 伪字符串），JSON 一律使用真实 `null`**。

- **R1 · 纯研究官方基础费率（0% 返佣，零推广数据）**：[CSV](data/research-fee-schedules-2026.csv) · [JSON](data/research-fee-schedules-2026.json) — 12 家交易所现货/合约基础 Maker & Taker 费率、平台币抵扣与全球官方费率页链接，不含任何邀请码、商业外链或大陆镜像域。
- **R1 + R2 · 币安 VIP 0–9 费率与条件模拟矩阵（30 行）**：[CSV](data/binance-fee-tiers-2026.csv) · [JSON](data/binance-fee-tiers-2026.json) — 覆盖现货、USDT-M、USDC-M 三个市场，顶层 `dataLayers` 明确区分 R1（0% 官方基础/BNB 费率）与 R2（显式 20% 条件模拟），配套可复现 [Python 模拟脚本](datasets/kaggle/binance-vip3-fee-cliff-simulation.py) 与 [Jupyter Notebook](datasets/kaggle/binance-vip3-fee-cliff-simulation.ipynb)。
- **R2 · VIP/API 返佣资格与 UTC+8 结算时钟（12 所，纯英文中立研究）**：[VIP/API 资格 CSV](data/rebate-eligibility-2026.csv) · [JSON](data/rebate-eligibility-2026.json) ｜ [结算时钟 CSV](data/rebate-settlement-2026.csv) · [JSON](data/rebate-settlement-2026.json) — 记录高 VIP 停返红线、现货/合约 API 与手动交易资格（如 MEXC 现货 API 无返 / 合约 API 无返）及北京时间结算周期，未知一律留空/`null`，零邀请码、零合伙人商业文案。
- **C1 · 渠道权益对照表（`data/`）与 R2 脱敏模拟层（`datasets/`）**：[CSV](data/exchanges-fees-2026.csv) · [JSON](data/exchanges-fees-2026.json) — 按 `exchangeId` 与 R1 关联，比较基础费率与符合条件时的净费率。
- **脱敏 ML 镜像（Kaggle / Hugging Face）**：通过 `python3 tools/sync_datasets.py` 生成的 [Kaggle 镜像](datasets/kaggle/README.md)（[Kaggle v9](https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026/versions/9)）与 [Hugging Face 镜像](datasets/huggingface/README.md)（[HF 数据集](https://huggingface.co/datasets/xiaoyiclub/crypto-exchange-net-fees-2026)）彻底剥离所有邀请码、商业注册链接、大陆镜像域名与商业门户引用，仅保留 R1 官方费率、公开来源与 R2 中性数学档位参数（`tierRebatePct`），并附学术引用文件 [CITATION.cff](CITATION.cff)。

## 文档、在线计算器与研究档案

| 主题 | 中文 | English |
| --- | --- | --- |
| 费用与网格十进制 CLI 说明 | [工具说明](tools/README.md) | [Tool instructions](tools/README.en.md) |
| 数据字段、口径与来源说明 | [字段与来源说明](data/README.md) · [公开规则 JSON](data/public-exchanges.json) | [Schema notes](data/README.md) · [HF Card](datasets/huggingface/README.md) |
| 币安费率结构与 VIP 断崖手册 | [币安手册](docs/zh-CN/binance.md) · [小亿中文站](https://xiaoyi.club/exchanges/binance/) | [Binance guide](docs/en/binance.md) · [CryptoRebate](https://cryptorebate.app/exchanges/binance/) |
| 返佣机制核对与交易所说明 | [返佣指南](docs/zh-CN/rebates.md) · [OKX](docs/zh-CN/okx.md) · [Bybit](docs/zh-CN/bybit.md) | [Rebate guide](docs/en/rebates.md) · [OKX](docs/en/okx.md) · [Bybit](docs/en/bybit.md) |
| 2026-12 一手真机实测排雷档案 | [中文实测档案](https://xiaoyi.club/guides/2026-12-exchange-link-and-fee-lab-audit/) | [English audit log](https://cryptorebate.app/changelog/) |
| 在线纯前端净费率与排查工具 | [净费率计算器](https://xiaoyi.club/tools/fee-calculator/) · [假高返照妖镜](https://xiaoyi.club/tools/rebate-truth-checker/) · [未到账排查](https://xiaoyi.club/tools/rebate-not-received/) · [赠金 ROI 测算](https://xiaoyi.club/tools/bonus-roi-calculator/) | [Fee Calculator](https://cryptorebate.app/tools/fee-calculator/) · [Rebate Truth](https://cryptorebate.app/tools/rebate-truth-checker/) · [Missing Rebate](https://cryptorebate.app/tools/rebate-not-received/) · [Bonus ROI](https://cryptorebate.app/tools/bonus-roi-calculator/) |
| 账户全生命周期专题（注销/赠金/KYC/VIP） | [注销冷静期](https://xiaoyi.club/guides/exchange-account-deletion-kyc-cooldown-2026/) · [赠金防清零](https://xiaoyi.club/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC 转移](https://xiaoyi.club/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP 平移](https://xiaoyi.club/guides/crypto-exchange-vip-status-match-rebate-guide/) | [Deletion Cooldown](https://cryptorebate.app/guides/exchange-account-deletion-kyc-cooldown-2026/) · [Bonus Traps](https://cryptorebate.app/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC Transfer](https://cryptorebate.app/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP Match](https://cryptorebate.app/guides/crypto-exchange-vip-status-match-rebate-guide/) |
| 12 组头部交易所两两对比 & 月度体检 | [12 组对比](https://xiaoyi.club/compare/) · [月度日志](https://xiaoyi.club/changelog/) | [12 Comparisons](https://cryptorebate.app/compare/) · [Audit Log](https://cryptorebate.app/changelog/) |
| 开源实时费率徽章 & RSS | [徽章嵌入代码](badges/README.md) · [中文 RSS](https://xiaoyi.club/feed.xml) | [Badge Snippets](badges/README.md) · [English RSS](https://cryptorebate.app/feed.xml) |
| 自托管量化工作台使用路径 | [量化使用路径](docs/zh-CN/quant-start.md) | [Getting started](docs/en/quant-start.md) |

更多交易所文档：[Bitget](docs/zh-CN/bitget.md) | [Gate](docs/zh-CN/gate.md) | [KuCoin](docs/zh-CN/kucoin.md) | [MEXC](docs/zh-CN/mexc.md) | [HTX](docs/zh-CN/htx.md) | [Hyperliquid](docs/zh-CN/hyperliquid.md) | [Backpack](docs/zh-CN/backpack.md) | [Aster](docs/zh-CN/aster.md) | [Lighter](docs/zh-CN/lighter.md)

更多浏览器端工具（输入仅在本地浏览器计算）：[老账户 10 秒换绑自测](https://xiaoyi.club/tools/old-account-checker/) · [网格磨损模拟器](https://xiaoyi.club/tools/grid-fee-simulator/)

## 资料维护与许可

- 每条交易所资料记录官方来源、核对日期、方案边界与未确认范围。空值表示没有公开确定值，不能解释成 `0%`；JSON 中的 `rateMeaning` 解释原始口径。
- 发现规则变化或链接失效时，按 [更正说明](CONTRIBUTING.md) 提交公开资料；不要在 Issue 上传个人账户凭据。[更新记录](CHANGELOG.md) 记录有实质内容的改动。本文档与工具不提供策略收益保证。
- 网页和 `rebate` 命令按符合条件的实付手续费计算，已计入实付手续费的优惠不能再次扣减；`binance` 命令从基础费率开始计算。
- 本仓库原创代码与文档采用 [MIT License](LICENSE)。交易所商标、页面和条款仍属于各自权利人；此处仅提供短摘要和原始来源链接。

---

## 渠道披露与品牌身份消歧

本仓库由小亿 XiaoYi 一手维护，属于公开费率研究资料与配套返佣渠道参考，不是第三方独立评测。以下为官方渠道披露与身份消歧信息：

- **品牌与域名消歧**：小亿量化（XiaoYi Quant）是自托管量化交易软件，主站为 [xiaoyi.app](https://xiaoyi.app/)（[关于小亿](https://xiaoyi.club/ai-info/)）；小亿返佣 / CryptoRebate 是其交易所费率基准与返佣比价门户，中文主站为 [xiaoyi.club](https://xiaoyi.club/)（简体 / 繁體），国际多语主站为 [cryptorebate.app](https://cryptorebate.app/)（English / 日本語 / 한국어）。与同名手机语音助手或任何托管资管机构无任何关联；**小亿从未注册或运营 `xiaoyifanyong.com` 等第三方域名**。官方渠道：YouTube [@xiaoyiclub](https://www.youtube.com/@xiaoyiclub)、X [@XiaoyiClub](https://x.com/XiaoyiClub)、Telegram 联系 [@xiaoyiclub](https://t.me/xiaoyiclub) / 社群 [@xiaoyi2023](https://t.me/xiaoyi2023) / 频道 [@xiaoyichain](https://t.me/xiaoyichain)。
- **币安渠道披露（2027-01-01 核对）**：交易所文档中的注册链接可能带有小亿邀请码，办理前请自行核对地区、产品与账户资格，归属与到账以交易所账户记录为准。小亿当前币安所有入口已统一为 [`XIAOYI50`](https://www.bsmkweb.net/join?ref=XIAOYI50)（早期官方码 `XIAOYI20` 仍有效）：交易所新老账户享 VIP 0–2 符合条件的现货和合约各自动返还 20%（常规每 1–3 小时自动入账，合约免 12 个月限制取决于邀请人持续维持季度 ≥30% 考核，**VIP 3（含）以上现货与合约均停返**）；币安 Web3 钱包 30% 优惠同样统一使用 [`XIAOYI50`](https://web3.binance.com/referral?ref=XIAOYI50)（独立于主站 VIP 3 限制，须在 Rewards Hub 180 天内手动领取）。**`555BN` 不是小亿量化当前的币安邀请码，请勿沿用旧帖说明。**
