# A lamdan argument with `YESOD-NEED.md`

Ran the lamdan skill (claude-skills) over the organization proposal. The outputs
are three questions, asked in order, and the verdicts are meant to be pushed back on.

## Before looking — what I would have built for the want

The want: the corpus should stop repeating one rule under twelve simanim. So I
would have built a **concept graph with one entry per sevara**, each entry
carrying its definition, its holders, its applications — and no top-level
"what is / what follows" split at all, because that split is itself a topic-level
idea, and the want is not about topics.

## Lens 1 — is this the right artifact?

**The two halves are right. The 14 categories are Rambam wearing new clothes.**

- The seam (what exists ↔ what follows) names the thing the corpus was missing.
  Keep it.
- But the 14 categories (marriage, time, place, issur, …) are the Rambam's shelf
  re-listed. What *should* exist is **one theory of חלות** — one entry: what it
  means for anything to take effect (an act, a da'at, a time, a place, a measure,
  a condition) — with the 14 as its *objects*, not 14 separate "what makes it
  chal" essays saying the same thing fourteen times.
- The mirror repeats that idea 14 times. That's a duplicate want inside one file:
  "what makes X take effect" is one concept applied to 14 nouns. Put the
  operation in one place; the nouns reference it.

## Lens 2 — is this the right architecture?

Three expensive joints, all in the category list:

1. **Three categories are not statuses and one isn't חלות.**
   - `ציבור` (court, king, witness) is a *mechanism*, not a status a thing can be
     in; it belongs under a general "who decides" rather than mirroring.
   - `הנפש` (middot, teshuva) is a process of the person, not a חלות of the
     person.
   - `אמונה` is "what is" in a different voice — it *is*, it does not *take
     effect* (noted in ha'atros 2, and the lamdan says don't leave it as a note:
     split the heading).
   - `כללי` is the grammar, not a category; it already leaks into both halves.
2. **The grid has an "and" in its cells.** `אישות` and `ממון` both own kiddushin
   (marriage is a kinyan); `הקדש` and `זמן` both own the korban of a day;
   `איסור` and `כללי` both own "אין איסור חל על איסור". One canonical home + a
   link is the rule, but the rule doesn't say *which* home, so every future din
   re-litigates it.
3. **The split doesn't reach the mitzvot.** A positive duty (prayer, tzitzit,
   tzedakah) has no "what is" half in any meaningful sense — the 3.4 alternative
   shows this. 14 × 2 is not a partition of the corpus; it's a partition of the
   statuses, plus a leftover.

## Lens 3 — implementation, only after 1 and 2

- The coverage map is the only instrument that makes this real, and it does not
  exist yet (only the manifest: 15,661 segments). Until each segment has
  `(half, category, entry)` the whole document is prose with a good diagram.
- `yesodos/` has nine entries, all Part II, all איסור. The mirror's Part I is
  empty. Write the one חלות entry before writing the 14 category × 2 files —
  otherwise the duplicate under Lens 1 gets built 14 times.
- `tools/rambam.py` is the right shape; the coverage script is a small extension
  over the same manifest.

## Verdict

- **Lens 1:** keep the seam; kill the 14 copies of "what takes effect" in favour
  of one theory of חלות with the categories as objects. (rewrite)
- **Lens 2:** the category list needs a pass: remove the non-statuses from the
  mirror; state the one-home rule; give mitzvot their own half or admit they are
  a third kind. (wrong-but-keep)
- **Lens 3:** build the coverage map next; everything else is commentary.
