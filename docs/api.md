# projectC API 契约 0.1.0

本文档是 `project-c==0.1.0` 的规范性公开契约，供下游调用方使用。projectC
本身不复制 projectA / projectB 的实现，它只组合两个 *已发布模块* 的公开 API：

| 来源 | 依赖坐标 | 使用的公开 API |
|---|---|---|
| projectA | `company-shared-api==0.1.0` | `normalize_customer_id` |
| projectB | `order-api-b==0.1.0` | `validate_order`（B1） |

## 1. 制品与安装

| 项目 | 值 |
|---|---|
| Python 包 | `project-c` |
| 导入包 | `project_c` |
| 固定版本 | `0.1.0` |
| Python | `>=3.11` |

公共导入：

```python
from project_c import (
    PipelineError,
    normalize_customer_id,
    process_customer_and_order,
    validate_order,
)
```

调用方固定版本从内部制品库安装即可，无需、也不应取得 projectA / projectB 的源码。

## 2. 客户编号标准化（委托 projectA）

### 接口

```python
normalize_customer_id(value: str) -> str
```

行为、返回与异常均委托 `company_shared_api.normalize_customer_id`：

- `value` 必须是 `str`。
- 删除全部空白 `\s` 与 ASCII 连字符 `-`，其余转大写。
- 结果不能为空。

| 条件 | 结果 |
|---|---|
| 合法字符串 | 返回标准化字符串 |
| 非字符串 | `PipelineError`（包装 `TypeError`） |
| 去分隔符后为空 | `PipelineError`（包装 `ValueError`） |

示例：`normalize_customer_id("  cn- 001-a ") == "CN001A"`。

## 3. B1 订单校验（委托 projectB）

### 接口

```python
validate_order(order: dict) -> None
```

行为、返回与异常委托 `order_api_b.validate_order`：

- 依次校验 `order_id`、`customer_id`、`amount`、`currency`。
- 合法时返回 `None`，不修改输入。
- 任一失败抛出 `PipelineError`（包装 `OrderValidationError`）。

金额 `amount` 要求：正则 `^(?:0|[1-9]\d*)\.\d{2}$` 且数值大于 0（如 `"0.01"`、`"10.25"`）。
币种 `currency` 要求：仅 `CNY`、`HKD`、`USD`（区分大小写）。

## 4. 组合管线

### 接口

```python
process_customer_and_order(customer_id: str, order: dict) -> str
```

步骤：

1. 用 projectA 归一化 `customer_id`。
2. 将归一化结果写入 `order["customer_id"]` 副本，再用 projectB 做 B1 校验。
3. 返回归一化后的客户编号。

任一步失败抛出 `PipelineError`。

## 5. 变更规则

依赖版本、输入约束、异常类型、组合语义任何变化都属于契约变化，必须发布新版本并同步更新本文档。