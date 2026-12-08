# data/build_side/ 快照来源与锚值

这里的文件是**建图侧聚合快照**，不是图本身的一部分，也不是新数据分发：它们只用来让报告里那三个"分母在建图侧"的比率，也能在仓内按闭包恒等式当场核一遍。

| 文件 | 字节 | md5 | 原始来源（不随仓分发） | 它钉住什么 |
|---|---|---|---|---|
| `calls_recount.json` | 954 | `35DB8BDD49A521BC83A8F694F62E5AE7` | 证据归档 `G-M/out/calls_recount.json`（原件 md5 与本文件逐位相同，未改写） | 953,663 条调用点的去向：external 623,782 / resolved_in_repo 320,922 / unresolved 8,959，以及 unresolved 的四类十九格矩阵 |
| `d_layer.json` | 1,436 | `34F52C283D1A131AFE4916BBC9D6B620` | 证据归档 `G-D/out/a1_d1.json`（源 md5 `B193035385D21B5261A1CF8B42A93571`，11,584 B） | 旧代图的 D 层分母 25,921 与 touched 3,120；已删 `entries[].paths` / `samples` 等含绝对路径的字段 |

## 这两份快照能验什么、不能验什么

**能验（仓内即可完成）：**

- 闭包恒等式：`623,782 + 320,922 + 8,959 = 953,663`（`external + resolved_in_repo + unresolved = lines`），不成立就说明快照被改过。
- 比率：`320,922 ÷ (953,663 − 623,782) = 320,922 ÷ 329,881 = 97.2842%`；`623,782 ÷ 953,663 = 65.4091%`；`3,120 ÷ 25,921 = 12.0366%`。
- 一致性：`unresolved_reason` 四类合计 8,959，`unresolved_matrix` 十九格合计同为 8,959。

**不能验：**

- **你自己**数不了计数——那要 953,663 条 site 级记录（含 `file:line`）重数一遍，原件 705.1 MB，不随仓分发。但**我们数过一次并留了记录**：见 [`docs/verification/2026-12-08/recount_calls.txt`](../../docs/verification/2026-12-08/recount_calls.txt)——逐行扫 `"resolution"` 字段，得 `external 623,782 / resolved_in_repo 320,922 / unresolved 8,959`，与快照**逐项相同**；原件 md5 `12F4653F3D2D7CCE9C1532A4356CA8DC` 正是快照里 `calls_md5` 记的那个。
- `calls_recount.json` 里 `calls_md5 = 12F4653F3D2D7CCE9C1532A4356CA8DC` 是调用点清单的指纹；那份清单不随仓分发，只能作为出处线索。

## 许可

与仓库同许可（代码 MIT / 文档与数据 CC BY 4.0），见 `LICENSE`、`LICENSING.md`。
