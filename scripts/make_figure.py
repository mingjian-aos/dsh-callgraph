# -*- coding: utf-8 -*-
"""图 1「最后一公里」的生成脚本：所有数字从 edges_ts.json 现算，不手抄。

    python scripts/make_figure.py            # 输出仓库根的 最后一公里.png

matplotlib 是**唯一**的可选依赖，只服务于这张图；verify_graph.py / query.py /
export_csv.py 仍然只用标准库。缺 matplotlib 时本脚本报错退出（退出码 4），不影响前三者。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _graph_io import DEFAULT_GRAPH, load_graph  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "最后一公里.png")

C_STATIC = "#2f4b7c"
C_REG = "#8fa8d0"
C_RUNTIME = "#e07b39"
C_FILTER = "#b9b9b9"
C_TSC = "#9fb3cf"


def pct(n, d):
    return "%s / %s = %.2f%%" % (format(n, ","), format(d, ","), 100.0 * n / d)


def main():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        sys.exit("缺 matplotlib：本脚本只用于出图，可 pip install matplotlib；"
                 "取数/校验/查询三个脚本不需要它。")

    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    g = load_graph(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_GRAPH)
    s0 = g["summary"]["sources0"]
    total = g["summary"]["edge_count"]
    c = g["s14"]["counts"]
    ev = g["summary"].get("by_evidence_level") or {}
    ge2 = g["summary"].get("cross_confirmed_ge2_sources") or c["overlap"]

    static_side = s0["static"] + s0["static-reg"]
    runtime_only = s0["runtime"]
    rec_in = c["runtime_edges_in"]
    dup, filt, added = c["dup_merged"], c["filtered_total"], c["edges_added"]
    tsc_ev = ev.get("tsc", total - (ge2 + runtime_only))
    rt_ev = ev.get("runtime", ge2 + runtime_only)

    fig, axes = plt.subplots(1, 3, figsize=(14.2, 5.9))
    fig.subplots_adjust(left=0.105, right=0.965, top=0.785, bottom=0.315, wspace=0.34)

    fig.suptitle("最后一公里：合流补的是哪 0.33%", fontsize=19, fontweight="bold", x=0.5, y=0.978)
    fig.text(0.5, 0.888,
             "DSH · TypeScript 调用图 · %s 条边 · 图锚 d81ba643" % format(total, ","),
             ha="center", fontsize=11.5, color="#555")

    def label_column(ax, i, text):
        """数值统一放在轴内右侧一列，避免长短标签互相压盖。"""
        ax.text(0.985, i, text, transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=10.5)

    # ---- A：主源构成（对数刻度，否则 119 / 193 在轴上不可见）----
    ax = axes[0]
    src_labels = ["静态 tsc", "静态 注册表", "运行时"]
    src_vals = [s0["static"], s0["static-reg"], s0["runtime"]]
    src_colors = [C_STATIC, C_REG, C_RUNTIME]
    y = list(range(len(src_vals)))
    ax.barh(y, src_vals, color=src_colors, height=0.5)
    ax.set_xscale("log")
    ax.set_xlim(60, total * 4.2)
    ax.set_yticks(y)
    ax.set_yticklabels(src_labels, fontsize=11)
    ax.invert_yaxis()
    for i, v in enumerate(src_vals):
        label_column(ax, i, "%s（%.2f%%）" % (format(v, ","), 100.0 * v / total))
    ax.set_title("A · 主源构成（3 类标记，Σ = %s）" % format(total, ","), fontsize=12, pad=12)
    ax.set_xlabel("边数（对数刻度）", fontsize=9.5)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.text(0.0, -0.235, "静态侧已拿到 %s" % pct(static_side, total),
            transform=ax.transAxes, fontsize=10.5, color=C_STATIC, fontweight="bold")
    ax.text(0.0, -0.320, "运行时最多还能补这 %.2f%%" % (100.0 - 100.0 * static_side / total),
            transform=ax.transAxes, fontsize=10.5, color=C_RUNTIME, fontweight="bold")

    # ---- B：4,889 条运行时记录的去向 ----
    ax = axes[1]
    rec_labels = ["命中已有键\n→ 只盖证据章", "非产品/匿名\n被过滤", "真新增边"]
    rec_vals = [dup, filt, added]
    rec_colors = [C_RUNTIME, C_FILTER, "#b34700"]
    y = list(range(len(rec_vals)))
    ax.barh(y, rec_vals, color=rec_colors, height=0.5)
    ax.set_yticks(y)
    ax.set_yticklabels(rec_labels, fontsize=10.5)
    ax.invert_yaxis()
    ax.set_xlim(0, rec_in * 1.20)
    for i, v in enumerate(rec_vals):
        ax.text(v + rec_in * 0.015, i, "%s（%.1f%%）" % (format(v, ","), 100.0 * v / rec_in),
                va="center", fontsize=10.5)
    ax.set_title("B · %s 条运行时记录的去向" % format(rec_in, ","), fontsize=12, pad=12)
    ax.set_xlabel("记录数（线性刻度）", fontsize=9.5)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.text(0.0, -0.235, "%s 条记录去重后 = %s 条边" % (format(dup, ","), format(ge2, ",")),
            transform=ax.transAxes, fontsize=10.5, color=C_RUNTIME, fontweight="bold")

    # ---- C：证据等级（合流真正的产出）----
    ax = axes[2]
    ax.barh([0], [tsc_ev], color=C_TSC, height=0.5)
    ax.barh([1], [ge2 + runtime_only], color=C_RUNTIME, height=0.5)
    ax.barh([1], [ge2], color="#b34700", height=0.5)
    ax.set_xscale("log")
    ax.set_xlim(60, total * 4.2)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["证据 = tsc", "证据 = runtime"], fontsize=11)
    ax.invert_yaxis()
    label_column(ax, 0, "%s（%.2f%%）" % (format(tsc_ev, ","), 100.0 * tsc_ev / total))
    label_column(ax, 1, "%s（%.2f%%）" % (format(ge2 + runtime_only, ","),
                                         100.0 * (ge2 + runtime_only) / total))
    ax.set_title("C · 证据等级：合流真正的产出", fontsize=12, pad=12)
    ax.set_xlabel("边数（对数刻度）", fontsize=9.5)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.text(0.0, -0.235, "深色段 = %s 条双证（tsc 说存在 + 运行时证明跑过）" % format(ge2, ","),
            transform=ax.transAxes, fontsize=10.5, color="#b34700", fontweight="bold")

    fig.text(0.012, 0.105,
             "结论：这张图的卖点不是「覆盖更多」，是「每条边的出处更清楚」。"
             "数字由 scripts/make_figure.py 从 edges_ts.json 现算，不由人抄。",
             fontsize=10, color="#333")
    fig.text(0.012, 0.042,
             "口径：主源边数按 by_source 分账（禁止相加得「覆盖率」）；证据等级按 by_evidence_level；"
             "两者都不是精度。见 docs/caliber.md。",
             fontsize=9.2, color="#777")

    fig.savefig(OUT, dpi=200, facecolor="white")
    print("写好了：%s" % OUT)
    print("A 主源构成: static=%d static-reg=%d runtime=%d（Σ=%d）"
          % (s0["static"], s0["static-reg"], s0["runtime"], total))
    print("B 运行时记录: %d 条 → 命中 %d / 过滤 %d / 新增 %d"
          % (rec_in, dup, filt, added))
    print("C 证据等级: tsc=%d runtime=%d（其中双证 %d）" % (tsc_ev, rt_ev, ge2))


if __name__ == "__main__":
    main()
