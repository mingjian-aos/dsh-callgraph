# 全量图下载 / Full graph

`edges_ts.json` **不在 git 里**，只随 GitHub Release 分发。本仓的 `viewer/` 只装四张局部切片（非全图），全量看边用 `scripts/query.py` 或导出 CSV。

## 一条命令（推荐）

```bash
python scripts/get_graph.py     # 下载 + 校验 md5，落到 release/，约 4.1 MiB
```

跑完就能直接查询与核验，**不必解压**：

```bash
python scripts/query.py --selfcheck     # 14,879 / 58,343
python scripts/verify_graph.py          # 21/21 PASS（23 项中含两项锚校验，锚校验已在此完成）
```

`get_graph.py` 会比对 MD5，不符则退出码 3；已存在且一致时自动跳过，`--force` 可重下，`--check` 只校验不联网。

## 手动下载

- 下载页：[Releases](https://github.com/mingjian-aos/dsh-callgraph/releases/latest)
- 稳定直链（始终指向最新版资产）：<https://github.com/mingjian-aos/dsh-callgraph/releases/latest/download/dsh-ts-callgraph-d81ba643.zip>
- 压缩包：`dsh-ts-callgraph-d81ba643.zip` — **4,340,389 B**（约 4.1 MiB），MD5 `a9f8078dcecae8521958d385b8de0c35`
- 解压后：`edges_ts.json` — **28,159,090 B**（约 27 MB），MD5 `D81BA643E78D2C27873813ED3E893DA1`
- 权威清单：[`release/MANIFEST.txt`](release/MANIFEST.txt)、[`release/RELEASE_NOTES-v1.0.md`](release/RELEASE_NOTES-v1.0.md)

## 包里有什么（3 个成员）

| 成员 | 字节 | 说明 |
|---|---:|:--|
| `edges_ts.json` | 28,159,090 | **图本体**：`edges[caller][callee]` 逐边字段（位置 / source / sources / evidence_level / resolve_method / call_site_count / test_side）|
| `summary.json` | 3,255 | 边界摘要：规模、分账、语言与形态分布、热点前十、口径 notes |
| `DSH-TS调用图-v1.0-edges.csv` | 11,669,487 | 边表（15 列，utf-8-sig，Excel 直开）|

> 三个成员的 md5 与压缩前后字节见 [`release/MANIFEST.txt`](release/MANIFEST.txt)。CSV 也可用 `python scripts/export_csv.py --from-json` 从图本体重导。

**为什么放 Releases：** 28 MB 的 JSON 会永久膨胀 git 历史；Release 让 `git clone` 保持小。图与 CSV **都**不进 git。

**拿到图之后：** zip 放仓内 `release/` 即可（`query.py` / `verify_graph.py` / `export_csv.py` 都直接读 zip）；解压后把路径当参数传进去也行。缺图时脚本会明确报出期望的文件名和下载地址。
