# -*- coding: utf-8 -*-
"""图加载器（纯标准库）：.zip 用 zipfile 直读，其他按 UTF-8 JSON 读。

给 verify_graph.py / query.py / export_csv.py 共用，使它们**不必先解压** 28 MB 的 edges_ts.json。

    from _graph_io import DEFAULT_GRAPH, load_graph, load_member
    db = load_graph(DEFAULT_GRAPH)
"""

import io
import json
import os
import sys
import zipfile

GRAPH_MEMBER = "edges_ts.json"
SUMMARY_MEMBER = "summary.json"
CSV_MEMBER = "DSH-TS调用图-v1.0-edges.csv"
RELEASE_ASSET = "dsh-ts-callgraph-d81ba643.zip"
DOWNLOAD_URL = ("https://github.com/mingjian-aos/dsh-callgraph"
                "/releases/latest/download/" + RELEASE_ASSET)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_GRAPH = os.path.join(REPO_ROOT, "release", RELEASE_ASSET)


def missing_hint(path):
    """缺图时的一句话说明：去哪里取、怎么取、拿到之后不用解压。"""
    return ("找不到图：%s\n"
            "  图不在 git 里（28 MB JSON）。先取一份，约 4.1 MiB：\n"
            "    python scripts/get_graph.py\n"
            "  或手动下载：%s\n"
            "  拿到后放 release/ 即可，不必解压——脚本直接读 zip。" % (path, DOWNLOAD_URL))


def _open_zip(path):
    try:
        return zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as exc:
        sys.exit("打不开 zip：%s（%s）" % (path, exc))


def load_member(path, member):
    """从 zip 或同级目录里取一个成员，返回 bytes；找不到返回 None。"""
    if path.lower().endswith(".zip"):
        zf = _open_zip(path)
        with zf:
            members = [n for n in zf.namelist() if os.path.basename(n) == member]
            if not members:
                return None
            with zf.open(members[0]) as fh:
                return fh.read()
    # 裸文件：同目录下找
    cand = os.path.join(os.path.dirname(os.path.abspath(path)), member)
    if os.path.exists(cand):
        with open(cand, "rb") as fh:
            return fh.read()
    return None


def load_json_member(path, member):
    raw = load_member(path, member)
    return None if raw is None else json.loads(raw.decode("utf-8"))


def load_graph(path):
    if not os.path.exists(path):
        sys.exit(missing_hint(path))

    if path.lower().endswith(".zip"):
        zf = _open_zip(path)
        with zf:
            members = [n for n in zf.namelist() if os.path.basename(n) == GRAPH_MEMBER]
            if not members:
                sys.exit("zip 里没有 %s：%s\n  该包内容应含 %s / %s / %s"
                         % (GRAPH_MEMBER, path, GRAPH_MEMBER, SUMMARY_MEMBER, CSV_MEMBER))
            with zf.open(members[0]) as fh:
                return json.load(io.TextIOWrapper(fh, encoding="utf-8"))

    try:
        with io.open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as exc:
        sys.exit("读不了图：%s（%s）" % (path, exc))
