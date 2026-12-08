# -*- coding: utf-8 -*-
"""文档自检（纯标准库，不碰图数据）：交仓前的"最后一公里"检查。

    python scripts/smoke_test.py

四类判据：
  S1 必需文件齐全
  S2 锚值三处一致（README / MANIFEST / anchors）
  S3 所有 md 的相对链接可达（不查外链）
  S4 中文 README 与 README.en 的千分位数字集合一致
  S5 文档里提到的 scripts/*.py 都真实存在
另附一条**只警告不判红**的扫描：口径禁词（覆盖率 / 精度）应只出现在否定语境。

退出码：0 全 PASS / 1 有 FAIL。
"""

import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GRAPH_MD5 = "D81BA643E78D2C27873813ED3E893DA1"
ZIP_NAME = "dsh-ts-callgraph-d81ba643.zip"
ZIP_MD5 = "a9f8078dcecae8521958d385b8de0c35"

REQUIRED = [
    "README.md", "README.en.md", "导读.md", "导读.en.md", "最后一公里.png",
    "LICENSE", "LICENSE-MIT.txt", "LICENSE-CC-BY-4.0.txt", "LICENSING.md",
    "CITATION.cff", "CHANGELOG.md", "FULL_GRAPH.md", "VERIFICATION.md",
    "docs/anchors.md", "docs/caliber.md", "docs/caliber.en.md",
    "docs/faq.md", "docs/faq.en.md", "docs/reproduce.md",
    "data/denominators.json",
    "data/symbols.json",
    "viewer/dsh-viewer.html", "viewer/dsh-views.json", "viewer/viewer-template.html",
    "data/build_side/calls_recount.json",
    "data/build_side/d_layer.json",
    "data/build_side/PROVENANCE.md",
    "docs/verification/2026-12-08/recount_calls.txt",
    "docs/verification/2026-12-08/verify_graph_negative.txt",
    "release/MANIFEST.txt", "release/RELEASE_NOTES-v1.0.md",
    "report/DSH-TS调用图技术报告-v1.0.md", "report/DSH-TS调用图技术报告-v1.0.en.md",
    "scripts/get_graph.py", "scripts/query.py", "scripts/verify_graph.py",
    "scripts/export_csv.py", "scripts/_graph_io.py", "scripts/make_figure.py",
    "scripts/build_denominators.py", "scripts/build_symbols.py", "scripts/export_views.py",
]

# 中英对照：同一份文档的两个语言版必须结构一致（防翻译漂移）
PAIRS = [
    ("README.md", "README.en.md"),
    ("导读.md", "导读.en.md"),
    ("docs/faq.md", "docs/faq.en.md"),
    ("docs/caliber.md", "docs/caliber.en.md"),
    ("report/DSH-TS调用图技术报告-v1.0.md", "report/DSH-TS调用图技术报告-v1.0.en.md"),
]

ANCHOR_HOLDERS = ["README.md", "release/MANIFEST.txt", "docs/anchors.md"]

SKIP_DIRS = {".git", "release", "__pycache__", ".github"}

rows = []


def check(code, name, ok, detail=""):
    rows.append((code, name, "PASS" if ok else "FAIL", detail))
    return ok


def read(rel):
    return io.open(os.path.join(ROOT, rel), encoding="utf-8").read()


def md5_of(rel):
    import hashlib
    h = hashlib.md5()
    with open(os.path.join(ROOT, rel), "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def md_files():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(".md"):
                out.append(os.path.join(dirpath, fn))
    return out


def main():
    # S1 必需文件
    missing = [p for p in REQUIRED if not os.path.exists(os.path.join(ROOT, p))]
    check("S1", "必需文件齐全（%d 项）" % len(REQUIRED), not missing,
          "缺：" + ", ".join(missing) if missing else "")

    # S2 锚值三处一致
    bad_anchor = []
    for rel in ANCHOR_HOLDERS:
        if not os.path.exists(os.path.join(ROOT, rel)):
            bad_anchor.append(rel + "(缺)")
            continue
        txt = read(rel)
        if GRAPH_MD5 not in txt:
            bad_anchor.append(rel + "(无图锚)")
        if ZIP_NAME not in txt:
            bad_anchor.append(rel + "(无包名)")
    check("S2", "锚值一致：图 md5 / 包名出现在 %d 处" % len(ANCHOR_HOLDERS), not bad_anchor,
          ", ".join(bad_anchor))
    manifest = read("release/MANIFEST.txt") if os.path.exists(os.path.join(ROOT, "release/MANIFEST.txt")) else ""
    check("S2b", "包 md5 与 MANIFEST 一致", ZIP_MD5 in manifest,
          "" if ZIP_MD5 in manifest else "MANIFEST 里没有 " + ZIP_MD5)

    # S3 md 相对链接
    link_re = re.compile(r"\]\(([^)\s]+)\)")
    broken = []
    mds = md_files()
    for p in mds:
        for m in link_re.finditer(io.open(p, encoding="utf-8").read()):
            t = m.group(1)
            if t.startswith(("http://", "https://", "#", "mailto:")):
                continue
            full = os.path.normpath(os.path.join(os.path.dirname(p), t.split("#")[0]))
            if not os.path.exists(full):
                broken.append("%s -> %s" % (os.path.relpath(p, ROOT), t))
    check("S3", "%d 篇 md 的相对链接可达" % len(mds), not broken, "; ".join(broken[:6]))

    # S4 中英数字一致
    num_re = re.compile(r"\b\d{1,3}(?:,\d{3})+\b")

    def nums(rel):
        return set(num_re.findall(read(rel)))
    zh, en = nums("README.md"), nums("README.en.md")
    check("S4", "README 中英千分位数字一致（%d 个）" % len(zh), zh == en,
          "只中文 %s / 只英文 %s" % (sorted(zh - en), sorted(en - zh)) if zh != en else "")

    # S5 文档提到的脚本都存在
    script_re = re.compile(r"scripts/([A-Za-z0-9_]+\.py)")
    cited, absent = set(), []
    for p in mds:
        for name in script_re.findall(io.open(p, encoding="utf-8").read()):
            cited.add(name)
            if not os.path.exists(os.path.join(ROOT, "scripts", name)):
                absent.append("%s（被 %s 引用）" % (name, os.path.relpath(p, ROOT)))
    check("S5", "文档引用的 %d 个脚本都存在" % len(cited), not absent, "; ".join(absent))

    # S6 中英对照结构一致
    drift = []
    for zh_rel, en_rel in PAIRS:
        if not (os.path.exists(os.path.join(ROOT, zh_rel)) and os.path.exists(os.path.join(ROOT, en_rel))):
            drift.append("%s ↔ %s（缺文件）" % (zh_rel, en_rel))
            continue
        zh = read(zh_rel).splitlines()
        en = read(en_rel).splitlines()
        zh_h = sum(1 for l in zh if l.startswith("#"))
        en_h = sum(1 for l in en if l.startswith("#"))
        zh_sep = sum(1 for l in zh if l.startswith("|") and set(l) <= set("|-: "))
        en_sep = sum(1 for l in en if l.startswith("|") and set(l) <= set("|-: "))
        zh_n = set(num_re.findall("\n".join(zh)))
        en_n = set(num_re.findall("\n".join(en)))
        if zh_h != en_h or zh_sep != en_sep or zh_n != en_n:
            drift.append("%s（标题 %d/%d，表分隔 %d/%d，数字 %d/%d）"
                         % (en_rel, zh_h, en_h, zh_sep, en_sep, len(zh_n), len(en_n)))
    check("S6", "%d 组中英对照结构一致" % len(PAIRS), not drift, "; ".join(drift))

    # S7 分母索引：锚值绑当前图、条目非空、可复算条目的字段路径齐全
    idx_rel = "data/denominators.json"
    ok7, why7 = True, ""
    try:
        import json as _json
        idx = _json.loads(read(idx_rel))
        if idx.get("schema") != "dsh_ts_denominators_v1":
            ok7, why7 = False, "schema 不符"
        elif idx.get("graph", {}).get("anchor_md5") != GRAPH_MD5:
            ok7, why7 = False, "锚值与当前图不符"
        else:
            dens = idx.get("denominators", [])
            non = idx.get("non_recomputable", [])
            snaps = idx.get("snapshots", [])
            if len(dens) < 10 or len(non) < 3 or len(snaps) < 2:
                ok7, why7 = False, "条目过少（%d / %d / %d）" % (len(dens), len(non), len(snaps))
            for d in dens:
                if not (d.get("numerator", {}).get("field") and d.get("denominator", {}).get("field")):
                    ok7, why7 = False, "%s 缺字段路径" % d.get("id")
                    break
            for d in non:
                if d.get("recomputable") is not True or not d.get("tier") or not d.get("caveat"):
                    ok7, why7 = False, "%s 缺 tier / caveat" % d.get("id")
                    break
            # 快照锚：记录的 md5 必须等于文件实际 md5（改快照不改索引即 FAIL）
            for s in snaps:
                path = s.get("path", "")
                if not os.path.exists(path):
                    ok7, why7 = False, "%s 不存在" % path
                    break
                if md5_of(path) != s.get("md5") or os.path.getsize(path) != s.get("bytes"):
                    ok7, why7 = False, "%s 的 md5/字节与索引不符" % path
                    break
            # T2 闭包：external + resolved_in_repo + unresolved = lines
            cr = _json.loads(read("data/build_side/calls_recount.json"))
            r = cr["resolution"]
            if r["external"] + r["resolved_in_repo"] + r["unresolved"] != cr["lines"]:
                ok7, why7 = False, "快照闭包不成立"
            # T2 比率必须与闭包自洽
            for d in non:
                num, den = d["numerator"]["value"], d["denominator"]["value"]
                if d["ratio"] != "%.4f%%" % (100.0 * num / den):
                    ok7, why7 = False, "%s 比率与数值不符" % d["id"]
                    break
            if ok7:
                why7 = "T1 %d 条 / T2 %d 条（快照 %d 份，md5 实算一致）" % (len(dens), len(non), len(snaps))
    except (OSError, ValueError) as exc:
        ok7, why7 = False, str(exc)
    check("S7", "分母索引（%s）绑当前图" % idx_rel, ok7, why7)

    # S8 查看器：数据/壳子/生成物三者自洽，且不再是 ACD 的文案
    ok8, why8 = True, ""
    try:
        import json as _json
        views = _json.loads(read("viewer/dsh-views.json"))
        if views.get("meta", {}).get("anchor") != GRAPH_MD5:
            ok8, why8 = False, "meta.anchor 与当前图不符"
        v = views.get("views", {})
        if len(v) < 3:
            ok8, why8 = False, "切片少于 3 张"
        for k, one in v.items():
            if one.get("stats", {}).get("nodes") != len(one["nodes"]):
                ok8, why8 = False, "%s 的 stats.nodes 与实际节点数不符" % k
                break
            if one.get("stats", {}).get("links") != len(one["links"]):
                ok8, why8 = False, "%s 的 stats.links 与实际边数不符" % k
                break
            if len(one["nodes"]) > 160:
                ok8, why8 = False, "%s 超过 160 节点上限" % k
                break
            ids = {n["i"] for n in one["nodes"]}
            for l in one["links"]:
                if l[0] not in ids or l[1] not in ids:
                    ok8, why8 = False, "%s 有边指向切片外的节点" % k
                    break
            for n in one["nodes"]:
                if "@repo-src#" not in n["i"]:
                    ok8, why8 = False, "%s 的节点 id 不符合壳子约定" % k
                    break
        html = read("viewer/dsh-viewer.html")
        if "ACD" in html or "ffmpeg" in html:
            ok8, why8 = False, "生成物里仍有 ACD/ffmpeg 字样"
        obj, _end = _json.JSONDecoder().raw_decode(html.split("const RAW = ", 1)[1].lstrip())
        if obj != views:
            ok8, why8 = False, "html 内联数据与 dsh-views.json 不一致（重导一次）"
        sym = _json.loads(read("data/symbols.json"))
        cov = sym["meta"]["coverage"]
        if cov["named"] + cov["unnamed"] != sym["meta"]["graph_nodes"] - 1:
            ok8, why8 = False, "符号表覆盖计数不闭合"
        if sym["meta"]["input"]["md5"] != "12F4653F3D2D7CCE9C1532A4356CA8DC":
            ok8, why8 = False, "符号表输入 md5 不对"
        if ok8:
            why8 = "%d 张切片 / 符号表 %d 个名字（%.2f%%）" % (
                len(v), cov["named"], 100.0 * cov["named"] / (cov["named"] + cov["unnamed"]))
    except (OSError, ValueError, KeyError, IndexError) as exc:
        ok8, why8 = False, "解析失败：%s" % exc
    check("S8", "查看器数据自洽（数据 / 壳子 / 生成物）", ok8, why8)

    # 警告项：口径禁词应只在否定语境
    neg = ("不", "别", "非", "未", "无", "禁", "≠", "叫", "🚫", "违规")
    warns = []
    for word in ("覆盖率", "精度"):
        for p in mds:
            txt = io.open(p, encoding="utf-8").read()
            for m in re.finditer(word, txt):
                ctx = txt[max(0, m.start() - 12): m.start()]
                if not any(n in ctx for n in neg):
                    warns.append("%s: ...%s%s..." % (os.path.relpath(p, ROOT), ctx, word))
    if warns:
        print("警告（不判红）：%d 处口径词可能缺否定语境" % len(warns))
        for w in warns[:5]:
            print("  " + w)

    width = max(len(r[1]) for r in rows)
    for code, name, status, detail in rows:
        print("%-4s %-*s %-4s %s" % (code, width, name, status, detail))
    fails = [r for r in rows if r[2] == "FAIL"]
    print("-" * 72)
    print("汇总：总 %d / PASS %d / FAIL %d" % (len(rows), len(rows) - len(fails), len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())



