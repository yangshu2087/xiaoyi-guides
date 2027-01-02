# 本地费用计算工具

[English](README.en.md) · [返回目录](../README.md)

Python 3.9+，只使用标准库。金额、数量和百分比从字符串解析为 `Decimal`，不经过二进制浮点；计算结果以十进制字符串输出。工具不联网，也不读取任何账户或本地配置。

## 1. 实际已付手续费模式

在仓库根目录运行：

```sh
python3 tools/costs.py rebate --paid-fees 100 --eligible-fees 80 --rebate-percent 20 --currency USDT
```

| 输入 | 含义 |
| --- | --- |
| `--paid-fees F` | 同一期间实际已支付手续费，必须 ≥ 0。已在交易时减免的费用不要重复扣除。 |
| `--eligible-fees E` | 其中确实符合已确认方案的手续费，满足 0 ≤ E ≤ F。 |
| `--rebate-percent p` | 已确认比例，输入 `20` 代表 20%，输入 `0.2` 代表 0.2%；范围 0–100。 |
| `--currency` | 共同结算单位，例如 USDT。不能把不同资产的费用直接相加。 |

公式：估算返还 = E × p ÷ 100；净手续费 = F − 估算返还。

上述输入输出返还 `16`、净手续费 `84`。结果是估算，不是到账记录。资金费、滑点和其他成本不纳入该手续费公式。

## 2. 相同数量一买一卖的网格成本算例

```sh
python3 tools/costs.py grid --quantity 1 --buy-price 100 --sell-price 102 --buy-fee-percent 0.1 --sell-fee-percent 0.1 --currency USDT
```

- `quantity` 为相同买卖数量，必须 > 0；买卖价格同一计价单位且 > 0。
- `buy-fee-percent` / `sell-fee-percent` 为两侧手续费百分比，例如 `0.1` 表示 0.1%。
- `eligible-fees` 默认为 0；只有确认符合条件的费用才输入，且不能大于计算出的两侧总手续费。
- `rebate-percent` 默认为 0；按确认比例输入。
- `extra-costs` 可选，必须 ≥ 0。未填写时 JSON 中为 null，表示资金费、滑点和其他额外成本未计入。显式填 0 与未填写保留区别。

逐项公式：

```text
买入金额 = Q × Pb
卖出金额 = Q × Ps
价差金额 = Q × (Ps − Pb)
买手续费 = Q × Pb × fb ÷ 100
卖手续费 = Q × Ps × fs ÷ 100
估算返还 = E × p ÷ 100
扣已指定成本结果 = 价差金额 − 买手续费 − 卖手续费 + 估算返还 − 已指定额外成本
```

示例的价差金额为 2，买手续费 0.1，卖手续费 0.102，扣指定成本结果为 **1.798**。加上 `--extra-costs 2` 后结果为 **-0.202**。

该算例只包含一买一卖，假设数量相同且费用用共同计价单位表示。它不模拟订单成交、仓位路径、部分成交或策略运行，也不计算年化收益。交易所实际结算的舍入、收费资产转换与其他规则需要另行核对；本工具不偷偷四舍五入为两位小数。

## 3. 币安 VIP 费率和返佣断层

从 [VIP 0–9 费率快照](../data/binance-fee-tiers-2026.json) 的基础费率起算，对照同一市场、同一 BNB 设置和同一申请比例下的 VIP 2。直接输入当前等级。

```sh
python3 tools/costs.py binance --vip 2 --market futures --bnb --rebate-percent 20
python3 tools/costs.py binance --vip 3 --market futures --bnb --rebate-percent 20
```

| 等级 | 实际采用的返佣比例 | 净挂单 / 净吃单 | 吃单相对 VIP 2 | 平台期/断层提醒 |
| --- | ---: | ---: | ---: | --- |
| VIP 2 | 20% | 0.01152% / 0.0288% | 0.00% | 无 |
| VIP 3 | 0% | 0.0108% / 0.0288% | 0.00% | 有（零省费平台期） |

- `--vip` 必填，输入 0–9 的一位整数，0 表示普通用户。
- `--market` 默认 `futures`，等同于 `usdt-m`、`usdt_m_futures`。另可选 `spot`、`usdc-m` 或 `usdc_m_futures`。忽略大小写和首尾空格。
- `--bnb` 为可选开关，开启后现货乘 0.75，合约乘 0.90。省略时不抵扣。
- `--rebate-percent` 默认 `0`（中性官方基础费率，不含返佣），接受 0–100 的十进制字符串；做 20% 条件模拟时显式传入 `--rebate-percent 20`。VIP ≥ 3 时保留输入比例，`effectiveRebatePercent` 强制为 `0`。

净费率 = 基础费率 × BNB 抵扣后比例 × (1 − 有效返佣 ÷ 100)。当 VIP ≥ 3 且净吃单高于或等于参考值（零省费平台期或倒挂）时才会出现 `cliffWarning`。
`vsVip2TakerDiffPercentPoints` 为准确的百分点差，上述示例为 `0`。`vsVip2TakerRelativeChangePercent` 是相对变化，四舍五入至两位小数。
若输入 100% 使 VIP 2 参考费率为零，相对变化无定义，输出 `null`。实际资格、钱包优惠和资金费均不在该模型内。[查看币安手册](../docs/zh-CN/binance.md)

## Python 调用与验证

```python
from tools.costs import binance, grid, rebate

# 默认 0% 返佣（R1 官方基础费率 / BNB 抵扣后费率）
assert binance(2, bnb=True)["effectiveRebatePercent"] == "0"
assert binance(2, bnb=True)["netTakerPercent"] == "0.036"
# 显式传入 20% 返佣（R2 条件模拟与 VIP 3 零省费平台期）
assert binance(2, bnb=True, rebate_percent="20")["netTakerPercent"] == "0.0288"
assert binance("3", "usdt-m", bnb=True, rebate_percent="20")["vip3CliffTriggered"] is True
result = rebate("100", "80", "20", "USDT")
assert result["estimatedRebate"] == "16"
result = grid("1", "100", "102", "0.1", "0.1", "USDT", extra_costs="2")
assert result["resultAfterSpecifiedCosts"] == "-0.202"
```

从仓库根目录运行测试：

```sh
python3 -m unittest discover -s tests -v
```

输入边界：非负普通十进制字符串；不接受负数、空值、NaN、Infinity、科学记数、逗号、百分号或 Python float。数量及价格另须 > 0。函数对无效输入抛出 `ValueError`，命令行返回退出码 2 并说明字段错误。

实现依据：[Python Decimal 官方文档](https://docs.python.org/3/library/decimal.html)。
