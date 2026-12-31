#!/usr/bin/env python3
"""Entries of the two boxes, and the proof that every halachah rests on them.

A task directory holds entries.jsonl (ideas) and map.jsonl (one row per halachah).

    torah.py text TASK          the halachos of a task
    torah.py find WORDS...      entries already written, by Hebrew title/text or id
    torah.py show ID...         whole entries
    torah.py check TASK         reject anything unproved; exit 0 only when complete
    torah.py stats              coverage so far
"""
from __future__ import annotations
import glob, json, os, re, sys

HOME = os.environ.get('TORAH_DRAFTS', os.path.expanduser('~/projects/smicha-crew'))
WHAT = ('emunah people relationships property objects acts times places kedushah tumah '
        'measures hachraos repercussions klalim spreading force').split()
DO = ('toward-hashem in-their-times food family ones-word the-land mikdash taharah '
      'between-people beis-din others-mitzvos').split()
ABOUT_DINIM = {'repercussions', 'klalim', 'spreading', 'force', 'hachraos'}
FIELDS = {'id', 'title', 'says', 'from', 'needs', 'mark', 'voice', 'reason', 'wanted'}


def norm(s):
    s = re.sub(r'<[^>]+>|[\u0591-\u05c7]', '', s)
    return ' '.join(re.sub(r'[^\u05d0-\u05ea ]+', ' ', s.replace('־', ' ')).split())


def stem(w):
    """A word without its prefixes, so that ושהצמר and צמר match."""
    return re.sub(r'^[ושהלבכמ]{1,3}(?=..)', '', w)


# Openings that only make sense after the sentence before them. (A mourner is written האבל.)
LEANS = re.compile(r'(?:ו?למה|וכן|ו?במה דברים אמורים|וכשם|ו?לפיכך|ו?מפני ש\S*|ואם|ו?אבל|והוא ש\S*|ו?חוץ מ\S*|ו?כיצד|הואיל|ואף על פי)(?= |$)')


def dropped(part, entries, run=5):
    """Phrases of a basic part that none of its entries carries."""
    have = {stem(w) for e in entries for k in ('title', 'says', 'reason') for w in norm(str(e.get(k, ''))).split()}
    out, cur = [], []
    for w in part.split() + [None]:
        if w is not None and stem(w) not in have: cur.append(w); continue
        if len(cur) >= run: out.append(' '.join(cur))
        cur = []
    return out


def rows(path):
    out = []
    if os.path.exists(path):
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            if line.strip():
                try:
                    r = json.loads(line)
                    if not isinstance(r, dict):
                        raise ValueError('not an object')
                    out.append(r)
                except ValueError as e:
                    out.append({'_bad': f'{path}:{n}: {e}'})
    return out


def everything():
    out = {}
    for p in sorted(glob.glob(f'{HOME}/drafts/*/entries.jsonl')):
        for e in rows(p):
            if isinstance(e.get('id'), str):
                e['_task'] = p.split('/')[-2]
                old = out.get(e['id'])
                if old is None or (old.get('wanted') and not e.get('wanted')):
                    out[e['id']] = e
    return out


def text(task):
    return [l.rstrip('\n').split('\t') for l in open(f'{HOME}/text/{task}.tsv', encoding='utf-8')]


def check(task):
    bad, d = [], f'{HOME}/drafts/{task}'
    segs = dict(text(task))
    mine, every = rows(f'{d}/entries.jsonl'), everything()
    titles = {}
    for e in every.values():
        titles.setdefault((e['id'].split('/')[0], norm(str(e.get('title', '')))), []).append(e['id'])
    known, used, ids = refs(), set(), set()
    for e in mine:
        if '_bad' in e: bad.append(e['_bad']); continue
        i = str(e.get('id', '?')); say = lambda m: bad.append(f'entry {i}: {m}')
        branch = i.split('/')[0]
        if not re.fullmatch(r'[a-z-]+/[a-z0-9-]+', i) or branch not in WHAT + DO: say('id must be branch/name with a known branch')
        if i in ids: say('written twice')
        ids.add(i)
        if set(e) - FIELDS: say(f'unknown fields {sorted(set(e) - FIELDS)}')
        if len(norm(str(e.get('title', '')))) < 2: say('needs a Hebrew title')
        if not 3 <= len(norm(str(e.get('says', ''))).split()) <= 40: say('"says" must be 3 to 40 Hebrew words; a longer one holds several ideas: split it into one entry each')
        lean = LEANS.match(norm(str(e.get('says', ''))))
        if lean: say(f'"says" opens with "{lean[0].strip()}", so it leans on another sentence. Name its subject so that it can be understood alone; if it is only a case or the other side of another entry, drop it and derive that part')
        if not isinstance(e.get('from'), list) or not isinstance(e.get('needs'), list): say('"from" and "needs" must be lists'); continue
        if e.get('voice') not in ('rambam', 'yireh-li', 'yesh-omrim'): say('voice must be rambam, yireh-li or yesh-omrim')
        if branch in DO and e.get('mark') not in ('chiyuv', 'issur', 'praised'): say('a din needs mark chiyuv, issur or praised')
        if branch in WHAT and 'mark' in e: say('a what has no mark')
        if e.get('wanted'):
            if e['from']: say('a wanted entry has an empty "from"')
        elif not e['from']: say('needs "from", or wanted:true if another work states it')
        for r in e['from']:
            if r not in known: say(f'no such halachah {r}')
        owner = every.get(i, {}).get('_task')
        if owner not in (None, task) and not e.get('wanted'): say(f'already written by {owner}; use it, or choose another name if the idea differs')
        same = [x for x in titles.get((branch, norm(str(e.get('title', '')))), []) if x != i]
        if same: say(f'same title as {same}; use that one, or give a title that shows the difference')
        for n in e['needs']:
            if n == i: say('needs itself')
            elif n not in every: say(f'needs unknown entry {n}')
            elif branch in WHAT and branch not in ABOUT_DINIM and n.split('/')[0] in DO: say(f'a what may not be defined by the din {n}')
    seen = {}
    for m in rows(f'{d}/map.jsonl'):
        if '_bad' in m: bad.append(m['_bad']); continue
        ref = m.get('ref'); say = lambda t: bad.append(f'map {ref}: {t}')
        if ref not in segs: say('not in this task'); continue
        if ref in seen: say('mapped twice')
        seen[ref] = 1
        body, at = norm(segs[ref]), 0
        parts = m.get('parts') or []
        if not parts: say('no parts')
        cites = [norm(c) for c in re.findall(r'\(([^)]*)\)', segs[ref])]
        spans = []  # (part number, where it starts, its entries), to look for dropped phrases
        stated = {}  # entry -> the parts of this halachah that state it
        for k, p in enumerate(parts, 1):
            if p.get('status') == 'basic':
                for x in p.get('entries') or []: stated.setdefault(x, set()).add(k)
        for k, p in enumerate(parts, 1):
            s = norm(str(p.get('starts', '')))
            pos = body.find(s, at + (k > 1)) if s else -1
            if pos < 0 or (k == 1 and pos != 0): say(f'part {k}: "starts" must be the exact opening words of the part, in order; part 1 opens the halachah')
            else: at = pos
            es, how, st = p.get('entries') or [], str(p.get('how', '')), p.get('status')
            spans.append((k, at, st, es))
            for x in es:
                if x not in every: say(f'part {k}: unknown entry {x}')
                used.add(x)
            sources = [every[x].get('from') or [] for x in es if x in every]
            if st == 'basic':
                if not any(ref in f for f in sources): say(f'part {k}: basic, but none of its entries has {ref} in "from"')
            elif st == 'derived':
                if not es: say(f'part {k}: derived from nothing')
                for x in es:
                    if x in every and every[x].get('from') == [ref] and not stated.get(x):
                        say(f'part {k}: derived from {x}, which only this halachah states, but no part here states it (basic)')
                if len(how.split()) < 5: say(f'part {k}: "how" must show the steps')
            elif st == 'unresolved':
                if len(how.split()) < 5: say(f'part {k}: "how" must say what is missing')
            else: say(f'part {k}: status must be basic, derived or unresolved')
        for (k, start, st, _), nxt in zip(spans, spans[1:] + [(0, len(body), '', [])]):
            piece = body[start:nxt[1]]
            for words, voice in ((r'יש מי ש(?:הורה|מורה|אומר|אמר|מפרש|מתיר|מוסיף|אינו מדקדק|דקדק)|יש אומרים|יש מורים|יש מפרשים', 'yesh-omrim'), (r'יראה לי', 'yireh-li')):
                if st != 'unresolved' and re.search(words, piece) and not any(
                        every[x].get('voice') == voice for *_, es in spans for x in es if x in every):
                    say(f'part {k}: he brings an opinion here ({re.search(words, piece)[0]}) but no entry has voice {voice}; give that opinion its own entry')
            if st != 'basic': continue
            for c in cites: piece = piece.replace(c, ' ')
            for d_ in dropped(piece, [every[x] for *_, es in spans for x in es if x in every]):
                say(f'part {k}: no entry carries "{d_}"; state it in an entry (its "says" or "reason"), or make it its own part, derived or unresolved')
    miss = [r for r in segs if r not in seen]
    if miss: bad.append(f'{len(miss)} halachos not mapped: {" ".join(miss[:15])}')
    need = {n for e in mine if isinstance(e.get('needs'), list) for n in e['needs']}
    for i in sorted(ids - used - need): bad.append(f'entry {i}: nothing uses it')
    return bad


def refs():
    return {l.split('\t')[0] for p in glob.glob(f'{HOME}/text/*.tsv') for l in open(p, encoding='utf-8')}


def cycles(every):
    state, out = {}, []
    def go(i, path):
        state[i] = 1
        for n in every[i].get('needs') or []:
            if state.get(n) == 1: out.append(path[path.index(n):] + [n] if n in path else [i, n])
            elif n in every and n not in state: go(n, path + [n])
        state[i] = 2
    sys.setrecursionlimit(20000)
    for i in every:
        if i not in state: go(i, [i])
    return out


def main():
    cmd, args = (sys.argv + ['help'])[1], sys.argv[2:]
    if cmd == 'text':
        for r, t in text(args[0]): print(r, t, '', sep='\n')
    elif cmd == 'find':
        # Prefixes are common in Hebrew, so match inside words; best matches first.
        hits = []
        for e in everything().values():
            t = norm(str(e.get('title', '')))
            hay = e['id'] + ' ' + t + ' ' + norm(str(e.get('says', '')))
            n = sum((w in hay) + (w in t or w in e['id']) for w in (norm(a) or a.lower() for a in args))
            if n: hits.append((n, e))
        for n, e in sorted(hits, key=lambda h: -h[0])[:25]:
            print(e['id'], '|', e.get('title'), '|', e.get('says'), '| WANTED' if e.get('wanted') else '')
        if not hits: print('nothing yet')
    elif cmd == 'show':
        every = everything()
        for a in args: print(json.dumps(every.get(a, {'missing': a}), ensure_ascii=False))
    elif cmd == 'check':
        bad = check(args[0]); print('\n'.join(bad[:60]) or 'COMPLETE'); print(len(bad), 'problem(s)')
        return bool(bad)
    elif cmd == 'stats':
        every, c, n = everything(), {}, 0
        for p in glob.glob(f'{HOME}/drafts/*/map.jsonl'):
            for m in rows(p):
                n += 1
                for q in m.get('parts') or []: c[q.get('status')] = c.get(q.get('status'), 0) + 1
        loops = cycles(every)
        print(f'{n}/{len(refs())} halachos mapped; parts {c}; {len(every)} entries, '
              f'{sum(bool(e.get("wanted")) for e in every.values())} still wanted; {len(loops)} loops')
        for l in loops[:10]: print('loop:', ' -> '.join(l))
    else:
        print(__doc__)


if __name__ == '__main__':
    sys.exit(main())
