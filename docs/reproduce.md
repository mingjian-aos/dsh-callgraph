# 复现指引（四级：L0 / L1-a / L1-b / L2–L3）

> 本页只讲**怎么跑、期望看到什么、跑不出来怎么查**。每个数字的定义见 [`caliber.md`](caliber.md)；
> 两个锚点的区别见 [`anchors.md`](anchors.md)。

## 前置条件

- **Python 3.9+**，`query.py` / `verify_graph.py` / `export_csv.py` / `get_graph.py` **只用标准库**（`json` / `zipfile` / `hashlib` / `urllib`），**不需要 pip install 任何东西**。
- **不需要 Node、不需要解压 zip**：脚本用 `zipfile` 直读包内成员。
- `scripts/make_figure.py` 是唯一例外（出图用，需 matplotlib），它**不参与**任何判据。
- 三条纪律：**不跨口径相加减**、**不改脚本里的期望值**、**证据完整 ≠ 语义正确**。

---

## 第 0 步：取图（一次性，约 30 秒）

```bash
python scripts/get_graph.py          # 下载 + 校验 md5 → release/
python scripts/get_graph.py --check  # 已有本地包时只校验，不下载
```

期望输出（尾部）：

```
[check] release\dsh-ts-callgraph-d81ba643.zip  4,340,389 B  md5 a9f8078dcecae8521958d385b8de0c35 ✓
```

手动下载等价于同一步（落盘到 `release/` 同名即可）：

```powershell
Invoke-WebRequest "https://github.com/mingjian-aos/dsh-callgraph/releases/latest/download/dsh-ts-callgraph-d81ba643.zip" -OutFile release\dsh-ts-callgraph-d81ba643.zip
```

---

## L0：只读，零门槛

不装任何东西，只看两件事：

| 核什么 | 怎么核 | 期望 |
|---|---|---|
| 包体 md5 | Windows：`certutil -hashfile release\dsh-ts-callgraph-d81ba643.zip MD5`；Linux/macOS：`md5sum` / `md5` | `a9f8078dcecae8521958d385b8de0c35` |
| 包体字节数 | 资源管理器 / `ls -l` | `4,340,389` |

然后读报告 [`../report/DSH-TS调用图技术报告-v1.0.md`](../report/DSH-TS调用图技术报告-v1.0.md) 与 CSV（15 列，Excel 直开；`sources` 含 `runtime` 即双证边，共 2,278 条）。

> L0 能打掉的是"你有没有拿到对的东西"，打不掉"图本身自不自洽"——那要 L1。

---

## L1-a：23 项自洽判据

```bash
python scripts/verify_graph.py                    # 读 release/ 下的默认包
python scripts/verify_graph.py 别的路径\图.zip    # 位置参数可指定任意 zip / edges_ts.json
```

**读 zip 时输出 21 项**（另 2 项是文件级锚校验，由 `get_graph.py` 那一步完成，见上）。期望尾部：

```
汇总：总 21 / PASS 21 / FAIL 0

图自洽。逐边复算 = 声明值，合流五式闭合，自环两档闭合，不变式 0 违规。
```

判据覆盖：ID 悬空、边证据完整率、`Σcall_site_count` 闭合、`test_side` 分账、`static-reg` 与注册表 graft 一致、自环两档分类、匿名桶规模等。每项都写死期望值，**不是"打印出来看看"**。

### 负例（这条比正例更能说明判据不是摆设）

**随仓就能跑，不需要旧包**——脚本从发布包里原样取出 `edges_ts.json`，只改一处字段：

```bash
python scripts/verify_graph.py --mutate edge      # 删一条边：期望判红 5 项 V02·V03·V07·V19·V21
python scripts/verify_graph.py --mutate split     # static 改 runtime：判红 3 项 V03·V04·V18
python scripts/verify_graph.py --mutate position  # 抹掉 caller_line：判红 1 项 V17
```

**红了才算通过**（退出码 0）；变异后仍全绿则退出码 1 并打印"负例不成立"。真实输出见 [`verification/2026-12-08/verify_graph_negative.txt`](verification/2026-12-08/verify_graph_negative.txt)。

**跨代负例**：把断言指向旧代图（旧锚 `97CD5EDE…` / 28,159,245 B，**脱敏前原包、不随仓分发**）时应当判红 13 项——这一条只能由持有内部原包的人复核，公开读者用上面的 `--mutate` 即可获得同等强度的证据。

---

## L1-b：从 zip 重导边表

```bash
python scripts/export_csv.py                     # 默认输出 DSH-TS调用图-v1.0-edges.csv
```

期望：**58,343 行**（含表头则 58,344 行），md5 与 [`../release/MANIFEST.txt`](../release/MANIFEST.txt) 逐位相同：

```
DCDD8EA309E48C412321FAFCA9A88C3D   DSH-TS调用图-v1.0-edges.csv   11,669,487 B
```

这一步验的是"包内 CSV 与包内 JSON 是同一次产物"——如果两者对不上，说明包被拼接过。

---

## L1 总账：一条命令验证全部

```bash
python scripts/query.py --selfcheck
```

期望：

```
caller 键 14,879 / 边 58,343
期望     14,879 / 58,343
结论：PASS
```

退出码 `0` 成功 / `1` 无命中 / `2` 参数错误 / `3` 自检不一致。

---

## L1-c：文档自检（改过文档就跑）

```bash
python scripts/smoke_test.py
```

期望 **9 项全 PASS**（本仓当前的真实输出见 [`verification/2026-12-08/smoke_test.txt`](verification/2026-12-08/smoke_test.txt)）：

| 判据 | 查什么 |
|---|---|
| S1 | 42 个必需文件齐全（许可 / 引用 / 变更记录 / 锚点 / 中英文档 / 查看器 / 符号表 / 脚本） |
| S2 | 图 md5 与包名在 `README.md`、`release/MANIFEST.txt`、`docs/anchors.md` **三处**一致；包 md5 与 MANIFEST 一致 |
| S3 | `md` 文件里的**相对链接**全部可达（篇数按当前目录实算，外链不查） |
| S4 | 中文 README 与 `README.en.md` 的千分位数字集合**完全相同**（防两版数字漂移） |
| S5 | 文档引用到的 `scripts/*.py` 全部真实存在 |
| S6 | 5 组中英对照（README / 导读 / faq / caliber / 报告）标题数与表格分隔行数一致、千分位数字集合相同 |
| S7 | `data/denominators.json` 绑当前图；T1 14 条都带字段路径；T2 3 条都带 tier 与 caveat；两份快照的 md5/字节与索引记录**实算一致**；`external + resolved_in_repo + unresolved = lines` 闭包成立 |
| S8 | 查看器自洽：`viewer/dsh-views.json` 的 meta 锚值等于当前图；每张切片的 `stats` 与实际节点/边数相等；边的两端都在切片内；节点 id 符合壳子约定；`dsh-viewer.html` 内联数据与 json **逐字节一致**；符号表覆盖计数闭合且输入 md5 正确 |

它对**图数据零依赖**——删掉 `release/` 下的包也能跑，所以可以放进任何 CI 而不必先取图。

---

## L1-d：分母索引与图是否同步（需要图）

```bash
python scripts/build_denominators.py --check
```

期望 `一致：data/denominators.json（可复算 14 条 / 非可复算 3 条）`（3 条即 T2，由 `data/build_side/` 快照支撑）。这条检查的是"每个百分比的分子分母仍与当前图对得上"——图换代后它会报不一致，此时重跑不带 `--check` 的命令重新生成即可，**不要手改 JSON**。

---

## L2 / L3：需要引擎，本仓不提供

| 级 | 内容 | 为什么这里不提供 |
|---|---|---|
| L2 | 拿一个小 TS 工程端到端建图 | **引擎不在本仓**，也不随 Release 分发 |
| L3 | DeepSeek Harness 全量重打（466 执行单元 / 431 指纹单元） | 单次时长**未埋点**，因此**不提供累计值**；重跑还需自行取到 commit `2474deb…` 的源码（MIT） |

要按同一口径给自己的仓库出图：开 issue 的**可行性通道**，留 repo 地址与规模，我们回一次可行性判断，不承诺排期（见 [`faq.md`](faq.md) 第 11 条）。

---

## 跑不出来怎么办

| 现象 | 原因 | 处理 |
|---|---|---|
| `找不到图：release/...zip` 并打印下载地址 | 没取图（`git clone` 不带图） | `python scripts/get_graph.py` |
| `打不开 zip：BadZipFile` | 下载被截断（常见于代理） | 重下，核对字节数 `4,340,389` |
| `结论：FAIL`（selfcheck） | 图不是本锚，或脚本被改过 | 先核 md5；再 `git diff scripts/` |
| `verify_graph` 有 FAIL 行 | 图与期望值不符 | **不要改期望值**：先核这是不是 `d81ba643` 那个包 |
| CSV 打开中文乱码 | 文件是 `utf-8-sig` | Excel「数据→从文本」选 UTF-8；或 `python scripts/export_csv.py` 重导 |
| 路径含中文/空格报错 | 未加引号 | 命令里给路径加引号，或用 `--graph` / 位置参数传引号包裹的路径 |

## 复现记录（建议抄一张留档）

| 项 | 你的结果 | 期望 |
|---|---|---|
| 包 md5 / 字节 | | `a9f8078d…` / `4,340,389` |
| 图 md5 / 字节 | | `D81BA643…` / `28,159,090` |
| `verify_graph` 汇总 | | `21 / 21 PASS / 0 FAIL` |
| `query.py --selfcheck` | | `14,879 / 58,343 PASS` |
| `export_csv` 行数 / md5 | | `58,343` / `DCDD8EA3…` |

四项全对，你手上的就是这张图；任何一项不对，先查包，不要查结论。

