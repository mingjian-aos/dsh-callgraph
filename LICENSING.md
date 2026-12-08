# 许可（Licensing）

本仓**双许可**：数据与文档归 CC BY 4.0，脚本归 MIT。两个标准文本都完整存在于仓库根目录。

| 范围 | 许可 | 标准文本 |
|:--|:--|:--|
| `report/`、`docs/`、根目录文档与图片、`CITATION.cff`、`CHANGELOG.md`、`LICENSING.md`，以及随 Release 分发的图数据（`edges_ts.json` / `summary.json` / `DSH-TS调用图-v1.0-edges.csv`）| **CC BY 4.0** | [`LICENSE`](LICENSE)（法律全文，18,657 B）|
| `scripts/` 下的全部脚本、`viewer/` 的壳子与导出产物（含图数据部分按 CC BY 4.0，见下节） | **MIT**（数据部分 CC BY 4.0） | [`LICENSE-MIT.txt`](LICENSE-MIT.txt) |

## 为什么根 `LICENSE` 只放 CC BY 4.0

GitHub（以及多数合规扫描工具）只读仓库根目录的**一个** `LICENSE` 来判定许可。放「索引 / 双语摘要 / 双许可说明」会被判成 `NOASSERTION`（未知许可）——仓库页不显示 License 徽章，扫描器报 “unknown”，读者会当成不规范。

所以：`LICENSE` = CC BY 4.0 的完整法律文本（本仓内容以数据与文档为主，故以它作为仓库级许可）；MIT 的完整文本单独放 `LICENSE-MIT.txt`。**两个标准文本都在，归属不因文件位置而改变。**

[`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt) 保留为中文说明与指针，不构成许可正文；正文一律以 `LICENSE` 为准。

## 引用条件（CC BY 4.0 的 attribution）

可以自由复制、分发、改编、商用，条件是：

1. **署名**：注明来源为本仓库（DSH / dsh-callgraph）；
2. **保留出处**：引用任何数字时，同时保留该数字对应的**图 md5** 与 **DeepSeek Harness 溯源 commit**（`deepseek-harness@2474deb60fbb8f21efd6e9034c1cee57cdeb7789`，`meta.git_dirty=true`）；
3. **标注修改**：若改动了数据或结论，需说明改动内容；
4. **不得暗示背书**：不得暗示原作者为你或你的使用背书。

两个锚点（发布锚 `D81BA643…` 与建图侧原锚 `97CD5EDE…`）的区别与核法见 [`docs/anchors.md`](docs/anchors.md)；哪些能引、哪些必须带限定、哪些禁止引，见 [`docs/caliber.md`](docs/caliber.md) §9。

## 署名与版权主体

版权主体为**小鹏（Xiao Peng）**，见 `LICENSE-MIT.txt` 第 3 行与 `CITATION.cff` 的 `authors`；联系邮箱只在 `CITATION.cff` 里，不写进许可正文。

如需改为以个人或公司名义持有，只需替换上述两处主体名（各一行），许可条款与全部数字均不受影响；CC BY 4.0 的 attribution 同样以这两处为准。

## 第三方

- **DeepSeek Harness 源码不在本仓。** 复现需自行获取并遵守其 MIT 条款；本仓不重分发其源码。
- 本仓仅分发**分析结果**（符号 ID、文件路径、行号、计数等），**不含任何源码片段**。
- 查询输出中的源码位置信息为「路径 + 行号」，不展示源码正文。
- 本仓与 DeepSeek 项目**无隶属、赞助或背书关系**；产品名称与标识归其项目所有者，本仓仅在事实性说明中提及。

## 第三方来源（2026-12-08 新增）

`viewer/viewer-template.html` 的结构与交互取自同作者的
[acd-callgraph](https://github.com/mingjian-aos/acd-callgraph) 仓库 `viewer/` 目录，该目录以 **MIT** 发布。
本仓对它的改动**仅限文案**（品牌串、层名、归因分组名、本地存储键），未改代码逻辑与数据契约，
并已在文件头注释里写明来源。

因此 `viewer/` 三件套同样按 **MIT** 授权（与 `scripts/` 一致）；`data/symbols.json`、
`viewer/dsh-views.json`、`viewer/dsh-viewer.html` 内含的图数据部分仍按 **CC BY 4.0**。
两份标准文本在仓库根目录：`LICENSE-MIT.txt`、`LICENSE`。

