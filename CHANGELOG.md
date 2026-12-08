# 变更记录

## v1.0 — 2026-12-08 · 首版发布

**发布锚**：图 `D81BA643E78D2C27873813ED3E893DA1`（28,159,090 B）｜ 发布包 `dsh-ts-callgraph-d81ba643.zip`（4,340,389 B / `a9f8078dcecae8521958d385b8de0c35`）

- 对象身份：DeepSeek Harness **0.2.2-rc.1**（上游 `package.json` 的 version；commit `2474deb60fbb8f21efd6e9034c1cee57cdeb7789`，`meta.git_dirty=true`）。**本仓的 v1.0 是发布物版本，不是上游版本**，两套编号不可混引。
- 首版：**58,343 条边 / 14,879 个调用方节点 / 5,310 个边端点文件**；三层来源 `static 58,031` + `static-reg 119` + `runtime 193`；
- 判据：23 项自洽（读 zip 21 项 + 2 项文件级锚校验）；`query.py --selfcheck` **14,879 / 58,343 PASS**；CSV 重导 **58,343 行**一致；
- 交付内容：技术报告（`report/`）、口径（`docs/caliber.md`）、只读 CLI（`scripts/`）、验证日志（`docs/verification/`）、发布包校验清单（`release/MANIFEST.txt`）。

### 阅读层（2026-12-08 同批补齐）

- [`导读.md`](导读.md)：15 分钟路线 + 五条能当场打的判据 + 三个"不能"；
- [`最后一公里.png`](最后一公里.png)：三面板（主源构成 / 4,889 条运行时记录去向 / 证据等级），由 [`scripts/make_figure.py`](scripts/make_figure.py) **从 `edges_ts.json` 现算**，图中无手抄数字；
- [`README.en.md`](README.en.md)（中文版逐节对照）与 [`report/DSH-TS调用图技术报告-v1.0.en.md`](report/DSH-TS调用图技术报告-v1.0.en.md)（英文结构化摘要，标注"以中文版为准"）；
- [`docs/faq.md`](docs/faq.md)（常见 14 问）与 [`docs/reproduce.md`](docs/reproduce.md)（L0/L1-a/L1-b/L2-L3 逐级命令、期望输出原样、故障排查表）；
- 新增 `scripts/make_figure.py` 是**唯一**引入可选依赖（matplotlib）的脚本，不参与任何判据；取数/校验/查询三脚本仍纯标准库。
- 新增 `scripts/smoke_test.py`（纯标准库、对图零依赖）：9 项文档判据——必需文件齐全、锚值三处一致、md 相对链接可达、中英 README 数字集合一致、脚本引用存在、**5 组中英对照结构一致**、分母索引绑当前图、**查看器数据自洽**；真实输出存 [`docs/verification/2026-12-08/smoke_test.txt`](docs/verification/2026-12-08/smoke_test.txt)。

### 英文全量版（2026-12-08 同批补齐）

- [`docs/caliber.en.md`](docs/caliber.en.md)：口径表全文对译（0–10 章、17 张表），术语定译在文首说明；
- [`docs/faq.en.md`](docs/faq.en.md)、[`导读.en.md`](导读.en.md)：FAQ 14 问与 15 分钟导读的英文版；
- [`report/DSH-TS调用图技术报告-v1.0.en.md`](report/DSH-TS调用图技术报告-v1.0.en.md)：报告**全文逐段对译**（79 标题 / 433 表行 / 60 表格分隔行 / 137 个千分位数字与中文版逐一相同，由 `smoke_test.py` S6 机械校验），文首标明「以中文版为准」；
- `smoke_test.py` 增设 **S6：中英对照结构一致**（标题数 / 表格分隔行数 / 千分位数字集合三口径），译文与正文漂移会直接判红。

### 分母索引（2026-12-08 同批）

- 新增 [`data/denominators.json`](data/denominators.json)（7,397 B）与 [`scripts/build_denominators.py`](scripts/build_denominators.py)：**14 条可复算比率**逐条给出分子/分母/图内字段路径；**3 条标 `recomputable=false`**（语义轨解析率 97.2842%、外部占比 65.4091%、D 层触达率 12.0366%）并写明为何当时仓内导不出（分子分母同出建图侧 `metrics.json` / `a1_d1.json`，后者还属旧代分母）——**这一版已被下一节「T2 快照随仓」取代**。
- 该文件是**索引**而非数据分发：不含任何新数据，只把"每个百分比的分母从哪来"机器可读化；`--check` 与当前图比对，换代后不一致即报错，禁止手改。
- README / `docs/caliber.md`（含英文版）/ `docs/reproduce.md` 均已挂入口；`smoke_test.py` 增设 **S7** 校验该文件的锚值与条目数。
- [`docs/anchors.md`](docs/anchors.md) 补发布包实名与包 md5（此前只写图锚），使"下载哪个文件"不再需要去 README 反查；[`LICENSE-MIT.txt`](LICENSE-MIT.txt) 适用范围补 `make_figure.py` / `smoke_test.py`。

### 负例随仓可跑（2026-12-08 同批）

- `scripts/verify_graph.py` 新增 `--mutate <edge|split|position>`：从发布包**原样取出** `edges_ts.json` 到临时文件，只改一处字段，再跑同一套判据；**红了才算通过**（退出码 0），变异后仍全绿则退出码 1 并打印「负例不成立」。三种变异分别判红 **5 / 3 / 1** 项（`V02·V03·V07·V19·V21` / `V03·V04·V18` / `V17`），真实输出存 [`docs/verification/2026-12-08/verify_graph_negative.txt`](docs/verification/2026-12-08/verify_graph_negative.txt)。
- 动因：原负例指向脱敏前的旧锚 `97CD5EDE…`（28,159,245 B），而那个包**不随仓分发** ⇒ 读者只能读报告里的「13 项判红」表，自己跑不出来。现在这份证据**任何人都能当场复现**，且不需要旧数据。
- 导读第 5 条判据、`docs/reproduce.md` 负例段、报告 §12.4-②、`VERIFICATION.md`、README（中英）均已改为「随仓负例优先、跨代负例作为补充」。

### README 增「这张图的位置」定位节（2026-12-08 同批）

- [`README.md`](README.md) / [`README.en.md`](README.en.md) 新增「这张图的位置：比什么、不比什么」：按**证据形态**分四档（名字级 / 索引级 / 语义级 / 运行时级），说明本图落在「语义级为主 + 运行时补 0.33%」，并明确**不做点名对比、不发布"优于 XX"结论**——真要逐条比准，只有"同一代码库多工具出图、逐边对账"一种做法，本仓没做。
- 四条只写在自己账上的优势（100% 位置、证据分级可查、缺口成桶、分母可算）在此集中呈现，读者不必翻三个文件拼。
- 与 acd-callgraph 的关系在此明确为「两种证据形态的配比差异」，而非质量高下。

### 导读补齐「8 个入口」一节（2026-12-08 同批）

- [`导读.md`](导读.md) / [`导读.en.md`](导读.en.md) 新增「我们没做到的（先说在前面）」一节（对齐 acd 导读的 `What we did not do` 摆法），三条分类：① 边级精度没测；② **8 个入口：全部测过，判"不投"**（逐入口给出记录数 / 唯一对 / 新增对 / 状态（tests 4,889·cli 413·desktop-host 288 采到；sdk·mcp·desktop·web·e2e 按 `INSTRUMENTATION_BOUNDARY` / `ENVIRONMENT_MISSING` / `PRECONDITION_FAILED` 归因，`TOOLING_GAP` 为空），并写明判「不投」的门槛（净增 20 vs 门 1,000，差 980）与「图内只有 tests 的 4,889 条」这一区分）；③ 还没做但做得到的（白名单收紧 / 类型补齐 / D 层旧代分母）。
- 报告结果表第 12 行同步改写（原「仅 1 个执行、其余 7 个 0 边」易被读成"没做"）：改为「8 个全部插桩实测过 / 3 采到 / 5 四类归因 / 入图仅 tests 4,889」。
- 顺带修正 [`导读.md`](导读.md) 判据项数：`verify_graph.py` 读 zip 为 **21 项**、读裸 `edges_ts.json` 为 **23 项**，原文只写 23 项会让跑 zip 的人以为少了 2 项。

### 分母可验性升级：T2 快照随仓（2026-12-08 同批）

- 新增 [`data/build_side/`](data/build_side/)：把建图侧的**聚合快照**随仓分发，让原先"只能信、不能算"的三个比率也能在仓内算完。
  - [`calls_recount.json`](data/build_side/calls_recount.json)（954 B，md5 `35DB8BDD49A521BC83A8F694F62E5AE7`，与证据归档原件逐字节相同）：`lines 953,663` = `external 623,782` + `resolved_in_repo 320,922` + `unresolved 8,959`，附 unresolved 四类十九格。
  - [`d_layer.json`](data/build_side/d_layer.json)：旧代图 D 层分母 25,921 / touched 3,120（源 md5 `B1930353…`），已删含绝对路径的 `entries`/`samples`。
  - [`PROVENANCE.md`](data/build_side/PROVENANCE.md)：每份快照钉住什么、**哪一步验不了**（计数本身需 953,663 条 site 级记录重数，该数据集不随仓）。
- `data/denominators.json` 升为**两层**：T1 14 条（图内字段路径，对着 `D81BA643` 逐条可算）+ T2 3 条（由上述快照支撑，带 `tier` 与 `caveat`，比率运算与闭包可算）。语义轨 97.2842% 因此从"仓内不可复算"变为"**闭包与比率可算、计数不可独立重数**"，README / `docs/caliber.md`（中英）/ `docs/faq.md`（中英）/ 报告（中英）/ `docs/anchors.md` 的"唯一例外"表述已同步改写。
- 新增 [`docs/verification/2026-12-08/recount_calls.txt`](docs/verification/2026-12-08/recount_calls.txt)：用 md5 锚定的 705.1 MB site 级原件（`calls.jsonl`，`12F4653F…`）逐行扫 `"resolution"` **重数一次**，得 `623,782 / 320,922 / 8,959`，与快照逐项相同 ⇒ 这三个数不是抄的，是数出来的。
- `scripts/build_denominators.py` 增加硬断言：快照 md5 必须等于 `35DB8BDD…`、闭包三项之和必须等于 `lines`、unresolved 四类与十九格必须各自合计为 8,959、D 层 `touched + 三类 gap` 必须等于分母——任一不符即拒绝写盘；`smoke_test.py` 的 **S7** 同步加校验（快照 md5 实算、闭包、比率与数值自洽），S1 必需文件增 3 项（现共 42 项）。

### 发布前重打包（2026-12-08）

- 发布包 `edges_ts.json.meta` 与 `summary.json` 的 6 类内部字段（`workspace_root` / `s14_self_loop_root` / `self_loop.runtime.root` / `reg_graft.provenance` 的工单号与证据树路径）已脱敏；
- **58,343 条边逐条未变**（脱敏前后对 `edges` 子树做规范化哈希，同值）；CSV md5 未变（`DCDD8EA309E48C412321FAFCA9A88C3D`）；
- 图锚由 `97CD5EDEABD44DCAB712D25A950A5B92`（28,159,245 B）更新为 `D81BA643E78D2C27873813ED3E893DA1`（28,159,090 B）；两个锚点的说明见 [`docs/anchors.md`](docs/anchors.md)。

### 查看器 + 符号表（2026-12-08 同批补齐）

- **`viewer/`（证据查看器，双击即开）**：`viewer/dsh-viewer.html`（328,400 B / md5 `33196D097CF89A04232A763654A9575E`）是单文件自包含版，不用起服务器、不用装依赖；`viewer/dsh-views.json`（347,706 B / `89AA86155663924FFF100E25A3CA018C`）是四张切片的源数据；`viewer/viewer-template.html` 是壳子（取自同作者的 acd-callgraph `viewer/`，MIT；**代码逻辑与交互未改**，只换品牌串、层名、归因分组文案与本地存储键）。
- 四张切片（depth=1、每张 ≤160 节点）：① 扇出最高的 `main`（173 条出边）② 匿名聚合桶（16,117 条边折一桶）③ 生产侧被调最多的 `effect`（288 条 src 入边）④ 双证最密邻域。合计 **521 节点 / 641 边**，占全图 **1.49% / 1.10%**——页脚与右栏都写明"非全图"。
- **`data/symbols.json`（sym → 函数名）**：1,431,946 B / md5 `5C466A39DC9DA304EC17D9BB82F8D918`。输入 build 侧 `calls.jsonl`（739,344,540 B / md5 `12F4653F3D2D7CCE9C1532A4356CA8DC` / 953,663 行），命中 **34,785 / 34,910（99.64%）**，同名冲突 0，125 个插桩合成节点无名。这张表让 CSV 与查看器从"一串 hex"变成认得出的函数。
- 新增脚本：`scripts/export_views.py`（从 zip + 符号表重导切片与 html）、`scripts/build_symbols.py`（build-side 工具，读者不可重跑，产物由 md5 绑输入）。
- `smoke_test.py` 增至 **9 项**，新增 **S8 查看器数据自洽**（meta 锚值 / stats 与实际计数 / 边端点不越界 / 节点 id 符合壳子约定 / html 内联数据与 json 逐字节一致 / 符号表覆盖闭合 / 输入 md5）。
- 取证记录：[`docs/verification/2026-12-08/viewer.txt`](docs/verification/2026-12-08/viewer.txt)（含无头浏览器渲染实测与重导命令）。

### 发布前校对（2026-12-08）

- 报告附录 D 的查看器锚值改为实物 `328,400 B / 33196D097CF89A04232A763654A9575E`（原为导出前的 `328,382 B / 77E33DF9…`，中英同步）；
- 「本仓不带图形查看器」的旧表述与 `viewer/` 并存，属自相矛盾：统一改为「四张局部切片、非全图浏览器」（README 中英 / `FULL_GRAPH.md` / `RELEASE_NOTES-v1.0.md`）；
- FAQ 实际 14 问，原写「12 问」的 7 处已对齐；`docs/reproduce.md` 的 S1 项数改为 42、S3 篇数改为「按当前目录实算」；
- `data/build_side/PROVENANCE.md` 补 `d_layer.json` 的 `1,436 B / 34F52C283D1A131AFE4916BBC9D6B620`；`docs/verification/2026-12-08/viewer.txt` 里的本机绝对路径改为占位；
- 图 1 的 A 面板注脚补「静态侧 99.67% → 运行时最多还能补这 0.33%」，`导读.md` / `导读.en.md` 补第四条文字说明（外推值不进图，图内数字仍全部现算）；
- 新增 `.github/workflows/smoke.yml`：push 时跑 S1–S8（Python 3.9 / 3.12 两档），手动触发时下载 Release asset 跑 verify / selfcheck / CSV / 负例；
- 语义 oracle 从「未做」改为**部分**：完成端点级抽检 30 条（方法调用/JSX·handler/匿名调用方各 10，端点 30/30 吻合，0 FAIL），记录见 `docs/verification/2026-12-08/oracle-sample-30.md`；🔴 只核两端点，**不构成 precision**，不得外推；
- **修正 §6.2 内部矛盾**：cli / desktop-host 原标"未插桩"、正文写"只有 tests 真正插桩"，与 §〇 第 12 条、§6.3（413／288 记录）、§6.4（插桩机制证明）冲突；已改标"已采"并重写结构事实（3 采 5 类，入图仅 tests 那批）；`docs/caliber.md` §8 两处同款说法同步；
- 报告 §12.2 增三条边界（编号 9–11）：runtime trace 不绑 commit（193 条 runtime 边不得声称"当前代码运行结果"）、`callee` 未打标 26,989（23.71%）、D-full 114 个测试文件失败（4,889 非全集）；`docs/caliber.md` §5 同步；
- 新增报告 §12.6「与生产侧 v2.0 报告的数字对账」：图锚（`D81BA643` vs `97CD5EDE`，同图脱敏前后）、`prod_scope` 三段量（现盘 5,497／旧基线 5,495／合计 5,547）、`no_declaration` 五桶＝七桶细分（122＋6,964＝7,086；47＋543＝590）、cli/desktop-host 状态、caller 侧 31,807/26,203 vs 32,305/25,726，逐条给处置与三条禁令；
- **按 `F:\GitHub\DSH原档` 原始证据更正两处口径**（早前"5,497 vs 5,495 差 2"的判断作废）：`重建剔除-证据-20261205` 施工报告 R1 写死边级分解 `5,547 ＝ 5,495 ＋ 50 ＋ 2`，并由 `13_canon_gate.py` D19/D20 断言、禁 `5,495＋651＋2` 写法 ⇒ §9.2 撤掉跨代相减 `5,547 ＝ 5,497 ＋ 50`；`G-R-证据-20261205` 的 `ndecl_final.json` 证明七桶是五桶的二次细分（`bucket`／`bucket2` 逐行对照，桶和均 8,352）⇒ §10.4 加注说明 `stdlib_type_member` 是混合桶；

- 存在性级抽检 **60 条**（方法调用/JSX·handler/匿名调用方各 20，名次 11–30 与上条不重叠）：逐条回源码核「两端属于同一次调用」，**60/60 成立、0 假边、0 UNDETERMINED**，单侧 95% 上界 5%；记录见 `docs/verification/2026-12-08/oracle-sample-60-existence.md`；🔴 仍**不构成 precision**（非随机、分层配额），不得外推；报告 §〇/§10.2/§12.1/§12.2/§12.3/§16 六处口径已同步；
- 报告 §3.1 那句「孤立面见 §13」原属**指错章**（§13 是 D 层 gap、旧代分母，不回答孤立函数）：改为指向 §12.3 第 8 条，并补一条「不得拿其它工具/索引报的函数数与 34,911 相减」的口径禁令（中英同步）。

## 未发布（规划中）

- 匿名桶拆成位置级唯一 ID、D 层按本代图重算分母：仍未做（见[`导读.md`](导读.md)「还没做、但做得到的」）。
- `data/`（随仓分母）刻意不补：本仓只分发**可复算字段**，分母随仓会破这条声明。

