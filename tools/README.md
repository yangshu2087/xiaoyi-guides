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

## Python 调用与验证

```python
from tools.costs import rebate, grid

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
