#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从发布包导出边表 CSV（不外挂任何库；zip 里已带一份，这是重导入口）。

    python scripts/export_csv.py                    # 导出到 ./DSH-TS调用图-v1.0-edges.csv
    python scripts/export_csv.py --out my.csv
    python scripts/export_csv.py --graph <zip|json> --from-json   # 从图 JSON 重新生成（不经 zip 里的 CSV）

退出码：0 成功 / 2 文件缺失 / 3 输出行数不一致（与图内边数不符）。
"""

import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from _graph_io import DEFAULT_GRAPH, CSV_MEMBER, load_graph, load_member  # noqa: E402

FIELDS = ['caller_sym', 'callee_sym', 'caller_file', 'caller_line', 'callee_file', 'callee_line',
          'call_kind', 'call_site_count', 'source', 'sources', 'evidence_level', 'resolve_method',
          'lang', 'caller_side', 'test_side']

REPO_ROOT = os.path.dirname(HERE)
DEFAULT_OUT = os.path.join(REPO_ROOT, CSV_MEMBER)


def write_from_json(graph_path, out):
    G = load_graph(graph_path)
    ED = G['edges']
    n = 0
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for caller, callees in ED.items():
            for callee, e in callees.items():
                w.writerow({
                    'caller_sym': e['caller_sym'], 'callee_sym': e['callee_sym'],
                    'caller_file': e['caller_file'], 'caller_line': e['caller_line'],
                    'callee_file': e['callee_file'], 'callee_line': e['callee_line'],
                    'call_kind': e.get('call_kind'), 'call_site_count': e.get('call_site_count'),
                    'source': e.get('source'), 'sources': '+'.join(e.get('sources') or []),
                    'evidence_level': e.get('evidence_level'),
                    'resolve_method': e.get('resolve_method'),
                    'lang': e.get('lang'), 'caller_side': e.get('caller_side'),
                    'test_side': e.get('test_side'),
                })
                n += 1
    return n, len(ED)


def main(argv=None):
    ap = argparse.ArgumentParser(prog='export_csv.py', description='从发布包导出边表 CSV')
    ap.add_argument('--graph', default=DEFAULT_GRAPH, help='图路径（zip 或 edges_ts.json）')
    ap.add_argument('--out', default=DEFAULT_OUT, help='输出 CSV 路径')
    ap.add_argument('--from-json', action='store_true',
                    help='从图 JSON 逐边重建（默认优先用 zip 内的 CSV 成员）')
    a = ap.parse_args(argv)

    if not os.path.exists(a.graph):
        sys.exit('找不到图：%s\n  先取图：python scripts/get_graph.py' % a.graph)

    if not a.from_json:
        raw = load_member(a.graph, CSV_MEMBER)
        if raw is not None:
            with open(a.out, 'wb') as fh:
                fh.write(raw)
            lines = raw.decode('utf-8-sig').count('\n')
            G = load_graph(a.graph)
            want = sum(len(v) for v in G['edges'].values())
            got = lines - 1  # 去表头
            print('[ok] %s  %d 行（不含表头）' % (a.out, got))
            if got != want:
                sys.stderr.write('行数不一致：CSV %d / 图 %d\n' % (got, want))
                return 3
            return 0

    n, callers = write_from_json(a.graph, a.out)
    G = load_graph(a.graph)
    want = sum(len(v) for v in G['edges'].values())
    print('[ok] %s  %d 行 / %d caller' % (a.out, n, callers))
    if n != want:
        sys.stderr.write('行数不一致：导出 %d / 图 %d\n' % (n, want))
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
