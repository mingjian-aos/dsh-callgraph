#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""打发布包（维护脚本）：把一个图 JSON + 摘要 + 边表压成一个 zip，并打印三个成员的字节与 md5。

    python scripts/_pack_release.py --edges <edges_ts.json> --summary <summary.json> \
                                    --csv <edges.csv> --out release/dsh-ts-callgraph-<锚前8位>.zip

本脚本不含任何本机路径：所有输入都由参数传入。打完把 zip md5 / 图 md5 填进：
    scripts/get_graph.py 的 EXPECT_MD5 / EXPECT_BYTES
    release/MANIFEST.txt
"""

import argparse
import hashlib
import json
import os
import zipfile

GRAPH_MEMBER = "edges_ts.json"
SUMMARY_MEMBER = "summary.json"
CSV_MEMBER = "DSH-TS调用图-v1.0-edges.csv"


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(prog="_pack_release.py", description="打发布包 zip（维护脚本）")
    ap.add_argument("--edges", required=True, help="图 JSON（edges_ts.json）")
    ap.add_argument("--summary", required=True, help="摘要 JSON")
    ap.add_argument("--csv", required=True, help="边表 CSV")
    ap.add_argument("--out", required=True, help="输出 zip 路径")
    a = ap.parse_args()

    for p in (a.edges, a.summary, a.csv):
        if not os.path.exists(p):
            raise SystemExit("找不到：%s" % p)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(a.edges, GRAPH_MEMBER)
        z.write(a.summary, SUMMARY_MEMBER)
        z.write(a.csv, CSV_MEMBER)

    print("zip   %s" % a.out)
    print("      %s B  md5 %s" % (format(os.path.getsize(a.out), ","), md5_of(a.out)))
    with zipfile.ZipFile(a.out) as z:
        for i in z.infolist():
            h = hashlib.md5(z.read(i.filename)).hexdigest().upper()
            print("  %-34s %12d -> %12d  md5 %s"
                  % (i.filename, i.file_size, i.compress_size, h))
    print("\n记得回填：scripts/get_graph.py 的 EXPECT_MD5/EXPECT_BYTES、release/MANIFEST.txt")


if __name__ == "__main__":
    main()
