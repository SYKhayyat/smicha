# Plan — a yesod corpus that covers all of Mishneh Torah

## The goal

Every halacha in Rambam's Mishneh Torah reachable from a **yesod**: one concept,
one place, its sevara stated once, its applications pointing at it. Not an
index of Rambam's simanim and not a summary of his books — a corpus organized
by the principles the dinim rest on, with a check that says how much of the
Torah is covered and what is still missing.

## What the shelf already has (measured, 2026-12-24)

| | |
|---|---|
| Mishneh Torah on the Girsa shelf | 14 books + the introductions |
| works | 86 (`mishneh-torah/<slug>`, e.g. `sabbath`) |
| segments | **15,661** — each with a permanent id, e.g. `girsa:mishneh-torah/sabbath/1:1#1` |
| commentaries on Mishneh Torah in the shelf | 54 works, including Lechem Mishneh and Radbaz |
| Girsa tools we drive | `resolve`, `read`, `search`, `where_from`, `concordance`, `links`, `trace`, `fork`, `adjacent`, `commentators`, `commentator`, `mitzvot` |

Segments per book: Madda 458 · Ahavah 619 · Zemanim 1609 · Nashim 1185 ·
Kedushah 1206 · Haflaah 809 · Zeraim 1594 · Avodah 1532 · Korbanot 510 ·
Taharah 1808 · Kinyan 985 · Mishpatim 790 · Nezikim 941 · Shoftim 810 ·
Introductions 805.

## What "cover everything" means

Coverage is a number, not a claim. A **coverage map** is one row per segment
id — `yesod id, role` — and the gate fails if any segment has no row.

- A segment is covered either by a **yesod** (the concept it states) or by an
  **application** (a sugya that names the yesod it comes from).
- A yesod is one file in `yesodos/`, an id (`Y-014`), and a name.
- The map is the source of truth for "what covers what"; the prose never claims
  coverage on its own.

This also gives the missing measure for the existing corpus: 9 yesodot so far
out of however many the whole Mishneh Torah needs — the number will be honest.

## How a yesod is found, and how we use Girsa for it

The corpus is not written from memory. Every claim comes from the shelf, and
the shelf answers back.

1. **Enumerate.** `corpus/works/mishneh-torah/*/work.json` + `segments.jsonl`
   give the 14 books, 86 works, 15,661 segments and their canonical addresses.
   Nothing about Rambam's structure is typed by hand.
2. **Candidate principles.** Search the Mishneh Torah text for the words the
   Rambam states a rule with — יסוד (72 hits), כלל (882), לעולם (554), עיקר
   (4), after stripping nikud. These are *candidates*, not yesodot; each is
   read in its halacha before it earns an entry. A principle that only names
   one din is a din, and one that recurs is a yesod.
3. **Where it recurs.** `concordance` / `where_from` on the concept's own
   phrase, and `links` / `trace` on a segment, show the other halachot and
   seforim that say the same thing. That is the "around" ring drawn from the
   shelf, not from memory.
4. **Who says what.** `commentators` / `commentator` name the mefarshim on a
   base text (Lechem Mishneh, Radbaz, …); the machlokos in a yesod cite a
   person and a segment, not "יש אומרים".
5. **Permanent addresses only.** Every citation in a yesod is a Girsa segment
   id (or a ref the resolver settles), so the text can be opened and
   `trace`-ed; `verify_citations.py` stays the gate.

## The build, in rings

### Ring 0 — inventory (now)

- `tools/rambam.py`: read the shelf and print the books/works/segment counts;
  write the manifest that the coverage map is keyed by. Read-only.
- Nothing in the corpus changes until this exists.

### Ring 1 — one book end-to-end: Sefer Madda

458 segments, 5 works (Yesodei HaTorah, Deot, Talmud Torah, Avodah Zarah,
Teshuvah). Small enough to finish, and dense enough that a yesod has to be
real. Deliverable: every segment of Madda has a coverage row, and the gate
prints `Madda 458/458`. This is the template the other 13 books copy.

### Ring 2 — the kashrut books, which the existing 9 yesodot should already reach

Sefer Kedushah (1,206) — forbidden foods, shechita, vows — is the ground the
nine yesodot already stand on (`chashuv`, `safek`, `bitul`, `taam keikar`,
`chanan`, …). Deliverable: map Kedushah onto the nine, see exactly where they
run out, and write the missing yesodot (e.g. `דבר המעמיד`, `נטל"פ`, `חזקה`,
`ביטול ברוב`, …). This is the test of whether the concept layer was worth
building.

### Ring 3 — the remaining books, one at a time

In the Rambam's own order: Zemanim, Nashim, Haflaah, Zeraim, Avodah,
Korbanot, Taharah, Kinyan, Mishpatim, Nezikim, Shoftim, plus Ahavah.
Each book is a commit that moves the coverage number and names its new
yesodot. No book is declared done without its gate at 100%.

### Ring 4 — the other poskim

A yesod does not stop at the Rambam. For each of its dinim, the Shulchan Arukh
(and the nosei kelim the shelf carries) is where Ashkenaz and Sefarad split;
the nohar of a yesod is `הרמב"ם` with a segment and `מרן/הרמ"א` with a siman —
both from the shelf.

### Ring 5 — the links last

`עיין` edges: yesod → yesod (this principle depends on that one), application →
yesod (this din is an instance), yesod → its sources and its nafka mina.
Written last so nothing points at a concept that later moves.

## What to do first

1. Write `tools/rambam.py` and produce the manifest (Ring 0).
2. Take Sefer Madda and the first three yesodot of it (Ring 1), commit, check
   the coverage gate.
3. Bring the nine existing yesodot against Kedushah (Ring 2) and list what is
   missing — that list becomes the next queue.

## Questions for the rav

- Do we follow the Rambam's own 14 books as the ring order, or the corpus's
  study order (which starts with sanhedrin/issur and reaches Rambam's order
  only later)?
- In a yesod, when the Rambam and the Shulchan Arukh differ, is the Rambam's
  din the yesod's spine and the SA a heading under it (my reading), or do they
  stand side by side?
- For the mesechtos of Rambam that the Shulchan Arukh has no counterpart to
  (Korbanot, Taharah), the yesod is the only place the din is stated — are
  those the same kind of entry, or a separate kind?
