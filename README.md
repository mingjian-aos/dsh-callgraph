# DSH · TypeScript 调用图（编译器级静态 + 运行时合流）

[![smoke](https://github.com/mingjian-aos/dsh-callgraph/actions/workflows/smoke.yml/badge.svg)](https://github.com/mingjian-aos/dsh-callgraph/actions/workflows/smoke.yml) [![release v1.0](https://img.shields.io/badge/release-v1.0-blue)](https://github.com/mingjian-aos/dsh-callgraph/releases/latest)

## 一页摘要

> 给「只想拿结论」或「要把结论转述出去」的读者与模型。全部数字绑图锚 `D81BA643…`；口径见 [`docs/caliber.md`](docs/caliber.md) §0.1 与 §0.2。

- **对象**：DeepSeek Harness（TypeScript monorepo，`0.2.2-rc.1`，溯源 commit `2474deb…`），静态主源是 `tsc 6.0.3` 类型检查器
- **规模**：**58,343 边 / 34,911 图论节点 / 14,879 调用方**；仅被调 28,913；自环 132（真递归，另清 18 条塌缩与 JSX 假阳）
- **来源**：`static` 58,031 ＋ `static-reg` 119 ＋ `runtime` 193 ＝ 58,343；静态侧已达 58,150（**99.67%**），合流只补 193 条（0.33%）
- **证据**：每条边带 `caller_file:line` 与 `callee_file:line`（**100.00%**，58,343 / 58,343）；tsc 与运行时同时确认的**双证 2,278**（3.90%）
- **两个最容易混的比率**：语义轨解析率 **97.2842%**（320,922 / 329,881，**站点尺**）；产品源码边 **32,559（口径 1b）/ 生产边 58,343（口径 1）**——不叫"覆盖率"
- **缺口公开**：匿名聚合桶 **16,117**（27.6%）、未解析 **8,959**（四类五桶）、D 层 gap 分母 25,921 建于旧代图
- **不宣称**：边级 precision / recall **未测**；"证据 100%"只证明位置字段齐全，不证明语义正确
- **许可**：数据与文档 CC BY 4.0（署名 ＋ 保留图 md5 与 commit），脚本 MIT

**转述前必读**：`5,495` / `5,547` / `5,497` 是三个不同的量，**不可相减**；站点尺与边尺无换算系数；本图与 acd-callgraph 不可相除。详见 [`docs/caliber.md`](docs/caliber.md) §0.1。

> **明鉴AOS** · Agent 操作系统 · 工具总线 / 权限 / 任务 / 长期记忆 / 个人网关 · [主页](https://github.com/mingjian-aos)（本页是其中一块：M3 调用图引擎的 TS 落地）

> **EN** — A function-level call graph for a real TypeScript monorepo (DeepSeek Harness),
> **58,343 edges / 14,879 callers**, built on the TypeScript compiler's own type checker
> (`tsc 6.0.3`, `resolve_method=tsc_checker` on 100% of static edges) and fused with runtime
> instrumentation plus a declaration-registry layer. Research preview: this repository
> ships **data, method and criteria**, not a product and not an engine.
>
> 在 **DeepSeek Harness**（pnpm workspace monorepo，MIT / Cordis 插件体系）上的实证：
> **每一条边都能回答三件事——谁调用谁、这一行是不是真的调用点、这个结论是哪一层给出的。**

> **全量图不在 git 里。** `edges_ts.json` 解压后 **28 MB**，从 **[Releases](https://github.com/mingjian-aos/dsh-callgraph/releases/latest)** 下载压缩包（约 **4.1 MiB**，附 MD5）；一条命令即可：`python scripts/get_graph.py`。下载与校验说明见 [`FULL_GRAPH.md`](FULL_GRAPH.md)。

> **验证状态（2026-12-08）：** 23 项自洽判据（读 zip 时 21 项：两项文件级锚校验由取图脚本承担）**全 PASS**、`query.py --selfcheck` **14,879 / 58,343 PASS**、CSV 重导 **58,343 行一致**；图 md5 `d81ba643…`。命令与本次原始输出见 [`VERIFICATION.md`](VERIFICATION.md)。**这不是第三方审计**，是可复现的自洽校验。

**三分钟读完的路径**：下面的**「结果」**（三个结论数字）→ **「来源分账」**（三样我们认为是稀缺的东西）→ **「它不是什么」＋「匿名聚合桶」**（我们没做到的部分）。

**只有 15 分钟**：读 [`导读.md`](导读.md)（含配图「最后一公里」与五条能当场打的判据）。**English**: [`README.en.md`](README.en.md)。**先问再读**：[`docs/faq.md`](docs/faq.md)。

状态：**research preview**（研究预览）

issue 只开两条通道：

- **数据与口径质疑** —— 请带口径名与绑图 md5，说清哪个数字、按哪个定义；
- **建图可行性咨询**（想给自己的仓库出一张同口径的图）—— 留 repo 地址与规模，我们回**一次**可行性判断，**不承诺排期**。

**不接受**"能不能支持 X 语言/框架"这类功能请求。

**暂不接受 PR**：本仓是数据发布，改数字或改脚本请先走上面两条 issue 对齐口径。

---

## 它是什么 / 不是什么

**是什么**

- 一个 **TS/TSX/JS 函数级调用关系图**的构建方法与量化结果；
- 在一个真实 monorepo 上的完整实证：**tsc 语义解析、运行时插桩、声明式注册表** 三类来源合流；
- 一份**可核**的报告：每个数字都标了 `[实测]`（直读产物 + 字段路径）或 `[推导]`（附公式），**禁止跨口径相减/相除**；
- 一套**能失败的判据**：`scripts/verify_graph.py` 23 项写死期望值；负例随仓可跑——`--mutate edge|split|position` 各改一处字段，判红 5 / 3 / 1 项。

**不是什么**（同等重要）

- 不是 IDE、不是静态分析产品，不做图形编辑器；**`viewer/` 只是四张局部切片的证据查看器（占全图 1.49% / 1.10%），不是全图浏览器**（全量看边用 `query.py` 或 CSV）；
- 不是引擎：**建图引擎不在本仓**，本仓交的是数据、方法、判据与口径；
- **不宣称精度**：边级 precision / recall **未测**（没有语义 oracle 抽样）。"证据 100% 齐全"只证明位置字段完整，**不证明语义正确**；
- 不宣称"覆盖率"：本工具不产出行/分支覆盖，叫覆盖率会与 gcov 口径混淆；
- 不承诺跨语言：已实证对象只有 TS/TSX/JS 的一个仓。

---

## 结果（DeepSeek Harness）

| 指标 | 值 |
|---|---:|
| 图锚点 MD5 | `D81BA643E78D2C27873813ED3E893DA1`（28,159,090 B，2026-12-06 00:28） |
| 图锚点（发布包） | `dsh-ts-callgraph-d81ba643.zip` — 4,340,389 B / md5 `a9f8078dcecae8521958d385b8de0c35` |
| 溯源 commit（`git_dirty=true`） | `2474deb60fbb8f21efd6e9034c1cee57cdeb7789` |
| 对象版本（上游 `package.json`） | `0.2.2-rc.1` |
| tsc 版本 | `6.0.3` |
| 调用方节点 | **14,879**（含 1 个匿名聚合桶，见下） |
| 被调节点（仅被调） | 28,913 |
| 图论节点（caller ∪ callee） | **34,911** |
| 边总数 | **58,343** |
| 静态独有边 | **55,753**（95.57%） |
| ≥2 源交叉确认的边 | **2,278**（3.90%） |
| 动态合流新增边 | **193**（0.33%） |
| 语义轨解析率（剔 external） | **97.2842%**（320,922 / 329,881） |
| 边证据完整率 | **100.00%**（58,343 / 58,343） |
| ID 悬空 | **0**（caller 悬空 0 / 边键错位 0） |
| 测试树边（口径 1b，查询期过滤） | 25,784（产品源码边 **32,559**） |

> **这一行与其他行的差别，不在「能不能算」，在「拿什么算」**：语义轨解析率（320,922 / 329,881）需要 953,663 条调用点的去向。图里只有聚合后的 58,343 条边，所以这一行**改用建图侧聚合快照**：[`data/build_side/calls_recount.json`](data/build_side/calls_recount.json)（954 B，md5 `35DB8BDD…`，随仓）给出 `external 623,782 + resolved_in_repo 320,922 + unresolved 8,959 = 953,663` 的闭包，比率与闭包**在仓内即可当场算完**。那些计数不是抄来的：我们用 md5 锚定的 **705.1 MB** site 级原件（`calls.jsonl`，`12F4653F…`）逐行重数过一次，`external / resolved_in_repo / unresolved` 三项与快照**逐项相同**（日志 [`docs/verification/2026-12-08/recount_calls.txt`](docs/verification/2026-12-08/recount_calls.txt)）；原件不随仓，所以读者的复核止于「快照 md5 + 闭包恒等式」。

> **每个百分比的分母出处**：[`data/denominators.json`](data/denominators.json) 把比率分成两层——**T1** 14 条，分子分母都是图内字段路径，对着 `D81BA643` 逐条可算；**T2** 3 条（语义轨解析率、外部占比、D 层触达率），分子分母来自 [`data/build_side/`](data/build_side/) 的聚合快照（带 md5、随仓），比率可算但每条都写明「能验到哪一步」。该文件由 [`scripts/build_denominators.py`](scripts/build_denominators.py) 从图与快照现算，`--check` 可校验是否同步；快照被改动而索引没跟，`smoke_test.py` 的 S7 会 FAIL。

> **这里刻意不叫"覆盖率"**：用的是「**产品源码边 32,559 / 生产边 58,343**」两个口径名。前者是查询期过滤出来的、不删边；后者是写图口径。为什么两个数能同时成立，见 [`docs/caliber.md`](docs/caliber.md) §2.1。

> **本图和 ACD（FFmpeg）那套数字不能相除、不能类比**：不同两域，来源形态也不同——ACD 的合流补了 24.9%，本图的合流只补 0.33%。原因写在下面「来源分账」，这是我们主动摆出来的差别，不是漏算。

### 这张图的位置：比什么、不比什么

**不比边数、不比覆盖率。** 跨域比边数是拿不同分母相除；比覆盖率要先有语义 oracle，我们没做也不打算假装做了。能比、且只需自证的，是**证据形态**：

| 证据形态 | 典型做法 | 能给出 / 给不出 |
|:--|:--|:--|
| 名字级 | `ctags` / `cscope` 一类文本索引 | 名字出现的位置；同名不同定义不区分，没有调用目标绑定 |
| 索引级 | LSP / 代码索引（SCIP、Kythe 一类） | 引用与调用层级，精确到定义；绑定质量取决于索引器对类型的掌握程度，动态派发与生成代码常退化 |
| 语义级 | 编译器 / 类型检查器（tsc、clang 一类） | 调用目标绑定到具体声明并带位置；宏、模板实例、运行时分派是结构性盲区 |
| 运行时级 | 插桩 / trace（FATE、eBPF 一类） | 真正执行过的调用；没跑到的分支看不见，且需要可独立起进程的入口 |

本图落在**语义级为主 + 运行时级补一小块**的配比：58,150 / 58,343 来自 tsc 语义解析，运行时只补 193 条（0.33%），另外 2,278 条拿到双证。姊妹仓 [acd-callgraph](https://github.com/mingjian-aos/acd-callgraph) 是反过来的配比（运行时 39.6%）——那是 C 的函数指针决定的，**不是它做得更勤，也不是我们做得更省**。

> 上表只描述"证据形态"，不评价任何具体工具的实现质量；同一格里的工具差别很大。真要逐条比"同一份代码谁的图更准"，只有一种做法：同一代码库、多工具出图、逐边对账（overlap / precision）。**我们没有做这件事**，所以本仓不发布任何"优于 XX"的结论。

只写在自己账上、不靠贬低别人成立的四条：

1. 每条边都带 `caller_file:line` 与 `callee_file:line`（100.00%，58,343 / 58,343）；
2. 证据分级可查：`tsc` 55,872 条、`runtime` 2,471 条，其中双证 2,278 条；
3. 缺口不是空白而是**有名字的桶**：匿名聚合桶 16,117 条、未解析 8,959 条分四类五桶、D 层旧代分母单独声明不许相算；
4. 每个百分比的分子分母都能在发布物里算（T1 14 条图内、T2 3 条配快照，见 [`data/denominators.json`](data/denominators.json)）。


### 来源分账（3 类产出边 / 3 个引擎）

| 层 | 方法 | 主源边数 | 独占贡献（其他层发现不了的边） |
|:--:|:--|--:|--:|
| S | tsc 语义解析（`Program` + `TypeChecker`，接口→实现用 `isTypeAssignableTo` 二次校验）| **58,031** | **55,753** |
| S-reg | 声明式注册表（人工判词的注册依赖，无调用语句）| **119** | **119** |
| D | 运行时插桩（V8/loader 采集 + 符号回算）| **193** | **193** |

> 两列口径不同，**禁止相加**。「独占贡献」已含在主源边数之内。`Σ 主源 = 58,343`。
>
> **三个引擎，真正产出边的只有 3 类标记**：`static` / `static-reg` / `runtime`。没有第 4 类，也没有 LLM 层（本图冻结为 0 条）。

> **为什么合流只补 0.33%**：静态层已拿到 **99.67%**（58,150 / 58,343）。4,889 条运行时记录里，**3,876 条记录（79.3%）命中静态已有的键，去重后为 2,278 条边**，只能给这些边加盖 runtime 证据章，不能新增边。**这张图的卖点不是"覆盖更多"，是"每条边的出处更清楚"。**

**交叉确认 2,278 条边的机制**：tsc 说它存在，运行时证明它真的跑过 ⇒ 证据等级从 `tsc` 提升为 `runtime`。这是全图证据质量最高的一批（占 3.90%）。

![最后一公里](最后一公里.png)

> 图由 [`scripts/make_figure.py`](scripts/make_figure.py) 从 `edges_ts.json` 现算生成；三面板的读法与"为什么合流只补 0.33%"的解释见 [`导读.md`](导读.md)。

---

## 一个必须知道的结构特征：匿名聚合桶

图里有一个 caller ID 叫 `<anonymous:collapsed>`，挂在它下面的是 **16,117 条边（27.6%）**。

| 项 | 值 |
|---|---:|
| 该 ID 下的边 | 16,117 |
| 覆盖的 `caller_file` | 3,056（占 4,912 个 caller 侧文件的 62.2%）|
| 这些边的 `(file, line)` 去重数 | **15,355**（位置逐条真实，各不相同）|
| 这些边的 `callee_sym` 去重数 | 16,117（无重复）|

⇒ **边的位置没有失真，问题只在"谁在调"被折成了一个名字。** 因此：

- 扇出最大 **16,117 没有意义**，真实具名 caller 是 **14,878**；
- 按 caller 排序的前 N 名、社区发现会被这个桶污染；
- 修复路径是把匿名调用点分配位置级唯一 ID，**尚未做**（[`docs/caliber.md`](docs/caliber.md) §2.6；边界登记见 §5 第 3 条）。

---

## 先看什么（零安装，30 秒）

```bash
python scripts/get_graph.py            # 一次性：下载 + 校验 md5，落到 release/（约 4.1 MiB，不必解压）
python scripts/query.py --selfcheck    # 应报 14,879 / 58,343，退出码 0
```

三条真实查询（都是本图的实际输出）：

| 想看 | 命令 | 输出要点 |
|---|---|---|
| 某个调用点调了谁 | `python scripts/query.py --at vendor/cordis/src/registry.ts:320 --limit 2` | `registry.ts:320 -> fiber.ts:357` ｜ sites=364 ｜ source=static ｜ evidence=tsc |
| 某个文件里所有出边 | `python scripts/query.py --callees session-format-v1-to-v2/src/codec.ts --limit 3` | 9 个 caller / 19 条出边；其中一条 `sources=runtime+static`（双证）|
| 谁调了某处 | `python scripts/query.py --callers codec.ts:79` | 0 命中——因为 79 是**调用点**行不是被调声明行；按位置查出边请用 `--at` |

> **为什么不能按函数名查**：图内只存 16 位 `sym_id`（`sha1(file#fn#container#name)[:16]`），**不存函数名**。名字单独放在 [`data/symbols.json`](data/symbols.json)（34,785 个，占 99.64%，由 build 侧 953,663 条 site 记录回填，md5 绑 `12F4653F3D2D7CCE9C1532A4356CA8DC`）：拿 `sym_id` 去这张表换名字即可，或先用 `--at`/`--callees` 定位到文件行，或直接用 CSV。

`--limit` 只截断打印、总数照样报；`--json` 出机读版；退出码 0 成功 / 1 无命中 / 2 参数错误 / 3 自检不一致。

**要图形化**：直接双击 [`viewer/dsh-viewer.html`](viewer/dsh-viewer.html)——单文件、自带数据、不用起服务器、不用装任何东西。四张切片（`main` 的 173 条出边 / 匿名聚合桶 / 生产侧被调最多的 `effect` / 双证最密的邻域），点节点看逐边证据（哪几层各自看到、调用点行号）。切片合计 521 节点 / 641 边，占全图 1.49% / 1.10%，页脚与右栏都写明"非全图"；全量查询仍走 `query.py`。数据由 `scripts/export_views.py` 从 zip + `data/symbols.json` 重导，`smoke_test.py` 的 S8 校验 html 与 json 是否同步。

CSV 仍是给 Excel 与批处理的：`DSH-TS调用图-v1.0-edges.csv`（15 列，Excel 直开；`sources` 含 `runtime` 的即双证边）。

---

## 复现（三级，按需选）

### 第 0 步：先取图（一次性，约 30 秒）

`git clone` 下来**没有图，也没有 zip**——28 MB 的 JSON 不进 git。任选一条：

```bash
python scripts/get_graph.py     # 下载 + 校验 md5，落到 release/（约 4.1 MiB）
```

```powershell
# 不想跑脚本就手动下（Windows PowerShell）
Invoke-WebRequest "https://github.com/mingjian-aos/dsh-callgraph/releases/latest/download/dsh-ts-callgraph-d81ba643.zip" -OutFile release\dsh-ts-callgraph-d81ba643.zip
```

**不必解压**：`query.py` / `verify_graph.py` / `export_csv.py` 都直接读 zip。拿到后先跑 `python scripts/query.py --selfcheck`，应报 **14,879 / 58,343**（退出码 0）。缺图时脚本会直接把下载地址打出来。

| 级 | 做什么 | 门槛 |
|---|---|---|
| **L0** | 只读报告与 CSV；比对 md5 | 零，不需要装任何东西 |
| **L1-a** | `python scripts/verify_graph.py` —— 23 项自洽判据，期望 **全 PASS** | Python，约 20 秒 |
| **L1-b** | `python scripts/export_csv.py` —— 从 zip 重导边表，期望 **58,343 行** | Python，约 10 秒 |
| **L1-c** | `python scripts/smoke_test.py` —— 9 项文档判据（文件齐全 / 锚值三处一致 / 链接可达 / 中英数字一致 / 脚本引用存在 / 中英对照结构一致 / 分母索引绑当前图 / 查看器数据自洽），期望 **9/9 PASS** | Python，约 1 秒 |
| **L1-d** | `python scripts/build_denominators.py --check` —— 14 条比率的分母索引是否仍与图同步 | 需图，约 2 秒 |
| **L1-e** | `python scripts/export_views.py` —— 从 zip 重导查看器四张切片与 html，期望 4 个切片 / 521 节点 | 需图，约 5 秒 |
| **L2** | 拿一个小 TS 工程端到端建图 | **引擎不在本仓** |
| **L3** | DeepSeek Harness 全量重打（466 执行单元 / 431 指纹单元）| 单次时长未埋点，**不提供累计值** |

> **L2 / L3 的前提**：建图引擎**不随仓、不随 Release 分发**。本仓交的是数据、方法、判据与口径。要按同一口径给自己的仓库出图，开一条 issue 写清 repo 地址与规模即可。

逐级命令、**期望输出原样**与跑不出来的排查表：[`docs/reproduce.md`](docs/reproduce.md)。

**每个数字的定义、已知边界、6 类缺口归因**，见 [`docs/caliber.md`](docs/caliber.md)。这份文档刻意不含数值表——数值只有一处：报告与图本身。

---

## 拿到之后怎么用

1. **拿到图**：`python scripts/get_graph.py` 一条命令（下载 + 校验 md5，落到 `release/`）；也可以手动从 Releases 下到 `release/`。**不用解压**——脚本用标准库 `zipfile` 直接读那个包。**不装依赖，只用标准库**（Python 3.9+）。
2. **查一条边**：`python scripts/query.py --edge 00021fedc9cf45ae 283170cd46cfa035`
   → `registry.ts:320 -> fiber.ts:357` ｜ `kind=call` ｜ `sites=364` ｜ `source=static` ｜ `evidence=tsc` ｜ `method=tsc_checker` ｜ `side=src/src`
3. **导出边表**：`python scripts/export_csv.py` → `DSH-TS调用图-v1.0-edges.csv`（15 列）。

**本仓不提供引擎侧 `query_call_graph` 接口**，这里给的是只读脚本。

---

## 许可与边界

- **报告与图数据**：CC BY 4.0（可引用，需署名并保留 md5 与 commit）
- **本仓脚本**：MIT
- 标准许可文本：[`LICENSE`](LICENSE)（**CC BY 4.0 全文**，覆盖 `report/`、`docs/`、根目录文档，以及随 Release 分发的图数据）/ [`LICENSE-MIT.txt`](LICENSE-MIT.txt)（`scripts/`）
- 为什么根 `LICENSE` 只放 CC BY 4.0：GitHub 与多数合规扫描只读**一个** `LICENSE`，放索引或双语摘要会被判成 `NOASSERTION`。两个标准文本都完整存在：**数据与文档走 CC BY 4.0（署名 + 保留图 md5 与 commit），脚本走 MIT**，两者只在各自范围内生效、不互相替代。
- 双许可的**范围表、署名条件与第三方声明**见 [`LICENSING.md`](LICENSING.md)；**两个锚点**（发布锚 `D81BA643…` / 建图侧原锚 `97CD5EDE…`）的区别与核法见 [`docs/anchors.md`](docs/anchors.md)。
- **DeepSeek Harness 源码**：不在本仓。复现请自行取到 `2474deb…`，遵守其 MIT 条款。
- 本仓只分发**分析结果**（符号 ID、文件路径、行号、计数），**不分发任何源码片段**。
- 本仓与 DeepSeek **无隶属、赞助或背书关系**；产品名称与标识归其所有者，本仓仅在事实性说明中提及。

---

## 关于

**明鉴AOS（Agent 操作系统）** —— 管五件事：工具总线、权限、任务、长期记忆、个人网关。
**不管模型，也不做 IDE。**

本仓是**调用图引擎**在 TS 域的一次对外实证。C/C++ 是另一条线（见 [acd-callgraph](https://github.com/mingjian-aos/acd-callgraph)）；两条线共用一套口径纪律，**但数字不可互算**。

同一上游 DSH（0.2.2-rc.1）还用于多岗位集群协作套件：[mingjianaoscluster](https://github.com/mingjian-aos/mingjianaoscluster)（中枢调度 + 常驻多岗，Windows，MIT）；本仓调用图可作为理解 DSH 内部实现与插件机制的参考。

**能证明的范围只有这一张图**——58,343 条边、23 项判据、缺口账全开；别的工程不是跑不了，是没在这个仓里跑给你看，所以数字只绑这一个图 md5，不外推。

引用请用 [`CITATION.cff`](CITATION.cff)（含作者、发布锚与建图侧原锚标识）；版本与重打包记录见 [`CHANGELOG.md`](CHANGELOG.md)。

阅读路线：[`导读.md`](导读.md)（15 分钟，含配图）· [`docs/faq.md`](docs/faq.md)（常见 14 问）· [`docs/reproduce.md`](docs/reproduce.md)（逐级复现）· [`README.en.md`](README.en.md)（英文对照）。**英文全量版**：[`docs/caliber.en.md`](docs/caliber.en.md)（口径表）· [`docs/faq.en.md`](docs/faq.en.md) · [`导读.en.md`](导读.en.md) · [`report/DSH-TS调用图技术报告-v1.0.en.md`](report/DSH-TS调用图技术报告-v1.0.en.md)（报告全文对译，以中文版为准）。

