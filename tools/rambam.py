#!/usr/bin/env python3
"""Inventory Mishneh Torah from the Girsa shelf.

Reads the shelf's own work metadata and segment files — never a hand-typed
list — and prints the books, works and segment counts the yesod corpus has to
cover. With --tsv, writes one row per segment: id, book, work, address.

Usage:
    python3 tools/rambam.py --corpus ~/ink-land/girsa/corpus [--tsv OUT]
"""
from __future__ import annotations

import argparse
import json
import os
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--tsv', default='')
    args = ap.parse_args()

    root = os.path.join(args.corpus, 'works', 'mishneh-torah')
    if not os.path.isdir(root):
        print('no mishneh-torah on this shelf:', root, file=sys.stderr)
        return 1

    rows = []
    books: dict[str, dict[str, int]] = {}
    for work in sorted(os.listdir(root)):
        wdir = os.path.join(root, work)
        wj = os.path.join(wdir, 'work.json')
        seg = os.path.join(wdir, 'segments.jsonl')
        if not os.path.isfile(wj) or not os.path.isfile(seg):
            continue
        meta = json.load(open(wj, encoding='utf-8'))
        book = (meta.get('categories') or ['?'])[-1]
        n = 0
        with open(seg, encoding='utf-8') as fh:
            for line in fh:
                s = json.loads(line)
                sid = s.get('id', '')
                rest = sid[len('girsa:mishneh-torah/'):] if sid.startswith(
                    'girsa:mishneh-torah/') else sid
                parts = rest.split('/')
                w = parts[0] if parts else work
                tail = parts[1] if len(parts) > 1 else ''
                addr, _, piece = tail.partition('#')
                rows.append((sid, book, w, addr, piece))
                n += 1
        b = books.setdefault(book, {'works': 0, 'segments': 0})
        b['works'] += 1
        b['segments'] += n

    total = sum(b['segments'] for b in books.values())
    for book in sorted(books, key=lambda k: -books[k]['segments']):
        b = books[book]
        print(f'{book:16} {b["works"]:3} works  {b["segments"]:6} segments')
    print(f'{"total":16} {sum(b["works"] for b in books.values()):3} works  '
          f'{total:6} segments')

    if args.tsv:
        with open(args.tsv, 'w', encoding='utf-8') as f:
            f.write('id\tbook\twork\taddress\tpiece\n')
            for r in rows:
                f.write('\t'.join(r) + '\n')
        print('tsv:', args.tsv, f'({len(rows)} rows)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
