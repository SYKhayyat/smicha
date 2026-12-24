# Retro — how this corpus was reorganized (2026-12-24)

Written after the first day: from the citation verifier to the
Mishneh-Torah-wide yesod map.

## What was asked, in the order it was asked

1. A learning guide in the shape of `smicha`, improved.
2. Then: verification of the corpus's references.
3. Then: "organization" — which turned out to mean the *inside* of the corpus:
   things that are conceptually one should be one place, the way the Shulchan
   Arukh does not do it.
4. Then: a yesod layer; then: use Girsa, and cover all of Rambam.
5. Finally: list every work of Mishneh Torah and place it in the yesodot.

## What went well

- **The shelf answered.** 162 references extracted, 157 settled, in 1.5 s and
  offline; a real resolver bug found (`פ"ט` read as 9) and filed
  (`sefer-crates#5`) with a repro and a proposed test.
- **The numbers were measured, not asserted.** 684 `⚠` lines, of which only 42
  name a reference; 103 files, 110 links, 103 targets; 86 works / 15,661
  segments of Mishneh Torah; per-book segment counts. Each number had a script
  behind it (`verify_citations.py`, `check_corpus.py`, `rambam.py`).
- **Gates instead of prose**: the corpus check fails on drift; the coverage
  map idea gives the same for "what does not have a yesod yet".
- **Small commits, pushed every time.** Every step reversible.

## What went wrong — and what I'd change

### 1. I read "organization" as software organization

When the word came up, I produced a README, an index cleanup and a plan about
file layout. The real ask was conceptual: a din is scattered across simanim
and should live under its principle. The software sides (index, links,
checks) are scaffolding for that, not the thing.

**Change:** when a word like "organization" could mean the repository or the
subject, ask which before building — and in a corpus like this, assume the
subject first.

### 2. I built around Girsa before using it

The first verifier, the reorganization, and the first nine yesodot ran on the
files. The shelf was opened late. Its vocabulary (יסוד 72, כלל 882, לעולם
554), its 54 Rambam commentaries and its permanent segment ids are the
authority; the corpus should be a view over the shelf, not a parallel text.

**Change:** every yesod starts with a Girsa query, not a paragraph. The shelf
is the source of the candidate list, the wording of the sevara, the names of
the mefarshim, and the citation.

### 3. My `Rambam → yesodot` map is still one-concept-per-work

86 works got 86 (or so) yesod names — close to a table of contents with
"יסוד" in front of each row. That is the Shulchan Arukh's own shape, moved one
level up. A yesod is a principle that *recurs*: "דבר חשוב אינו בטל" governs
twelve places; "אין איסור חל על איסור" governs many more. The cross-cutting
entries must be found at the level of the concept, and a work is an
application under them; not the other way round.

**Change:** before accepting the map, mark which entries are true yesodot
(they recur across works) and which are just section headers. Aim for far
fewer yesodot than works.

### 4. The `yesodos/` directory is still half a topic directory

Nine files, all from issur-veheter. The moves were real progress but they were
still "files renamed", with links fixed by script. That is fine as a first
ring, and it is not the concept layer itself yet.

### 5. Two small defects kept, to fix next

- `verify_citations.py` now defaults a file under `yesodos/` to the או"ח branch
  (the branch table has no entry for `yesodos`), so `סי' ק"י` in a yesod file
  resolves against Orach Chayim. It should read the branch from the line's
  context and only fall back to the directory for topics.
- The map had one non-Hebrew word from a slip of the keyboard; corrected.

## What the process should be from here (the loop)

1. **Inventory** from the shelf (`rambam.py`): books, works, segments.
2. **Candidates** from the shelf's own principle words (`search`, `concordance`)
   and from `where_from` / `trace` — not from memory.
3. **Yesod** written with: name, sevara, definitions, machlokot with named
   people and segment ids, Rambam's din with a segment id, other poskim from
   the shelf, nafka mina — and the list of segments it covers.
4. **Coverage gate**: every segment maps to a yesod or an application that
   names one. Number moves only when a segment moves.
5. **Names** from `commentators` / `commentator`; who argues with whom.
6. **Links last.**

## Open, waiting on the rav

- Order: Rambam's 14 books, or the corpus's study order.
- Rambam as spine with Shulchan Arukh under it, or side by side.
- Are Korbanot/Taharah (no SA counterpart) the same kind of entry?
- Which of the 86 proposed yesodot are true cross-cutting principles, and which
  are only headings.
