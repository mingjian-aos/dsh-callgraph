#!/usr/bin/env python3
"""Build data/symbols.json — sym_id -> 符号名 的对照表。

用途：发布包（edges_ts.json / summary.json / CSV）里只有 16 位 sym 号，没有名字，
读者无法认出"这串 hex 是哪个函数"。本表从 build-side 的 calls.jsonl 回填名字，
键为图上真实出现的 34,911 个节点。

输入（build-side，不入仓）：
  calls.jsonl  739,344,540 B  md5 12F4653F3D2D7CCE9C1532A4356CA8DC
  951,663 行 site 级调用记录，每行含 caller_sym/caller_name、callee_sym/callee_name。

输入（入仓）：
  release/dsh-ts-callgraph-d81ba643.zip 里的 edges_ts.json（取节点集合与文件/行号）。

输出：
  data/symbols.json   纯 JSON，无时间戳，重跑逐字节一致。

本脚本是 build-side 工具：读者无法重跑（calls.jsonl 不随仓发布），
其产物由 data/symbols.json 内的 input md5 + 覆盖计数锚定，见 docs/verification/。
"""
import argparse
import hashlib
import json
import os
import sys
from collections import Counter

ANON = "<anonymous:collapsed>"


def graph_nodes(zip_path):
    import zipfile
    with zipfile.ZipFile(zip_path) as z:
        name = [n for n in z.namelist() if n.endswith("edges_ts.json")][0]
        g = json.loads(z.read(name))
    edges = g["edges"]
    nodes = {}
    for caller, outs in edges.items():
        nodes.setdefault(caller, None)
        for callee in outs:
            nodes.setdefault(callee, None)
    return nodes, len(nodes)


def scan(calls_path, wanted):
    md5 = hashlib.md5()
    lines = 0
    seen = {}                      # sym -> Counter(name)
    with open(calls_path, "rb") as fh:
        for raw in fh:
            md5.update(raw)
            lines += 1
            try:
                d = json.loads(raw)
            except Exception:
                continue
            cs, cn = d.get("caller_sym"), d.get("caller_name")
            if cs and cn and cs in wanted:
                seen.setdefault(cs, Counter())[cn] += 1
            ds, dn = d.get("callee_sym"), d.get("callee_name")
            if ds and dn and ds in wanted:
                seen.setdefault(ds, Counter())[dn] += 1
    return md5.hexdigest().upper(), lines, seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calls", required=True)
    ap.add_argument("--zip", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    nodes, n_nodes = graph_nodes(a.zip)
    wanted = {s for s in nodes if s != ANON}
    print(f"graph nodes: {n_nodes:,} (named-candidates {len(wanted):,}, anon bucket 1)")
    print(f"scanning {a.calls} ({(os.path.getsize(a.calls)):,} B) ...", flush=True)
    calls_md5, lines, seen = scan(a.calls, wanted)
    print(f"  md5 {calls_md5}  lines {lines:,}  syms hit {len(seen):,}")

    out, conflicts = {}, 0
    for sym, cnt in seen.items():
        ranked = cnt.most_common()
        if len(ranked) > 1 and ranked[1][1] * 5 >= ranked[0][1]:
            conflicts += 1
        out[sym] = ranked[0][0]

    named = len([s for s in wanted if s in out])
    unnamed = len(wanted) - named
    payload = {
        "meta": {
            "purpose": "发布包只带 16 位 sym 号，本表回填符号名；键为 edges_ts.json 中出现的节点。",
            "graph_anchor": "D81BA643E78D2C27873813ED3E893DA1",
            "graph_nodes": n_nodes,
            "anonymous_bucket_key": ANON,
            "input": {
                "file": "calls.jsonl (build-side, 不入仓)",
                "bytes": os.path.getsize(a.calls),
                "md5": calls_md5,
                "lines": lines,
            },
            "coverage": {"named": named, "unnamed": unnamed, "ratio": round(named / len(wanted), 6)},
            "name_conflicts": conflicts,
            "note": "名字取自 site 记录中该 sym 的最常出现名；conflicts = 前两名计数相差<5 倍的 sym 数（名字仍取第一名）。",
        },
        "symbols": dict(sorted(out.items())),
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"wrote {a.out}  {os.path.getsize(a.out):,} B  named {named:,}/{len(wanted):,}"
          f" ({named / len(wanted):.2%})  conflicts {conflicts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
