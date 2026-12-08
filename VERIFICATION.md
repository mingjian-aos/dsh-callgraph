# 验证状态 / Verification

> **这不是第三方独立审计。** 这是**可复现的自洽校验**：脚本、命令和本次输出都在仓库里；输入图从 Releases 下载。对外请说"可复核的验证"，不要说"已审计"。

**验证日期：** 2026-12-08（CST）
**验证对象：** `edges_ts.json`，28,159,090 B（发布包 `dsh-ts-callgraph-d81ba643.zip`）

- 图 MD5：`D81BA643E78D2C27873813ED3E893DA1`
- 发布包：`dsh-ts-callgraph-d81ba643.zip`，4,340,389 B
- 发布包 MD5：`a9f8078dcecae8521958d385b8de0c35`
- 溯源 commit：`2474deb60fbb8f21efd6e9034c1cee57cdeb7789`（`meta.git_dirty=true`，见下）；**对象版本** DeepSeek Harness `0.2.2-rc.1`（上游 `package.json`）
- 生成时间：`generated_at 2026-12-06T00:27:56+0800`

> **`git_dirty=true` 的口径含义**：该仓 `HEAD` 是空提交（`git ls-tree -r HEAD` 0 条、`status --porcelain` 62 行全 `??`），因此 `source_commit` **只能定位到"空树提交"这一层**，不能定位到具体文件内容。输入唯一性由建图侧的 `input_fingerprint.json`（`inputs_md5` / `content_fp.mismatch=0`）承担，该文件**不随仓分发**。⇒ 引用 `file:line` 一律以本图锚为准，不以 git 为准。

## 本次结果

| 检查 | 结果 | 日志 |
|---|---|---|
| `verify_graph.py` — 23 项自洽判据（读 zip 时 21 项：两项文件级锚校验由取图脚本承担）| **PASS 21 / FAIL 0** | [`verify_graph.txt`](docs/verification/2026-12-08/verify_graph.txt) |
| `query.py --selfcheck` — caller 键 / 边总数 | **PASS：14,879 / 58,343** | [`query_selfcheck.txt`](docs/verification/2026-12-08/query_selfcheck.txt) |
| `get_graph.py --check` — 发布包 md5 | **✓ 4,340,389 B / a9f8078d…** | [`get_graph_check.txt`](docs/verification/2026-12-08/get_graph_check.txt) |
| `export_csv.py` — 从 zip 重导边表 | **58,343 行（不含表头），与图内边数一致** | 见下方关键输出 |
| `smoke_test.py` — 9 项文档判据（含 S8 查看器自洽） | **PASS 9 / FAIL 0** | [`smoke_test.txt`](docs/verification/2026-12-08/smoke_test.txt) |
| `export_views.py` — 重导查看器四张切片 | **4 张切片 / 521 节点 / 641 边，重导后 html↔json 一致** | [`viewer.txt`](docs/verification/2026-12-08/viewer.txt) |
| `build_symbols.py` — 回填函数名 | **34,785 / 34,910（99.64%），冲突 0** | [`viewer.txt`](docs/verification/2026-12-08/viewer.txt) |

关键输出：

```text
verify_graph.py    汇总：总 21 / PASS 21 / FAIL 0
query.py --selfcheck    结论：PASS
get_graph.py --check    [check] ...4,340,389 B  md5 a9f8078dcecae8521958d385b8de0c35 ✓
export_csv.py          [ok] ... 58343 行（不含表头）
smoke_test.py          汇总：总 9 / PASS 9 / FAIL 0
export_views.py        4 张切片 / 521 节点 / 641 边（占全图 1.49% / 1.10%）
```

## 自己跑一遍

```bash
python scripts/get_graph.py          # 一次性：下载 + 校验 md5，落到 release/（约 4.1 MiB，不必解压）
python scripts/verify_graph.py       # 23 项自洽判据
python scripts/query.py --selfcheck
python scripts/export_csv.py
```

默认都读 `release/` 里的发布 zip；已解压的话把路径当参数传进去也一样（`python scripts/verify_graph.py edges_ts.json`——此时会额外跑 V01/V01b 两项文件级锚校验，共 23 项）。

期望结果就是上表四项；`verify_graph.py` 的期望值**写死在脚本里并绑当前图**，若图 md5 变了必须先重新对齐判据，**不允许改判据去迁就现图**。

## 判据能失败吗（负例）

能，两种跑法：**① 随仓负例**（`python scripts/verify_graph.py --mutate edge|split|position`，从发布包原样取边表、只改一处字段，分别判红 **5 / 3 / 1** 项，红了才算通过，日志 [`docs/verification/2026-12-08/verify_graph_negative.txt`](docs/verification/2026-12-08/verify_graph_negative.txt)）；**② 跨代负例**——把同一组断言指向**旧代图 g1**（`4A127B29…` / 63,786 边）时，**13 项判红**（V01/V01b 锚与字节、V02 边数、V03–V05 三源分账、V11–V14 自环四项、V20/V21 分侧、V22 注册边），另有 **10 项仍绿**（闭合式 6 项 + 不变式 4 项，见下）。
另有 4 项（悬空 / 键一致 / 证据齐全 / `source ∈ sources`）**在旧图上仍然成立**——它们是**结构性不变式，跨代恒真，没有代际判别力**，因此单列成 `INV` 组，改用**跨 7 代全量**验证：**7 × 4 = 28/28 PASS**。

> 这条负例是判据设计的一部分：**一条不会红的不变式，不能拿来当"这张图是对的"的证据**。

## 这份验证覆盖什么

- 图内部是否自洽：边数、三源分账、合流五式（S_a–S_e 中可仓内复算的四式）、自环两档（150→132，剔 18 = 10 塌缩 + 8 JSX）、站点和、分侧口径、注册边计数。
- 结构性不变式：ID 悬空、边键与边内符号一致、证据字段齐全、`source ∈ sources`。
- 脚本能不能用：CLI 查询、缺图提示、退出码、`--json` 结构、CSV 重导行数一致。

**不覆盖什么**

- **边级 precision / recall 未测**——没有语义 oracle 抽样。`edge_evidence_rate = 100%` 只证明"位置字段齐全"，**不证明"语义正确"**；
- 不是行/分支覆盖率；
- 没有第三方独立复算；
- 建图侧的分母口径（D 层 25,921）：**数值**随仓为 [`data/build_side/d_layer.json`](data/build_side/d_layer.json)（旧代图、已声明禁止与本图相算），**重算脚本与旧代图本身**仍不随仓。

完整口径与已知边界见 [`docs/caliber.md`](docs/caliber.md)，报告见 [`report/`](report/)。

## 发布包重打包说明（对外发布前）

- 发布包内 `edges_ts.json.meta` 与 `summary.json` 的 6 类路径 / 工单字段已脱敏（`workspace_root`、`s14_self_loop_root`、`self_loop.runtime.root`、`reg_graft.provenance` 的工单号与证据树路径）；
- **58,343 条边逐条未变**（脱敏前后对 `edges` 子树做规范化哈希，同值），判据仍 23/23 PASS；
- 图锚由 `97CD5EDEABD44DCAB712D25A950A5B92`（28,159,245 B）更新为 `D81BA643E78D2C27873813ED3E893DA1`（28,159,090 B），本文所有锚值均取自重打包后的产物；
- `metrics.json`（不随仓分发）内 `graph.md5` 仍是脱敏前原值。


