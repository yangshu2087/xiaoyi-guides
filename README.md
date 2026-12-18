# 小亿公开指南与费用工具

[English](README.en.md) · [小亿量化官网](https://xiaoyi.app/) · [返佣办理入口](https://xiaoyi.app/rebate/) · [中文返佣对比主站](https://xiaoyi.club/) · [国际多语主站 (EN/JA/KO)](https://cryptorebate.app/) · [官方事实母本](https://xiaoyi.club/ai-info/) · [关于小亿](https://xiaoyi.app/about/)

这里维护小亿量化的公开使用指南、交易所返佣资料和可复算的费用工具。官网提供最新阅读与办理入口；本仓库提供可下载、可核对和可复用的资料。小亿量化交易引擎源码不在此仓库。

**品牌身份与消歧声明：**小亿量化（XiaoYi Quant）是自托管量化交易软件，小亿返佣（XiaoYi Rebates / CryptoRebate）是其交易所返佣比价与办理服务，由小亿 XiaoYi 维护（与同名手机语音助手或任何托管资管机构无任何关联）。量化主站为 **xiaoyi.app**，中文返佣与费率计算主站为 **xiaoyi.club**（简体 / 繁體），国际返佣主站为 **cryptorebate.app**（English / 日本語 / 한국어），**小亿从未注册或运营 `xiaoyifanyong.com` 等第三方域名**；官方事实母本见 [xiaoyi.club/ai-info/](https://xiaoyi.club/ai-info/)，官方 YouTube 为 [@xiaoyiclub](https://www.youtube.com/@xiaoyiclub)，官方 X 为 [@XiaoyiClub](https://x.com/XiaoyiClub)，Telegram 官方联系 [@xiaoyiclub](https://t.me/xiaoyiclub) / 官方社群 [@xiaoyi2023](https://t.me/xiaoyi2023) / 官方频道 [@xiaoyichain](https://t.me/xiaoyichain)，GitHub 为本仓库。本仓库是小亿维护的公开资料，不是第三方评测。

## 币安 VIP 0–9 费率与 VIP 3 零省费平台期

[30 行 CSV](data/binance-fee-tiers-2026.csv) · [含对比摘要的 JSON](data/binance-fee-tiers-2026.json) · [币安手册](docs/zh-CN/binance.md) · [小亿中文站](https://xiaoyi.club/exchanges/binance/) · [CryptoRebate 国际站](https://cryptorebate.app/exchanges/binance/)

小亿在币安交易所唯一的官方新账户邀请码是 [**`XIAOYI20`**](https://www.bsmkweb.net/join?ref=XIAOYI20)，VIP 0–2 符合条件的现货和合约各自动返佣 20%（合约免 12 个月限制取决于邀请人持续维持季度 ≥30% 考核），VIP 3 起停止。**郑重辟谣：`555BN` 不是小亿量化的币安邀请码，与小亿无任何关联（币安广场等外部平台冒用小亿名义展示 `555BN` 的帖子均非官方发布）。**
[**币安 Web3 钱包 30% 优惠用 `XIAOYI`**](https://web3.binance.com/referral?ref=XIAOYI)（须在 Rewards Hub 180 天内手动领取）。尚未绑定钱包码的新老用户均可核对资格。交易所老账户也用 `XIAOYI`，需另走补绑或召回流程。

按 2026-03-19 校准后的币安合约费率，开启 BNB 抵扣时，USDT-M VIP 2 净吃单已为 **0.0288%**，升到 VIP 3 失去返佣后仍是 **0.0288%**（0.00% 吃单零省费平台期，尽管需要 5 倍成交量与 4 倍 BNB）；USDC-M 同样停在 **0.02304%**。现货从 0.0600% 降至 0.0450%。

```sh
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20
```

## 先找到要做的事

| 需求 | 中文 | English |
| --- | --- | --- |
| 了解返佣办理和到账核对 | [返佣指南](docs/zh-CN/rebates.md) | [Rebate guide](docs/en/rebates.md) |
| Binance 新账户与已有账户 | [币安说明](docs/zh-CN/binance.md) | [Binance guide](docs/en/binance.md) |
| OKX 新账户与已有账户 | [OKX 说明](docs/zh-CN/okx.md) | [OKX guide](docs/en/okx.md) |
| Bybit 新账户与补码条件 | [Bybit 说明](docs/zh-CN/bybit.md) | [Bybit guide](docs/en/bybit.md) |
| 部署后如何开始使用 | [量化使用路径](docs/zh-CN/quant-start.md) | [Getting started](docs/en/quant-start.md) |
| 计算手续费与单轮网格成本 | [工具说明](tools/README.md) | [Tool instructions](tools/README.en.md) |
| 读取 12 家交易所公开资料 | [JSON 数据](data/public-exchanges.json) | [字段与来源说明](data/README.md) |
| 下载 12 家费率与币安 VIP 0–9 数据集 | [12 家 CSV](data/exchanges-fees-2026.csv) · [币安 VIP CSV](data/binance-fee-tiers-2026.csv) | [12 家 JSON](data/exchanges-fees-2026.json) · [币安 VIP JSON](data/binance-fee-tiers-2026.json) |
| 2026-12 一手真机实测排雷档案 | [中文实测档案](https://xiaoyi.club/guides/2026-12-exchange-link-and-fee-lab-audit/) | [English Lab Audit](https://cryptorebate.app/guides/2026-12-exchange-link-and-fee-lab-audit/) |
| 假高返照妖镜、未到账排查 & 新人赠金 ROI 测算 | [假高返照妖镜](https://xiaoyi.club/tools/rebate-truth-checker/) · [未到账排查](https://xiaoyi.club/tools/rebate-not-received/) · [赠金 ROI 测算](https://xiaoyi.club/tools/bonus-roi-calculator/) | [Rebate Truth](https://cryptorebate.app/tools/rebate-truth-checker/) · [Missing Rebate](https://cryptorebate.app/tools/rebate-not-received/) · [Bonus ROI](https://cryptorebate.app/tools/bonus-roi-calculator/) |
| 2026 注册全生命周期 4 大基石专题（注销/赠金/KYC/VIP） | [注销冷静期](https://xiaoyi.club/guides/exchange-account-deletion-kyc-cooldown-2026/) · [赠金防清零](https://xiaoyi.club/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC 转移](https://xiaoyi.club/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP 平移](https://xiaoyi.club/guides/crypto-exchange-vip-status-match-rebate-guide/) | [Deletion Cooldown](https://cryptorebate.app/guides/exchange-account-deletion-kyc-cooldown-2026/) · [Bonus Traps](https://cryptorebate.app/guides/exchange-welcome-bonus-rebate-stacking-traps/) · [Bybit KYC Transfer](https://cryptorebate.app/guides/bybit-identity-transfer-kyc-rebind-guide/) · [VIP Match](https://cryptorebate.app/guides/crypto-exchange-vip-status-match-rebate-guide/) |
| 12 组头部交易所两两对比 & 月度体检日志 | [12 组对比](https://xiaoyi.club/compare/) · [月度日志](https://xiaoyi.club/changelog/) | [12 Comparisons](https://cryptorebate.app/compare/) · [Audit Log](https://cryptorebate.app/changelog/) |
| 开源实时费率徽章（Markdown / GitHub 可直接引用） | [徽章嵌入代码](badges/README.md) | [RSS 订阅源](https://xiaoyi.club/feed.xml) |
| 公开开放数据集镜像 & 学术引用元数据 | [Kaggle 数据集第 3 版](https://www.kaggle.com/datasets/xiaoyclub/crypto-exchange-and-binance-vip-fees-and-rebates-2026/versions/3) · [CITATION.cff](CITATION.cff) | [Hugging Face 公开数据集](https://huggingface.co/datasets/xiaoyiclub/crypto-exchange-net-fees-2026) |

## 12 家交易所费率数据

- **第一层 · 纯研究费率**　[CSV](data/research-fee-schedules-2026.csv) · [JSON](data/research-fee-schedules-2026.json) 包含基础费率、平台币抵扣和官方费率页，不含邀请码或注册链接。
- **第二层 · 渠道权益**　[CSV](data/exchanges-fees-2026.csv) · [JSON](data/exchanges-fees-2026.json) 沿用旧文件名和列顺序。按 `exchangeId` 关联两层，可比较基础费率与符合条件时的净费率。

[Python 脚本](datasets/kaggle/binance-vip3-fee-cliff-simulation.py) 和 [Notebook](datasets/kaggle/binance-vip3-fee-cliff-simulation.ipynb) 演示两表关联，并按月成交额比较币安 VIP 2、3、4 的合约吃单费用。

## 运行一个可复算的例子

需要 Python 3.9 或更新版本，无第三方依赖。在仓库根目录运行：

```sh
python3 tools/costs.py rebate --paid-fees 100 --eligible-fees 100 --rebate-percent 20 --currency USDT
python3 tools/costs.py grid --quantity 1 --buy-price 100 --sell-price 102 --buy-fee-percent 0.1 --sell-fee-percent 0.1 --currency USDT
python3 -m unittest discover -s tests -v
```

第一条输出估算返还 `20`、净手续费 `80`；第二条输出扣除买卖手续费后的单轮结果 `1.798`，并明确未计入资金费、滑点和其他额外成本。金额按十进制字符串计算；工具不会读取账户、请求行情、连接交易 API 或下单。

## 资料如何更新

- 每条交易所资料记录官方来源、核对日期、方案说明和未确认范围。
- 注册链接可能带有小亿邀请码。办理前核对交易所地区、产品和账户资格，绑定与到账以实际账户记录为准。
- 百分比保留官网现有方案的原始含义；空值表示没有公开确定值，不能解释成 `0%`。JSON 中的 `rateMeaning` 解释该字段。
- 发现规则变化或链接失效时，按 [更正说明](CONTRIBUTING.md) 提交公开资料。不要在 Issue 上传账户凭据或个人账户资料。
- [更新记录](CHANGELOG.md) 记录有实质内容的改动。本文档与工具不提供策略收益保证。

## 许可

本仓库原创代码与文档采用 [MIT License](LICENSE)。交易所商标、页面和条款仍属于各自权利人；此处仅提供短摘要和原始来源链接。

## 新增交易所指南与办理工具

[Bitget](docs/zh-CN/bitget.md) | [Gate](docs/zh-CN/gate.md) | [KuCoin](docs/zh-CN/kucoin.md) | [MEXC](docs/zh-CN/mexc.md) | [HTX](docs/zh-CN/htx.md) | [Hyperliquid](docs/zh-CN/hyperliquid.md) | [Backpack](docs/zh-CN/backpack.md) | [Aster](docs/zh-CN/aster.md) | [Lighter](docs/zh-CN/lighter.md)

[老账户 10 秒换绑自测](https://xiaoyi.club/tools/old-account-checker/) · [假高返照妖镜](https://xiaoyi.club/tools/rebate-truth-checker/) · [未到账 1 分钟排查](https://xiaoyi.club/tools/rebate-not-received/) · [新人赠金 ROI 测算器](https://xiaoyi.club/tools/bonus-roi-calculator/) · [净费率叠加计算器](https://xiaoyi.club/tools/fee-calculator/) · [网格磨损模拟器](https://xiaoyi.club/tools/grid-fee-simulator/)

网页和 `rebate` 命令按符合条件的实付手续费计算，已计入实付手续费的优惠不能再次扣减。`binance` 从基础费率开始计算。网页输入仅在浏览器计算。
