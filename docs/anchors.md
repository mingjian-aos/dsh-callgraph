# 两个锚点：为什么并存，怎么自己核

| 锚点 | 是谁 | 状态 |
|---|---|---|
| `97CD5EDEABD44DCAB712D25A950A5B92` | 建图侧原锚（脱敏前），28,159,245 B，2026-12-06 00:28 | **不随仓、不随 Release 分发**（`meta` 含内部工单号与证据树路径，不对读者开放）|
| `D81BA643E78D2C27873813ED3E893DA1` | 发布包实物（脱敏后），28,159,090 B，2026-12-06 00:28 | 随 Release 分发，可下载：`dsh-ts-callgraph-d81ba643.zip`（4,340,389 B / md5 `a9f8078dcecae8521958d385b8de0c35`）|

**为什么可以并用**：两者字节差 155 B，差异只在 `meta` 与 `reg_graft.provenance` 的 6 类字段（`workspace_root`、`s14_self_loop_root`、`self_loop.runtime.root`、工单号 ×2、证据树路径）；**58,343 条边逐条一致**（对 `edges` 子树做规范化哈希，前后同值），CSV 重导 md5 同为 `DCDD8EA309E48C412321FAFCA9A88C3D`，判据在两者上分别 **21/21（读 zip）** 与 **23/23（读裸图）** PASS。

**怎么自己核**（只读，约 2 分钟）：

```bash
python scripts/get_graph.py            # 先取图（约 4.1 MiB，落到 release/，不必解压）
python scripts/get_graph.py --check    # 期望 4,340,389 B / md5 a9f8078dcecae8521958d385b8de0c35
python scripts/verify_graph.py         # 期望：总 21 / PASS 21 / FAIL 0
python scripts/query.py --selfcheck    # 期望：caller 键 14,879 / 边 58,343
python scripts/export_csv.py --from-json --out /tmp/edges.csv   # 期望 58,343 行 / md5 DCDD8EA3…
```

**边界（先说清）**：报告与 README 里的数字都可以对着 `D81BA643` 复算；唯一需要额外载体的是语义轨那几项——它们的输入以**聚合快照**随仓（[`data/build_side/calls_recount.json`](../data/build_side/calls_recount.json) 954 B / md5 `35DB8BDD…`、[`data/build_side/d_layer.json`](../data/build_side/d_layer.json)），比率与闭包恒等式在仓内可算，`data/build_side/PROVENANCE.md` 写清每份快照钉住什么、哪一步验不了（计数本身需 site 级记录重数）。`metrics.json`、`input_fingerprint.json` 与 site 级记录仍属建图侧载体，**不随仓、不随 Release 分发**。

若你认为这不够，走 [数据 / 口径质疑模板](../.github/ISSUE_TEMPLATE/data-caliber-question.md)，写明你要复核哪一项、期望值与实得值。

> `D81BA643` 的 md5 与字节数见 [`release/MANIFEST.txt`](../release/MANIFEST.txt)；下载后先验 md5，再谈数字。

---

## 仓内产物的锚（2026-12-08 新增）

下面三件是**随仓发布、可用 md5 当场核**的产物（不依赖 Release）：

| 产物 | 字节 | md5 | 怎么核 |
|---|---|---|---|
| `data/symbols.json`（sym → 名字） | 1,431,946 | `5C466A39DC9DA304EC17D9BB82F8D918` | 覆盖计数与输入 md5 由 `smoke_test.py` S8 校验 |
| `viewer/dsh-views.json`（四张切片） | 347,706 | `89AA86155663924FFF100E25A3CA018C` | 重跑 `python scripts/export_views.py` 应逐字节一致 |
| `viewer/dsh-viewer.html`（单文件查看器） | 328,400 | `33196D097CF89A04232A763654A9575E` | html 内联数据必须等于上面的 json（S8 判红） |

`viewer/viewer-template.html`（65,400 B / `422D51C305C7171BD5B2DCAAB32E3F5D`）是壳子，来自同作者的
acd-callgraph `viewer/`（MIT），改动仅限文案；它不含数据，所以不参与锚校验。


