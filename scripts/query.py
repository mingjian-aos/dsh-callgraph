#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读查询：谁调了谁 / 谁在调它 / 一条边的全部出处。纯标准库，直接读 zip。

    python scripts/query.py --selfcheck                      # 复核 14,879 caller / 58,343 边
    python scripts/query.py --callees createDecoder         # createDecoder 调了谁
    python scripts/query.py --callers createDecoder         # 谁在调 createDecoder
    python scripts/query.py --edge createDecoder decoderDecode # 只看一条边的账
    python scripts/query.py --callers createDecoder --limit 20 --json
    python scripts/query.py --graph <zip|json>               # 换图

按什么匹配：`--callers/--callees` 接受 **caller_sym / 文件名 / file:line** 三种写法，
    符号名不是图内字段（图只存 16 位 sym_id），所以按名字查请用 `--at file:line`
    或 `--sym <16位id>`。见 README §怎么查。

退出码：0 成功 / 1 无命中 / 2 参数错误 / 3 自检不一致。
"""

import argparse
import json
import os
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from _graph_io import DEFAULT_GRAPH, load_graph  # noqa: E402

EXPECT_EDGES = 58343
EXPECT_CALLERS = 14879


def rows_of(ED):
    return [(c, k, e) for c, cl in ED.items() for k, e in cl.items()]


def match_caller(ED, spec):
    """caller 侧匹配：sym_id 精确 / 文件子串 / file:line。返回 caller_sym 集合。"""
    out = set()
    if spec in ED:
        out.add(spec)
    if ":" in spec:
        f, _, ln = spec.rpartition(":")
        if ln.isdigit():
            n = int(ln)
            for c, cl in ED.items():
                for e in cl.values():
                    if e["caller_file"] == f.replace("\\", "/") and e["caller_line"] == n:
                        out.add(c)
                        break
                if out:
                    break
    if not out:
        for c, cl in ED.items():
            hit = False
            for e in cl.values():
                if spec in e["caller_file"]:
                    hit = True
                    break
            if hit:
                out.add(c)
    return out


def fmt_edge(c, k, e, depth=0):
    src = "+".join(sorted(e.get("sources") or []))
    return ("  %s%s -> %s\n     %s:%s -> %s:%s  ｜ kind=%s ｜ sites=%s ｜ source=%s ｜ sources=%s"
            " ｜ evidence=%s ｜ method=%s ｜ side=%s/%s"
            % ("  " * depth, c[:10], k[:10],
               e["caller_file"], e["caller_line"], e["callee_file"], e["callee_line"],
               e.get("call_kind"), e.get("call_site_count"), e.get("source"), src,
               e.get("evidence_level"), e.get("resolve_method"),
               e.get("caller_side"), e.get("test_side")))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="query.py", description="只读查询调用图（纯标准库）")
    ap.add_argument("--graph", default=DEFAULT_GRAPH, help="图路径（zip 或 edges_ts.json）")
    ap.add_argument("--selfcheck", action="store_true", help="复核 caller 键与边总数")
    ap.add_argument("--callers", metavar="SPEC", help="谁调了它（callee 侧）")
    ap.add_argument("--callees", metavar="SPEC", help="它调了谁（caller 侧）")
    ap.add_argument("--edge", nargs=2, metavar=("CALLER", "CALLEE"), help="只看一条边")
    ap.add_argument("--at", metavar="FILE:LINE", help="按调用点位置列出所有出边")
    ap.add_argument("--sym", metavar="SYM_ID", help="按 16 位 sym_id 列出出边")
    ap.add_argument("--limit", type=int, default=50, help="只截断打印，总数照报（默认 50）")
    ap.add_argument("--json", action="store_true", help="输出机读 JSON")
    a = ap.parse_args(argv)

    if not os.path.exists(a.graph):
        sys.exit("找不到图：%s\n  先取图：python scripts/get_graph.py" % a.graph)

    G = load_graph(a.graph)
    ED = G["edges"]
    R = rows_of(ED)

    # ---------- selfcheck ----------
    if a.selfcheck:
        n_edges = len(R)
        n_callers = len(ED)
        ok = (n_edges == EXPECT_EDGES and n_callers == EXPECT_CALLERS)
        print("caller 键 %s / 边 %s" % (format(n_callers, ","), format(n_edges, ",")))
        print("期望     %s / %s" % (format(EXPECT_CALLERS, ","), format(EXPECT_EDGES, ",")))
        print("结论：%s" % ("PASS" if ok else "**FAIL**"))
        if a.json:
            print(json.dumps({"callers": n_callers, "edges": n_edges, "pass": ok}, ensure_ascii=False))
        return 0 if ok else 3

    # ---------- --at / --sym 直接列出出边 ----------
    if a.at or a.sym:
        spec = a.sym or a.at
        if a.at:
            f, _, ln = a.at.rpartition(":")
            out = [r for r in R if r[2]["caller_file"] == f.replace("\\", "/")
                   and r[2]["caller_line"] == int(ln)]
        else:
            out = [r for r in R if r[0] == spec]
        if not out:
            print("无命中：%s" % spec)
            return 1
        print("命中 %d 条出边%s：" % (len(out), "" if len(out) <= a.limit else "（只打印前 %d）" % a.limit))
        for c, k, e in out[:a.limit]:
            print(fmt_edge(c, k, e, 0))
        if a.json:
            print(json.dumps([{"caller_sym": c, "callee_sym": k, **e} for c, k, e in out],
                             ensure_ascii=False))
        return 0

    # ---------- --callers（谁调了 X）----------
    if a.callers:
        spec = a.callers.replace("\\", "/")
        out = [r for r in R if spec in (r[2]["callee_file"] or "") or r[1] == spec
               or (":" in spec and "%s:%s" % (r[2]["callee_file"], r[2]["callee_line"]) == spec)]
        if not out:
            print("无命中：%s\n  提示：图内只存 16 位 sym_id，不存函数名。按名字查请用 --at file:line。" % a.callers)
            return 1
        callers = collections.Counter(r[0] for r in out)
        print("命中 %d 条入边，来自 %d 个 caller%s："
              % (len(out), len(callers), "" if len(out) <= a.limit else "（只打印前 %d）" % a.limit))
        for c, k, e in out[:a.limit]:
            print(fmt_edge(c, k, e, 0))
        if a.json:
            print(json.dumps([{"caller_sym": c, "callee_sym": k, **e} for c, k, e in out],
                             ensure_ascii=False))
        return 0

    # ---------- --callees（X 调了谁）----------
    if a.callees:
        specs = match_caller(ED, a.callees)
        if not specs:
            print("无命中：%s\n  提示：接受 16 位 sym_id / 文件子串 / file:line 三种写法。" % a.callees)
            return 1
        out = [r for r in R if r[0] in specs]
        print("caller 命中 %d 个（%s），出边 %d 条%s："
              % (len(specs), ",".join(sorted(s[:10] for s in specs)), len(out),
                 "" if len(out) <= a.limit else "（只打印前 %d）" % a.limit))
        for c, k, e in out[:a.limit]:
            print(fmt_edge(c, k, e, 0))
        if a.json:
            print(json.dumps([{"caller_sym": c, "callee_sym": k, **e} for c, k, e in out],
                             ensure_ascii=False))
        return 0

    # ---------- --edge ----------
    if a.edge:
        c, k = a.edge
        e = ED.get(c, {}).get(k)
        if not e:
            print("无此边：%s -> %s" % (c, k))
            return 1
        print(fmt_edge(c, k, e, 0))
        if a.json:
            print(json.dumps({"caller_sym": c, "callee_sym": k, **e}, ensure_ascii=False))
        return 0

    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
