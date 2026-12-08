# -*- coding: utf-8 -*-
"""生成 data/denominators.json：每个已发布比率的分母出处索引。

    python scripts/build_denominators.py            # 从 release/ 下的图现算，写到 data/
    python scripts/build_denominators.py --check    # 只校验现有 JSON 与图是否一致（不一致退出码 1）

设计约束（与 docs/caliber.md §0 一致）：
  * 本文件是**索引**，不分发任何新数据：分子/分母都写成图内字段路径，读者可逐条复算；
  * `recomputable=false` 的条目（语义轨 / D 层）分子分母都来自建图侧 artifact，**不随仓分发**，
    这里显式标注并与原因并列 —— 不把它们包装成"可复算"。
"""

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _graph_io import DEFAULT_GRAPH, RELEASE_ASSET, load_json_member, load_graph  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data", "denominators.json")
ANCHOR = "D81BA643E78D2C27873813ED3E893DA1"


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest().upper()

# 期望值（与 README / MANIFEST / verify_graph.py 同源；任何一条不符即拒绝写盘）
EXPECT = {
    "edges_total": 58343,
    "static": 58031,
    "static_reg": 119,
    "runtime_only": 193,
    "static_side": 58150,
    "exclusive": 55753,
    "cross": 2278,
    "runtime_records": 4889,
    "dup_merged": 3876,
    "filtered": 820,
    "test_src": 32559,
    "anonymous_edges": 16117,
    "sources_with_runtime": 2471,
    "tsc_evidence": 55872,
    "sum_sites": 1166249,
}


def build():
    g = load_graph(DEFAULT_GRAPH)
    s0 = g["summary"]["sources0"]
    c = g["s14"]["counts"]
    total = g["summary"]["edge_count"]

    # 逐边现算（不依赖 summary.json 的派生块，避免两处定义漂移）
    n_static_only = n_total_only = n_cross = 0
    n_rt_participate = n_anonymous = 0
    n_ev_tsc = n_ev_runtime = 0
    n_test_src = 0
    for k, sub in g["edges"].items():
        if k == "<anonymous:collapsed>":
            n_anonymous += len(sub)
        for e in sub.values():
            ln = len(e["sources"])
            if ln == 1:
                n_total_only += 1
                if e["source"] == "static":
                    n_static_only += 1
            if ln >= 2:
                n_cross += 1
            if "runtime" in e["sources"]:
                n_rt_participate += 1
            if e.get("evidence_level") == "runtime":
                n_ev_runtime += 1
            elif e.get("evidence_level") == "tsc":
                n_ev_tsc += 1
            if e.get("test_side") == "src":
                n_test_src += 1

    vals = {
        "edges_total": total,
        "static": s0["static"],
        "static_reg": s0["static-reg"],
        "runtime_only": s0["runtime"],
        "static_side": s0["static"] + s0["static-reg"],
        "exclusive": n_static_only,
        "exclusive_total": n_total_only,
        "cross": n_cross,
        "runtime_records": c["runtime_edges_in"],
        "dup_merged": c["dup_merged"],
        "filtered": c["filtered_total"],
        "test_src": n_test_src,
        "anonymous_edges": n_anonymous,
        "sources_with_runtime": n_rt_participate,
        "tsc_evidence": n_ev_tsc,
        "runtime_evidence": n_ev_runtime,
        "sum_sites": g["s14"]["closed"]["S_c_call_site_sum"],
    }
    bad = {k: (vals[k], v) for k, v in EXPECT.items() if vals[k] != v}
    if bad:
        sys.exit("期望值不符，拒绝写盘：%s" % bad)

    def item(_id, label, num, num_field, den, den_field, suggestion=""):
        if den and _id.endswith("_per_overlap_edge"):
            ratio = "%.4f×" % (float(num) / den)   # 倍数，不是百分率
        else:
            ratio = "%.4f%%" % (100.0 * num / den) if den else "N/A"
        return {
            "id": _id,
            "label": label,
            "numerator": {"value": num, "field": num_field},
            "denominator": {"value": den, "field": den_field},
            "ratio": ratio,
            "recomputable": True,
            "citation_note": suggestion or "带 md5 + commit 可直接引用",
        }

    items = [
        item("static_side_share", "静态侧（合流前）占全图", vals["static_side"],
             "s14.counts.static_edges", total, "summary.edge_count"),
        item("static_share", "static 主源占全图", vals["static"], "summary.sources0.static",
             total, "summary.edge_count"),
        item("static_reg_share", "static-reg 主源占全图", vals["static_reg"],
             "summary.sources0.static-reg", total, "summary.edge_count"),
        item("runtime_share", "runtime 主源占全图", vals["runtime_only"],
             "summary.sources0.runtime", total, "summary.edge_count"),
        item("exclusive_share", "静态独有边占全图", vals["exclusive"],
             "edges 中 source=static ∧ |sources|=1", total, "summary.edge_count"),
        item("exclusive_total_share", "独有边合计占全图（含注册与运行时独有）",
             vals["exclusive_total"], "edges 中 |sources|=1", total, "summary.edge_count",
             "🚫 本行与上一行不可相减；上一行是其中 static 那一部分"),
        item("cross_confirmed_share", "交叉确认边占全图", vals["cross"], "s14.counts.overlap",
             total, "summary.edge_count"),
        item("runtime_hit_share", "运行时记录命中静态已有键", vals["dup_merged"],
             "s14.counts.dup_merged", vals["runtime_records"], "s14.counts.runtime_edges_in"),
        item("runtime_filtered_share", "运行时候选被过滤", vals["filtered"],
             "s14.counts.filtered_total", vals["runtime_records"], "s14.counts.runtime_edges_in"),
        item("records_per_overlap_edge", "每条重合边平均被几条记录命中", vals["dup_merged"],
             "s14.counts.dup_merged", vals["cross"], "s14.counts.overlap",
             "⚠️ 这是记录/键两个层级相除，只用于说明聚合倍数，不是任何「率」"),
        item("test_src_share", "产品源码边（口径 1b）占生产边", vals["test_src"],
             "summary.test_side.src", total, "summary.edge_count"),
        item("anonymous_share", "匿名聚合桶占全图", vals["anonymous_edges"],
             "edges[<anonymous:collapsed>]", total, "summary.edge_count",
             "⚠️ 必须带「匿名聚合桶」限定；该桶不是具名节点"),
        item("runtime_participation_share", "sources 含 runtime 的边占全图", vals["sources_with_runtime"],
             "summary.by_evidence_level.runtime", total, "summary.edge_count"),
        item("tsc_evidence_share", "证据等级仍为 tsc 的边占全图", vals["tsc_evidence"],
             "summary.by_evidence_level.tsc", total, "summary.edge_count"),
    ]

    # ---- T2 快照级：建图侧聚合快照随仓（data/build_side/），比率与闭包可在仓内算 --------------
    SNAP_DIR = os.path.join(HERE, "data", "build_side")
    cr = load_json(os.path.join(SNAP_DIR, "calls_recount.json"))
    dl = load_json(os.path.join(SNAP_DIR, "d_layer.json"))

    # calls_recount 与证据归档原件逐字节相同，锚死在这
    cr_md5 = md5_of(os.path.join(SNAP_DIR, "calls_recount.json"))
    if cr_md5 != "35DB8BDD49A521BC83A8F694F62E5AE7":
        sys.exit("calls_recount.json 被改动（md5 %s ≠ 35DB8BDD49A521BC83A8F694F62E5AE7）" % cr_md5)

    lines = cr["lines"]
    ext, res, unr = (cr["resolution"][k] for k in ("external", "resolved_in_repo", "unresolved"))
    if ext + res + unr != lines:
        sys.exit("闭包不成立：%d + %d + %d ≠ %d" % (ext, res, unr, lines))
    if sum(cr["unresolved_reason"].values()) != unr:
        sys.exit("unresolved 四类合计 ≠ %d" % unr)
    if sum(cr["unresolved_matrix"].values()) != unr:
        sys.exit("unresolved 十九格合计 ≠ %d" % unr)

    if dl["source_md5"] != "B193035385D21B5261A1CF8B42A93571" or dl["source_bytes"] != 11584:
        sys.exit("d_layer.json 的源锚被改动")
    if dl["touched"] + sum(dl["gap_class"].values()) != dl["denominator"]:
        sys.exit("D 层 touched + 三类 gap ≠ 分母")

    def snap(_id, label, num, num_field, den, den_field, tier, caveat):
        return {
            "id": _id,
            "label": label,
            "numerator": {"value": num, "field": num_field},
            "denominator": {"value": den, "field": den_field},
            "ratio": "%.4f%%" % (100.0 * num / den),
            "recomputable": True,
            "tier": tier,
            "caveat": caveat,
        }

    non = [
        snap("tsc_resolved_rate", "语义轨解析率（剔 external）",
             res, "data/build_side/calls_recount.json:resolution.resolved_in_repo",
             lines - ext, "calls_recount.json:lines − resolution.external（= 953,663 − 623,782）",
             "snapshot_pin",
             "比率与闭包仓内可算；计数已用 md5 锚定的原件重数一次（docs/verification/2026-12-08/recount_calls.txt，三项逐项相同），原件 705.1 MB 不随仓，读者止于快照 md5 + 闭包。"
             "另：仓内 s14.S_c_call_site_sum = 1,166,249 是「边字段求和」不是「站点去重数」，不可互代（差 212,586）。"),
        snap("external_share", "外部调用点占比（combined）",
             ext, "data/build_side/calls_recount.json:resolution.external",
             lines, "calls_recount.json:lines",
             "snapshot_pin",
             "同上；「剔 shadow 版」为 N/A（shadows.jsonl 无站点键），见 docs/caliber.md §3。"),
        snap("d_layer_coverage", "D 层触达率（分母 25,921）",
             dl["touched"], "data/build_side/d_layer.json:touched",
             dl["denominator"], "data/build_side/d_layer.json:denominator",
             "snapshot_pin_old_generation",
             "⚠️ 建于 63,544 条边的旧代图，与本图锚不同代：只可单独引用，🚫 禁止与本图相算或相除（报告 §13）。"),
    ]

    snapshots = [
        {
            "path": "data/build_side/calls_recount.json",
            "bytes": 954,
            "md5": cr_md5,
            "source": "证据归档 G-M/out/calls_recount.json（原件逐字节相同，未改写）",
            "pins": "953,663 条调用点去向 + unresolved 四类十九格",
        },
        {
            "path": "data/build_side/d_layer.json",
            "bytes": os.path.getsize(os.path.join(SNAP_DIR, "d_layer.json")),
            "md5": md5_of(os.path.join(SNAP_DIR, "d_layer.json")),
            "source": "证据归档 G-D/out/a1_d1.json（源 md5 %s，已删含绝对路径的 entries/samples）" % dl["source_md5"],
            "pins": "旧代图 D 层分母 25,921 与 touched 3,120",
        },
    ]

    payload = {
        "schema": "dsh_ts_denominators_v1",
        "graph": {
            "anchor_md5": ANCHOR,
            "release_asset": RELEASE_ASSET,
            "edges": total,
        },
        "generated_by": "scripts/build_denominators.py",
        "note": ("本文件是**分母索引**。两个层级：`denominators` 的分子分母都是图内字段路径（T1，"
                 "对着 D81BA643 逐条可算）；`non_recomputable` 名字保留但内容已全部升级为 T2——分子分母来自 "
                 "`data/build_side/` 的建图侧聚合快照（带 md5、随仓），比率与闭包恒等式仓内可算，"
                 "但**计数本身**仍需 site 级记录重数，故每条都带 `caveat` 说明「能验到哪一步」。"
                 "出处见 data/build_side/PROVENANCE.md。口径见 docs/caliber.md。"),
        "snapshots": snapshots,
        "denominators": items,
        "non_recomputable": non,
    }

    summ = load_json_member(DEFAULT_GRAPH, "summary.json") or {}
    got = (summ.get("generated_from", {}).get("edges_ts.json", {}) or {}).get("md5")
    if got and got.upper() != ANCHOR:
        sys.exit("包内图锚 %s 与期望 %s 不符，拒绝写盘" % (got, ANCHOR))
    return payload


def main(argv):
    payload = build()
    blob = json.dumps(payload, ensure_ascii=False, indent=1) + "\n"
    if "--check" in argv:
        if not os.path.exists(OUT):
            sys.exit("没有 %s，先跑一次不带 --check 的" % OUT)
        cur = io_read(OUT)
        if cur != blob:
            sys.exit("data/denominators.json 与图不一致（图已换代或字段变动），请重跑生成")
        print("一致：%s（可复算 %d 条 / 非可复算 %d 条）"
              % (os.path.relpath(OUT), len(payload["denominators"]), len(payload["non_recomputable"])))
        return 0

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(blob)
    print("写好了：%s（%d B，可复算 %d 条 / 非可复算 %d 条）"
          % (os.path.relpath(OUT), len(blob.encode("utf-8")),
             len(payload["denominators"]), len(payload["non_recomputable"])))
    return 0


def io_read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
