#!/usr/bin/env python3
"""从发布包导出查看器数据：viewer/dsh-views.json + viewer/dsh-viewer.html。

输入（全部入仓，读者可复现）：
  release/dsh-ts-callgraph-d81ba643.zip   edges_ts.json
  data/symbols.json                       sym -> 符号名（953,663 条 site 记录回填）
  viewer/viewer-template.html             DSH 版壳子（占位符 `const RAW = /*__DATA__*/;`）

输出：
  viewer/dsh-views.json    四个切片 + meta（纯 JSON，重跑逐字节一致）
  viewer/dsh-viewer.html   壳子 + 内联数据，双击即开，无需服务器

节点 id 采用壳子的 `名字@repo-src#路径` 约定（壳子用它从 id 反推展示名与文件），
sym 号另存在节点 `sym` 字段，供与 edges_ts.json / query.py 对账。

切片口径（每张 ≤160 节点，depth=1，focus 在环心）：
  ① hot     出边最多的调用方（main，173 条出边）
  ② bucket  匿名聚合桶（16,117 条边折在一个桶里，按 call_site_count 取前 159 个被调）
  ③ indeg   生产侧（src）被调最多（只看 caller_side=src 的入边）
  ④ dual    双证（sources ≥2）边最密的调用方邻域

切片是"看得懂的局部"，不是全图。全图查询走 scripts/query.py。
"""
import argparse
import json
import math
import os
import sys
import zipfile
from collections import Counter, defaultdict

ANON = "<anonymous:collapsed>"
LAYER_KEYS = ("static", "runtime", "static-reg", "multi")
CAP = 160


def basename(p):
    return p.rsplit("/", 1)[-1] if p else ""


def load_graph(zip_path):
    with zipfile.ZipFile(zip_path) as z:
        name = [n for n in z.namelist() if n.endswith("edges_ts.json")][0]
        return json.loads(z.read(name))


def edge_layer(pay):
    src = sorted(set(pay.get("sources") or [pay.get("source") or "static"]))
    if len(src) >= 2:
        return "multi", len(src), src
    s = src[0]
    return (s if s in LAYER_KEYS else "static"), 1, src


def node_facts(edges):
    """sym -> (file, line)：取首次出现的位置，call 侧优先。"""
    facts = {}
    for caller, outs in edges.items():
        for callee, pay in outs.items():
            if caller not in facts and pay.get("caller_file"):
                facts[caller] = (pay["caller_file"], pay.get("caller_line") or 0)
            if callee not in facts and pay.get("callee_file"):
                facts[callee] = (pay["callee_file"], pay.get("callee_line") or 0)
    return facts


TEST_PATH_HINTS = (".test.", ".spec.", "/tests/", "/__tests__/")


def test_nodes(edges):
    """测试侧节点：caller_side == 'test'，或所在文件看着就是测试文件。

    callee 侧没有 side 字段，只能按路径判。
    """
    out = set()
    for caller, outs in edges.items():
        for callee, pay in outs.items():
            if pay.get("caller_side") == "test":
                out.add(caller)
            f = pay.get("callee_file") or ""
            if any(h in f for h in TEST_PATH_HINTS) or f.startswith("tests/"):
                out.add(callee)
    return out


def label_of(sym, facts, names):
    if sym == ANON:
        return "匿名聚合桶"
    if sym in names:
        return names[sym]
    f, line = facts.get(sym, ("", 0))
    return "%s:%s(unnamed)" % (basename(f), line)


def id_of(sym, label, facts):
    f = facts.get(sym, ("", 0))[0] or "-"
    return "%s@repo-src#%s" % (label, f)


def ring_layout(syms, radius=210.0):
    """focus 在原点，其余等角分布在一个环上（壳子按 sqrt(x^2+y^2) 归环）。"""
    out = {}
    for k, sym in enumerate(syms):
        if k == 0:
            out[sym] = (0.0, 0.0)
        else:
            a = 2 * math.pi * (k - 1) / max(1, len(syms) - 1)
            out[sym] = (round(math.cos(a) * radius, 2), round(math.sin(a) * radius, 2))
    return out


def build_view(title, title_en, note, note_en, focus, edges, facts, names, test_side,
               keep_edge=None, cap=CAP):
    def ok(pay):
        return True if keep_edge is None else keep_edge(pay)

    picks, seen = [], set()
    for callee, pay in edges.get(focus, {}).items():
        if callee not in seen and ok(pay):
            seen.add(callee)
            picks.append((callee, pay.get("call_site_count") or 1))
    for caller, outs in edges.items():
        pay = outs.get(focus)
        if pay is not None and caller not in seen and ok(pay):
            seen.add(caller)
            picks.append((caller, pay.get("call_site_count") or 1))
    picks.sort(key=lambda t: (-t[1], t[0]))
    syms = [focus] + [s for s, _ in picks[: cap - 1]]
    keep = set(syms)

    ids, taken = {}, {}
    for sym in syms:
        base = id_of(sym, label_of(sym, facts, names), facts)
        n = taken.get(base, 0)
        taken[base] = n + 1
        ids[sym] = base if n == 0 else "%s#%d" % (base, n + 1)

    deg = defaultdict(int)
    links = []
    for caller, outs in edges.items():
        if caller not in keep:
            continue
        for callee, pay in outs.items():
            if callee not in keep or not ok(pay):
                continue
            lay, nsrc, src = edge_layer(pay)
            site = ""
            if pay.get("caller_file"):
                site = "%s:%s" % (pay["caller_file"], pay.get("caller_line") or 0)
            links.append([ids[caller], ids[callee], lay, nsrc, site, 0, src])
            deg[caller] += 1
            deg[callee] += 1

    def group_of(sym):
        if sym == ANON:
            return "UNKNOWN_DYNAMIC"
        if sym not in names:
            return "UNKNOWN_ASM"
        return "DEAD_SUSPECT" if sym in test_side else "HAS_INBOUND"

    pos = ring_layout(syms)
    nodes = []
    for sym in syms:
        f, line = facts.get(sym, ("", 0))
        x, y = pos[sym]
        nodes.append({
            "i": ids[sym],
            "n": label_of(sym, facts, names),
            "f": f,
            "g": group_of(sym),
            "L": 0 if sym == focus else 1,
            "x": x, "y": y,
            "deg": deg[sym],
            "sym": sym,
            "line": line,
        })

    return {
        "title": title, "title_en": title_en,
        "note": note, "note_en": note_en,
        "focus": ids[focus], "depth": 1,
        "stats": {"nodes": len(nodes), "links": len(links)},
        "nodes": nodes, "links": links,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default="release/dsh-ts-callgraph-d81ba643.zip")
    ap.add_argument("--symbols", default="data/symbols.json")
    ap.add_argument("--template", default="viewer/viewer-template.html")
    ap.add_argument("--out-json", default="viewer/dsh-views.json")
    ap.add_argument("--out-html", default="viewer/dsh-viewer.html")
    ap.add_argument("--anchor", default="D81BA643E78D2C27873813ED3E893DA1")
    ap.add_argument("--commit", default="2474deb60fbb8f21efd6e9034c1cee57cdeb7789")
    a = ap.parse_args()

    edges = load_graph(a.zip)["edges"]
    names = json.load(open(a.symbols, encoding="utf-8"))["symbols"]
    facts = node_facts(edges)
    test_side = test_nodes(edges)

    total_edges = sum(len(o) for o in edges.values())
    total_nodes = len(set(edges) | {c for o in edges.values() for c in o})
    print("graph: %d nodes / %d edges / test-side nodes %d" % (total_nodes, total_edges, len(test_side)))

    out_by_caller = {k: len(v) for k, v in edges.items() if k != ANON}
    hot = max(out_by_caller, key=out_by_caller.get)
    dual = max((k for k in out_by_caller if k != hot),
               key=lambda k: sum(1 for p in edges[k].values()
                                 if len(set(p.get("sources") or []) or ["static"]) >= 2))
    indeg_all, indeg_src = Counter(), Counter()
    for outs in edges.values():
        for callee, pay in outs.items():
            indeg_all[callee] += 1
            if pay.get("caller_side") == "src":
                indeg_src[callee] += 1
    top_in = max(indeg_src, key=indeg_src.get)
    for k, v in (("hot", hot), ("dual", dual), ("indeg", top_in)):
        print("  focus %-6s %s  out=%d  src_in=%d" % (k, v, out_by_caller.get(v, 0), indeg_src.get(v, 0)))

    views = {}
    views["hot"] = build_view(
        "① 扇出最高：%s（%s 条出边）" % (names.get(hot, hot[:8]), out_by_caller[hot]),
        "① Highest fan-out: %s (%s edges)" % (names.get(hot, hot[:8]), out_by_caller[hot]),
        "焦点：出边 %s 条的调用方；名字取自 data/symbols.json，位置取自 edges_ts.json。" % out_by_caller[hot],
        "Focus: the caller with %s outgoing edges; names from data/symbols.json, positions from edges_ts.json." % out_by_caller[hot],
        hot, edges, facts, names, test_side)

    views["bucket"] = build_view(
        "② 匿名聚合桶（27.6% 的边在这里）",
        "② Anonymous bucket (27.6% of all edges)",
        "caller 侧拿不到可命名的符号，16,117 条边折进一个桶；这里按 call_site_count 取前 %d 个被调展示，桶本身仍代表全部。" % (CAP - 1),
        "No nameable symbol on the caller side, so 16,117 edges collapse into one bucket. Top %d callees by call_site_count are drawn; the bucket still stands for all of them." % (CAP - 1),
        ANON, edges, facts, names, test_side)

    views["indeg"] = build_view(
        "③ 生产侧被调最多：%s（%s 条 src 入边）" % (names.get(top_in, top_in[:8]), indeg_src[top_in]),
        "③ Most called from src: %s (%s src edges)" % (names.get(top_in, top_in[:8]), indeg_src[top_in]),
        "只看 caller_side=src 的入边 %d 条；含测试侧的全部入边 %d 条，测试侧另计。" % (indeg_src[top_in], indeg_all[top_in]),
        "Only caller_side=src in-edges: %d of %d total (test-side in-edges counted separately)." % (indeg_src[top_in], indeg_all[top_in]),
        top_in, edges, facts, names, test_side,
        keep_edge=lambda p: p.get("caller_side") == "src")

    views["dual"] = build_view(
        "④ 双证最密：%s" % names.get(dual, dual[:8]),
        "④ Densest dual evidence: %s" % names.get(dual, dual[:8]),
        "sources ≥2 的边最集中的调用方：tsc 语义与插桩运行时各自独立看到同一条边，才计入双证。",
        "The caller with the most >=2-source edges: tsc semantics and instrumented runtime each saw the same edge independently.",
        dual, edges, facts, names, test_side)

    meta = {
        "anchor": a.anchor,
        "commit": a.commit,
        "configure": "DSH 0.2.2-rc.1 · tsc 6.0.3 · 8 入口插桩实测",
        "total_nodes": total_nodes,
        "total_edges": total_edges,
        "generated": "2026-12-08",
        "source": "release/dsh-ts-callgraph-d81ba643.zip",
    }
    payload = {"meta": meta, "views": views}

    os.makedirs(os.path.dirname(os.path.abspath(a.out_json)), exist_ok=True)
    with open(a.out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s  %d B" % (a.out_json, os.path.getsize(a.out_json)))

    tpl = open(a.template, encoding="utf-8").read()
    marker = "const RAW = /*__DATA__*/;"
    if marker not in tpl:
        print("ERROR: template marker missing", file=sys.stderr)
        return 1
    inline = "const RAW = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";"
    with open(a.out_html, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(tpl.replace(marker, inline, 1))
    print("wrote %s  %d B" % (a.out_html, os.path.getsize(a.out_html)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

