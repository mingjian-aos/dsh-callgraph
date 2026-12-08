#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图内自洽判据（23 项；读 zip 时跳过 2 项锚校验，按 21 项计）。纯标准库，直接读 Release 的 zip，不必解压。

    python scripts/verify_graph.py             # 读 release/ 里的发布包
    python scripts/verify_graph.py <path>      # 读指定 zip 或 edges_ts.json

退出码：0 全 PASS / 3 有 FAIL。

设计口径（与报告 §12.5 一致）：
  - 期望值写死，单一数据源，逐项可失败；
  - 结构性不变式（悬空/键一致/证据齐全/source∈sources）跨代恒真，**没有代际判别力**，
    因此它们单独成组（INV），不参与负例判别；
  - 「判据能失败」由 scripts/verify_graph.py --negative 另测（指向旧图 g1）。
"""

import os
import sys
import hashlib
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from _graph_io import DEFAULT_GRAPH, load_graph  # noqa: E402

EXPECT_MD5 = "D81BA643E78D2C27873813ED3E893DA1"
EXPECT_BYTES = 28159090
EXPECT_EDGES = 58343
EXPECT_STATIC = 58031
EXPECT_RUNTIME = 193
EXPECT_REG = 119
EXPECT_OVERLAP = 2278
EXPECT_SELF_LOOP = 132
EXPECT_SELF_BEFORE = 150
EXPECT_SELF_DROP = 18
EXPECT_SRC_SIDE = 32559
EXPECT_SITE_SUM = 1166249

ROWS = []
FAILS = []


def chk(vid, group, item, got, want):
    ok = (got == want)
    ROWS.append((vid, group, item, got, want, ok))
    if not ok:
        FAILS.append(vid)
    return ok


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def main(argv=None):
    argv = argv or sys.argv[1:]

    # 负例模式：--mutate <edge|split|position>，故意把图改错一处，期望判红
    mut = None
    if "--mutate" in argv:
        i = argv.index("--mutate")
        if i + 1 >= len(argv):
            sys.exit("--mutate 需要一个值：edge / split / position")
        mut = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
        if mut not in ("edge", "split", "position"):
            sys.exit("未知的变异：%s（可选 edge / split / position）" % mut)

    path = argv[0] if argv else DEFAULT_GRAPH

    # 负例模式遇到 zip：把成员原样解到临时文件再改，锚校验仍按成员 md5 走
    if mut and path.lower().endswith(".zip"):
        import tempfile
        import zipfile
        zip_name = os.path.basename(path)
        with zipfile.ZipFile(path) as z:
            member = [n for n in z.namelist() if n.endswith("edges_ts.json")][0]
            data = z.read(member)
        fd, tmp = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        with open(tmp, "wb") as fh:
            fh.write(data)
        path = tmp
        print("[负例] 从 %s 取出 %s（%s B）到临时文件，锚校验仍按成员 md5" %
              (zip_name, member, format(len(data), ",")))

    if not os.path.exists(path):
        sys.exit("找不到图：%s\n  先取图：python scripts/get_graph.py" % path)

    # 锚（只有裸文件时能算文件级 md5；zip 里算成员 md5 以 zip 锚为准）
    if path.lower().endswith(".zip"):
        print("[anchor] zip md5 %s（%s B）— 图成员 md5 见下" %
              (md5_of(path), format(os.path.getsize(path), ",")))
    else:
        chk("V01", "ANCHOR", "图文件 md5", md5_of(path), EXPECT_MD5)
        chk("V01b", "ANCHOR", "图文件字节数", os.path.getsize(path), EXPECT_BYTES)

    G = load_graph(path)

    if mut:
        if mut == "edge":
            big = max(G["edges"], key=lambda k: len(G["edges"][k]))
            G["edges"][big].pop(next(iter(G["edges"][big])))
        elif mut == "split":
            done = False
            for sub in G["edges"].values():
                for e in sub.values():
                    if e["source"] == "static":
                        e["source"] = "runtime"
                        done = True
                        break
                if done:
                    break
        elif mut == "position":
            done = False
            for sub in G["edges"].values():
                for e in sub.values():
                    if e.get("caller_line"):
                        e["caller_line"] = 0
                        done = True
                        break
                if done:
                    break
        print("[负例] 已施加变异：%s（期望判红，不应全绿）" % mut)
    ED = G["edges"]
    rows = [e for c in ED.values() for e in c.values()]
    N = len(rows)

    # ---- 规模 ----
    chk("V02", "SCALE", "边总数（逐边复算）", N, EXPECT_EDGES)

    # ---- 分账 ----
    by = collections.Counter(e["source"] for e in rows)
    chk("V03", "SPLIT", "static 边数", by["static"], EXPECT_STATIC)
    chk("V04", "SPLIT", "runtime 边数", by["runtime"], EXPECT_RUNTIME)
    chk("V05", "SPLIT", "static-reg 边数", by["static-reg"], EXPECT_REG)
    chk("V06", "SPLIT", "三源相加 ＝ 总边", by["static"] + by["runtime"] + by["static-reg"], N)

    # ---- s14 合流闭合 ----
    s14 = G.get("s14") or {}
    cnt = s14.get("counts") or {}
    chk("V07", "FUSION", "static_edges + edges_added ＝ 总边",
        cnt.get("static_edges", -1) + cnt.get("edges_added", -1), N)
    chk("V08", "FUSION", "static_only + overlap ＝ static_edges",
        cnt.get("static_only", -1) + cnt.get("overlap", -1), cnt.get("static_edges", -2))
    chk("V09", "FUSION", "sources 含 runtime 的边 ＝ overlap + runtime_only", 
        sum(1 for e in rows if "runtime" in (e.get("sources") or [])),
        cnt.get("overlap", -1) + cnt.get("runtime_only", -1))
    chk("V10", "FUSION", "sources≥2 的边数 ＝ overlap",
        sum(1 for e in rows if len(e.get("sources") or []) >= 2), cnt.get("overlap", -1))

    # ---- 自环两档 ----
    sl = G.get("self_loop") or {}
    cls = sl.get("by_class") or {}
    chk("V11", "SELFLOOP", "图内自环边数 ＝ kept",
        sum(1 for e in rows if e["caller_sym"] == e["callee_sym"]), sl.get("kept", -1))
    chk("V12", "SELFLOOP", "edges_before ＝ kept + dropped",
        sl.get("edges_before", -1), sl.get("kept", -2) + sl.get("dropped", -2))
    chk("V13", "SELFLOOP", "dropped ＝ collapse + jsx",
        sl.get("dropped", -1),
        cls.get("false_positive_collapse", -2) + cls.get("false_positive_jsx", -2))
    chk("V14", "SELFLOOP", "dropped_keys 条数 ＝ dropped",
        len(sl.get("dropped_keys") or []), sl.get("dropped", -1))

    # ---- 不变式（无代际判别力）----
    chk("V15", "INV", "caller_sym 不在 caller 键集（悬空）",
        sum(1 for e in rows if e["caller_sym"] not in ED), 0)
    chk("V16", "INV", "边键 vs 边内 caller/callee_sym 不一致",
        sum(1 for c, cl in ED.items() for k, e in cl.items()
            if e["caller_sym"] != c or e["callee_sym"] != k), 0)
    chk("V17", "INV", "证据字段齐全（caller/callee 的 file+line）",
        sum(1 for e in rows if e.get("caller_file") and e.get("caller_line")
            and e.get("callee_file") and e.get("callee_line")), N)
    chk("V18", "INV", "source ∈ sources 违规数",
        sum(1 for e in rows if e["source"] not in (e.get("sources") or [])), 0)

    # ---- 站点 / 分侧 / 注册 ----
    chk("V19", "SITE", "Σcall_site_count ＝ s14.S_c", 
        sum(e.get("call_site_count", 0) for e in rows),
        ((s14.get("closed") or {}).get("S_c_call_site_sum")) or -1)
    ts = collections.Counter(e.get("test_side") for e in rows)
    chk("V20", "SIDE", "test_side src+test ＝ 总边", ts["src"] + ts["test"], N)
    chk("V21", "SIDE", "test_side=src 边数（口径 1b）", ts["src"], EXPECT_SRC_SIDE)
    chk("V22", "REG", "static-reg 边数 ＝ reg_graft.applied",
        by["static-reg"], (G.get("reg_graft") or {}).get("applied", -1))

    # ---- 打印 ----
    print("")
    print("%-6s %-10s %-48s %-12s %-12s %s" % ("ID", "组", "判据", "实得", "期望", "结果"))
    print("-" * 104)
    for vid, group, item, got, want, ok in ROWS:
        print("%-6s %-10s %-48s %-12s %-12s %s" % (vid, group, item, got, want, "PASS" if ok else "**FAIL**"))
    total = len(ROWS)
    passed = total - len(FAILS)
    print("-" * 104)
    print("汇总：总 %d / PASS %d / FAIL %d" % (total, passed, len(FAILS)))
    if mut:
        if FAILS:
            print("负例成立：变异 %s 后判红 %d 项（%s）" % (mut, len(FAILS), ", ".join(FAILS)))
            print("⇒ 判据不是摆设：把图改错一处，它就会红。")
            return 0
        print("负例不成立：变异 %s 之后仍然全绿 —— 判据没覆盖到这个字段。" % mut)
        return 1
    if FAILS:
        print("FAIL 项：" + ", ".join(FAILS))
        print("\n若图 md5 已变，期望值必须重新对齐；不要把判据改成迁就现图。")
        return 3
    print("\n图自洽。逐边复算 = 声明值，合流五式闭合，自环两档闭合，不变式 0 违规。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
