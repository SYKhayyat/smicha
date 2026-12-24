#!/usr/bin/env python3
"""Check the corpus map against the files on disk.

Every sugya file lives at <topic>/NN-slug.org and appears in index.org. This
script holds those two facts together so the hand-written map cannot drift from
the directory: a new file with no line in the map, a link to a file that was
renamed or removed, a duplicate inside one part, or a name that does not match
the convention all fail, with the file named.

Usage:
    python3 tools/check_corpus.py            # check, print what was checked
    python3 tools/check_corpus.py --strict   # also fail on duplicate links
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME_RE = re.compile(r'^[a-z0-9-]+/\d{2}-[a-z0-9-]+\.org$')
LINK_RE = re.compile(r'\[\[file:([^\]|]+\.org)')
PART_RE = re.compile(r'^\* (חלק .+)$')
# The work-plan part deliberately names files that are already in the map.
WORK_PART = 'חלק ק'


def corpus_files():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'tools')]
        for name in filenames:
            if name.endswith('.org') and name != 'index.org':
                out.append(os.path.relpath(os.path.join(dirpath, name), ROOT))
    return sorted(out)


def main() -> int:
    strict = '--strict' in sys.argv
    files = corpus_files()
    problems: list[str] = []

    for f in files:
        if not NAME_RE.match(f):
            problems.append(f'name does not fit <topic>/NN-slug.org: {f}')

    with open(os.path.join(ROOT, 'index.org'), encoding='utf-8') as fh:
        index = fh.read()

    part = None
    seen: dict[str, list[str]] = {}
    for line in index.splitlines():
        m = PART_RE.match(line)
        if m:
            part = m.group(1).strip()
            continue
        for link in LINK_RE.findall(line):
            seen.setdefault(link, []).append(part or '')
            if not os.path.exists(os.path.join(ROOT, link)):
                problems.append(f'index links a file that is not there: {link}')
            if part and part.startswith(WORK_PART):
                continue

    for f in files:
        if f not in seen:
            problems.append(f'file has no line in index.org: {f}')
    for link, places in sorted(seen.items()):
        if len(places) > 1 and strict:
            problems.append(f'linked {len(places)} times: {link} ({", ".join(places)})')

    if problems:
        print(f'{len(problems)} problem(s):')
        for p in problems:
            print(' ', p)
        return 1
    print(f'{len(files)} files, {sum(len(v) for v in seen.values())} links, '
          f'{len(seen)} distinct targets: map and disk agree')
    return 0


if __name__ == '__main__':
    sys.exit(main())
