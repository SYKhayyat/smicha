#!/usr/bin/env python3
"""Verify smicha's marei mekomot against the local Girsa shelf.

The notes in this repository were written from memory, and a mareh makom that
could not be checked was marked ⚠. This tool replaces the network-bound
PowerShell script with the shelf itself: it extracts every citation it can find
in the .org files, resolves each one through Girsa's own resolver (girsa-mcp,
read-only), and reports what came back.

Usage:
    python3 tools/verify_citations.py --corpus <corpus> --personal <personal> \
        --index <index> [--girsa-mcp <path>] [--tsv OUT] [--json OUT]

Exit status is 0 when every extracted citation settled, 1 otherwise, so it can
be wired into a check once the corpus is clean.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

# --- Hebrew numerals -------------------------------------------------------

LETTERS = {
    'א': 1, 'ב': 2, 'ג': 3, 'ד': 4, 'ה': 5, 'ו': 6, 'ז': 7, 'ח': 8, 'ט': 9,
    'י': 10, 'כ': 20, 'ל': 30, 'מ': 40, 'נ': 50, 'ס': 60, 'ע': 70, 'פ': 80,
    'צ': 90, 'ק': 100, 'ר': 200, 'ש': 300, 'ת': 400,
    'ך': 20, 'ם': 40, 'ן': 50, 'ף': 80, 'ץ': 90,
}
NUM_CHARS = ''.join(LETTERS)
HEB = '\u05d0-\u05ea'
NUM_TOKEN = r'[' + NUM_CHARS + r']+(?:["\'][' + NUM_CHARS + r']+)?'


def hebrew_number(text: str) -> int | None:
    """Hebrew numeral (with or without gershayim) → int, else None."""
    if not text:
        return None
    text = (text.replace('״', '"').replace('׳', "'")
                .replace('"', '').replace("'", ''))
    total = 0
    for ch in text:
        if ch in LETTERS:
            total += LETTERS[ch]
        elif ch in ' \t':
            continue
        else:
            return None
    if total <= 0 or total > 1500:
        return None
    return total


def norm(s: str) -> str:
    return (s.replace('״', '"').replace('׳', "'")
             .replace('“', '"').replace('”', '"')
             .replace('–', '-').replace('—', '-'))


# --- Where in Shulchan Arukh a directory lives -----------------------------

DEFAULT_BRANCH = {
    'shabbos': 'או"ח', 'moadim': 'או"ח', 'zeraim': 'או"ח', 'tefillah': 'או"ח',
    'berachos': 'או"ח', 'talmud-torah': 'או"ח', 'psak-halacha': 'או"ח',
    'bein-adam-lachaveiro': 'או"ח', 'kodshim': 'או"ח',
    'issur-veheter': 'יו"ד', 'basar-bechalav': 'יו"ד', 'taaroves': 'יו"ד',
    'yoreh-deah': 'יו"ד', 'nidda': 'יו"ד', 'taharos': 'יו"ד',
    'choshen-mishpat': 'חו"מ', 'even-haezer': 'אה"ע',
}

BRANCHES = [
    (re.compile(r'או"ח|א"ח|אורח חיים'), 'או"ח'),
    (re.compile(r'יו"ד|יורה דעה'), 'יו"ד'),
    (re.compile(r'אה"ע|אבן העזר'), 'אה"ע'),
    (re.compile(r'חו"מ|חושן משפט'), 'חו"מ'),
]

AUTHORS = [
    'שולחן ערוך הרב', 'שולחן ערוך', 'שו"ע', 'הרמ"א', 'רמ"א',
    'מגן אברהם', 'מג"א', 'משנה ברורה', 'מ"ב', 'ערוך השלחן', 'ערוה"ש',
    'פרי מגדים', 'פמ"ג', 'אליה רבה', 'פרי חדש', 'כף החיים', 'בן איש חי',
    'יביע אומר', 'ילקוט יוסף', 'חזון עובדיה', 'אגרות משה', 'מנחת יצחק',
    'שבט הלוי', 'חזו"א', 'בית יוסף', 'חיי אדם', 'לבוש', 'ט"ז', 'ש"ך',
]
AUTHOR_RE = re.compile('(' + '|'.join(AUTHORS) + ')')

# Names the resolver knows; anything not listed is sent as written.
CANON_AUTHOR = {
    'שולחן ערוך': 'שו"ע', 'מג"א': 'מגן אברהם', 'מ"ב': 'משנה ברורה',
    'ערוה"ש': 'ערוך השלחן', 'פמ"ג': 'פרי מגדים',
    'רמ"א': 'שו"ע', 'הרמ"א': 'שו"ע',
}

# Commentaries that carry their own siman:seif-katan numbering.
NEEDS_SIMAN_SEIF = {'מג"א', 'מגן אברהם', 'מ"ב', 'משנה ברורה',
                    'ערוה"ש'}
NO_BRANCH = NEEDS_SIMAN_SEIF | {'פרי מגדים', 'פמ"ג', 'ט"ז', 'ש"ך',
                                'אליה רבה', 'פרי חדש', 'כף החיים', 'לבוש',
                                'חיי אדם'}

SIMAN_RE = re.compile(r'(?:סי[\'"]?\s*|סימן\s*)(' + NUM_TOKEN + ')')
SEIF_RE = re.compile(r'(?:ס"ק|ס"ע|סעיף קטן|סעיף|:)\s*(' + NUM_TOKEN + ')')
SHORT_SEIF_RE = re.compile(
    r'\sס["\']([' + NUM_CHARS + r']{1,2})\b')
def branch_of(rel_path: str) -> str:
    return DEFAULT_BRANCH.get(rel_path.split('/')[0], 'או"ח')


def branch_near(line: str, pos: int) -> str | None:
    start = max(0, pos - 120)
    window = line[start:pos + 180]
    for pat, name in BRANCHES:
        if pat.search(window):
            return name
    return None


def clause(window: str) -> str:
    """Trim at the first structural break so the next author is not read here."""
    m = re.search(r'::|\s-\s|\|', window)
    return window[:m.start()] if m else window


RAMBAM_ALIAS = {
    'יום טוב': 'שביתת יום טוב',
    'מעשר שני': 'מעשר שני ונטע רבעי',
    'שביעית ויובל': 'שמיטה ויובל',
}


def parse_rambam(clause_text: str):
    """One רמב״ם reference from a clause, or None.

    Accepts the shapes the notes use: רמב״ם הלכות שבת פי״ב ה״א, ...
    רמב״ם הלכות שבת פרק יב הלכה א, ... שבת יב:א, ... שבת פי״ב.
    """
    body = clause_text.strip()
    body = body.replace('רמב"ם', '', 1).strip()
    body = re.sub(r'^הלכות\s+', '', body).strip()
    body = re.sub(r'^הל[\'\u05f3]\s+', '', body).strip()
    body = re.split(r'[,;\u2014\u2013-]', body)[0].strip()
    toks = body.split()
    if not toks:
        return None
    book_words = []
    rest = ''
    for i, tok in enumerate(toks):
        if (re.match(r'^(?:פ|פי|פרק|[א-ת"]+:?$)', tok) and i > 0
                and hebrew_number(tok) is None):
            rest = ' '.join(toks[i:])
            break
        if ':' in tok:
            rest = ' '.join(toks[i:])
            break
        book_words.append(tok)
    else:
        rest = ''
    if not book_words:
        return None
    book = ' '.join(book_words)
    if book in ('ריש', 'סוף'):
        return None
    perek = halacha = None
    if rest:
        r = rest
        m = re.search(r'(\d+)\s*:\s*(\d+)', r)
        if m:
            perek, halacha = m.group(1), m.group(2)
        if perek is None:
            m = re.search(r'(?:פרק|פי"|פ"|פ)?\s*(' + NUM_TOKEN + ')', r)
            if m and hebrew_number(m.group(1)):
                perek = m.group(1)
                after = r[m.end():]
                m2 = re.search(r'(?:הלכה|ה"|ה)?\s*(' + NUM_TOKEN + ')', after)
                if m2 and hebrew_number(m2.group(1)):
                    halacha = m2.group(1)
    if not perek:
        return None
    return book, perek, halacha


def tractate_candidates(phrase: str, daf: str, amud: str):
    words = phrase.split()
    out = []
    for n in range(min(len(words), 3), 0, -1):
        tail = ' '.join(words[-n:])
        for form in (tail, re.sub(r'^[בהלמוש]', '', tail)):
            c = f'{form} {daf} ע"{amud}'
            if c not in out:
                out.append(c)
    return out


def extract_refs(rel_path: str, text: str):
    """Yield dicts {file, line, kind, candidates, typed} for one .org file."""
    default_branch = branch_of(rel_path)
    num = r'[' + NUM_CHARS + r']+(?:["\'][ -~]?[' + NUM_CHARS + r']+)?'
    gemara_re = re.compile(
        r'([' + HEB + r'"]+(?:\s+[' + HEB + r'"]+){0,3})\s+('
        + num + r')\s+ע["\']([אב])')
    rambam_start = re.compile(r'רמב"ם[^.;|]*')
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = norm(raw)
        if not line.strip():
            continue

        # Shulchan Arukh and its commentators
        for m in AUTHOR_RE.finditer(line):
            author = m.group(1)
            window = clause(line[m.start():m.start() + 75])
            sm = SIMAN_RE.search(window)
            if not sm:
                continue
            siman_raw = sm.group(1)
            if hebrew_number(siman_raw) is None:
                continue
            tail = window[sm.end():]
            tail = re.split(r'[,;\u2014\u2013-]', tail)[0]
            sf = SEIF_RE.search(tail) or SHORT_SEIF_RE.search(tail)
            seif_raw = sf.group(1) if sf else None
            if seif_raw and hebrew_number(seif_raw) is None:
                seif_raw = None

            canon = CANON_AUTHOR.get(author, author)
            branch = branch_near(line, m.start()) or default_branch
            if author in NO_BRANCH:
                branch = None
            if author in NEEDS_SIMAN_SEIF and canon not in ('שו"ע',):
                head = canon
            else:
                head = canon + (f' {branch}' if branch else '')
            # decimal numerals: the resolver reads פ״ט as 9 (page/פרק), not 89
            siman_n = hebrew_number(siman_raw)
            seif_n = hebrew_number(seif_raw) if seif_raw else None
            addr = str(siman_n) + (':' + str(seif_n) if seif_n else '')
            cand = f'{head} {addr}'
            alts = [cand]
            if author in ('רמ"א', 'הרמ"א'):
                alts.append(f'שו"ע {branch} {addr}')
            yield {
                'file': rel_path, 'line': lineno, 'kind': 'shulchan-arukh',
                'candidates': alts,
                'typed': window[: sm.end() + (sf.end() if sf else 0)].strip(),
            }

        # Rambam
        for m in rambam_start.finditer(line):
            parsed = parse_rambam(clause(m.group(0))[:70])
            if not parsed:
                continue
            book, perek, halacha = parsed
            book = RAMBAM_ALIAS.get(book, book)
            pn = hebrew_number(perek)
            hn = hebrew_number(halacha) if halacha else None
            if pn is None:
                continue
            addr = f'{pn}:{hn}' if hn else str(pn)
            yield {
                'file': rel_path, 'line': lineno, 'kind': 'rambam',
                'candidates': [f'רמב"ם הלכות {book} {addr}'],
                'typed': m.group(0).strip()[:60],
            }

        # Gemara
        for m in gemara_re.finditer(line):
            phrase = re.sub(r'\s+', ' ', m.group(1).strip())
            daf_raw, amud = m.group(2), m.group(3)
            daf_num = hebrew_number(daf_raw)
            if daf_num is None:
                continue
            yield {
                'file': rel_path, 'line': lineno, 'kind': 'gemara',
                'candidates': tractate_candidates(phrase, str(daf_num), amud),
                'typed': m.group(0).strip(),
            }


# --- The resolver client ---------------------------------------------------

class Resolver:
    def __init__(self, mcp_bin: str, corpus: str, personal: str, index: str):
        self.proc = subprocess.Popen(
            [mcp_bin, corpus, personal, index],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, bufsize=1, encoding='utf-8')
        self.next_id = 1
        self._request('initialize', {
            'protocolVersion': '2025-06-18', 'capabilities': {},
            'clientInfo': {'name': 'smicha-verify', 'version': '0'}})
        self.cache: dict[str, dict] = {}

    def _request(self, method: str, params: dict):
        i = self.next_id
        self.next_id += 1
        self.proc.stdin.write(json.dumps(
            {'jsonrpc': '2.0', 'id': i, 'method': method, 'params': params}) + '\n')
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError('girsa-mcp closed its stdout')
        reply = json.loads(line)
        if 'error' in reply:
            raise RuntimeError(reply['error'])
        return reply['result']

    def resolve_one(self, citation: str) -> dict:
        if citation in self.cache:
            return self.cache[citation]
        r = self._request('tools/call', {
            'name': 'resolve', 'arguments': {'citation': citation}})
        sc = r.get('structuredContent')
        if sc is None:
            sc = json.loads(r['content'][0]['text'])
        places = sc.get('places') or []
        if sc.get('settled') and len(places) == 1:
            status = 'settled'
        elif len(places) > 1:
            status = 'ambiguous'
        else:
            status = 'unresolved'
        out = {
            'status': status,
            'candidate': citation,
            'places': [p.get('address', '') + ' [' + p.get('sefer', '') + ']'
                       for p in places[:4]],
            'n': len(places),
            'near_misses': sc.get('near_misses', 0),
        }
        self.cache[citation] = out
        return out

    def resolve(self, candidates: list[str]) -> dict:
        last = None
        for c in candidates:
            r = self.resolve_one(c)
            if r['status'] == 'settled':
                return r
            last = r
        return last

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


# --- Driver ----------------------------------------------------------------

def org_files(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ('.git', 'tools')]
        for name in sorted(filenames):
            if name.endswith('.org') and name != 'index.org':
                yield os.path.relpath(os.path.join(dirpath, name), root)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', required=True)
    ap.add_argument('--personal', required=True)
    ap.add_argument('--index', required=True)
    ap.add_argument('--girsa-mcp', default=os.path.expanduser(
        '~/ink-land/girsa/target/debug/girsa-mcp'))
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))
    ap.add_argument('--tsv', default='')
    ap.add_argument('--json', default='')
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()

    resolver = Resolver(args.girsa_mcp, args.corpus, args.personal, args.index)
    rows = []
    try:
        for rel in org_files(args.root):
            with open(os.path.join(args.root, rel), encoding='utf-8') as f:
                text = f.read()
            for ref in extract_refs(rel, text):
                res = resolver.resolve(ref['candidates'])
                ref.pop('candidates', None)
                ref.update(res)
                rows.append(ref)
                if args.limit and len(rows) >= args.limit:
                    break
            if args.limit and len(rows) >= args.limit:
                break
    finally:
        resolver.close()

    by_kind: dict[str, dict[str, int]] = {}
    by_file: dict[str, dict[str, int]] = {}
    for r in rows:
        k = by_kind.setdefault(r['kind'], {'settled': 0, 'ambiguous': 0, 'unresolved': 0})
        k[r['status']] += 1
        f = by_file.setdefault(r['file'], {'settled': 0, 'ambiguous': 0, 'unresolved': 0})
        f[r['status']] += 1

    total = {s: sum(1 for r in rows if r['status'] == s)
             for s in ('settled', 'ambiguous', 'unresolved')}
    print(f'citations extracted : {len(rows)}')
    for s in ('settled', 'ambiguous', 'unresolved'):
        print(f'  {s:16}: {total[s]}')
    for kind in sorted(by_kind):
        c = by_kind[kind]
        print(f'  {kind:16}: {c["settled"]} / {c["ambiguous"]} / {c["unresolved"]}')

    if args.tsv:
        with open(args.tsv, 'w', encoding='utf-8') as f:
            f.write('file\tline\tkind\tstatus\ttyped\tcandidate\tplaces\n')
            for r in rows:
                f.write('\t'.join([
                    r['file'], str(r['line']), r['kind'], r['status'],
                    r['typed'].replace('\t', ' ').replace('\n', ' '),
                    r['candidate'], ' ; '.join(r['places']),
                ]) + '\n')
        print('tsv:', args.tsv)
    if args.json:
        with open(args.json, 'w', encoding='utf-8') as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        print('json:', args.json)

    return 0 if rows and total['unresolved'] == 0 and total['ambiguous'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
