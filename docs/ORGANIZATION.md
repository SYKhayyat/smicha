# Organization — how the corpus is laid out, and how it should be

Written after the citation pass over the local Girsa shelf (2026-12-24), with
the numbers it produced. This is the plan; the checkboxes say what is done.

## What holds now, and is worth keeping

- **103 sugya files, 17 topic directories, 15,195 lines.** Every file matches
  `<topic>/NN-slug.org`; there are no name outliers.
- **The sugya shape is the strongest thing here.** Each dין is argued from
  source → machloket → psak → nosei kelim → nafka mina lemaaseh, with Ashkenaz
  and Sefarad split where they differ. That is the reason the corpus is worth
  organizing at all.
- **The map is complete**: all 103 files are linked from `index.org`, and no
  link points at a file that is not there. That was true before any editing.
- 88 of 103 files open with a `מקורות:` line; 62 carry a `סדר הבירור`.

## What is not coherent yet

1. **`index.org` is four documents on one page**: the method (marker legend,
   Ashkenaz/Sefarad rules), the map (parts and files), the study order
   (`סדר לימוד מומלץ`), the warning (`אזהרה למעשה`), and a work plan
   (`חלק ק — מפתח עבודה`). A map that is also a work queue can disagree with
   itself, and the reader cannot tell which half they are reading.
2. **The map had drifted from the directory**: four קדשים/טהרות files were
   listed under `חלק יא — זרעים`; part letters run ח → י (no ט); one line
   carried `חדש` twice; seven files were linked twice because the work plan
   links whole files again.
3. **Nothing tells a newcomer what this is** before a 250-line Hebrew map. No
   README; the glyphs (`⚠` `‡` `⟐` `✓`) are explained only inside `index.org`.
4. **`⚠` means two different things.** The verifier found 684 flagged lines,
   of which only 42 name a reference. On those 42, `⚠` means "I am not sure
   this mareh makom is right"; on the other 642 it means "I am not sure this
   halachic claim is right". One glyph for both makes the flagged corpus look
   more checkable than it is.
5. **No machine-readable metadata.** A file's branch (או"ח / יו"ד / חו"מ…)
   and its simanim exist only in prose in the `מקורות:` line — which is why
   `verify_citations.py` has to infer the branch from the directory.
6. **The numbering skip.** Part letters go ח → י. Either a typo or a
   superstition; either way the map should say, or the numbers should be
   consecutive.

## The plan

Ordered by what costs least to do and buys most reading clarity.

- [x] **Fix the map's facts.** Move the four misplaced קדשים/טהרות links into
      `חלק יב`, collapse the doubled `חדש`. Done (`index.org`).
- [x] **Add a README** that stands before the map: what this is, where to
      start, and the warning. Done (`README.md`).
- [x] **Add `tools/check_corpus.py`** to hold the map and the directory
      together: name convention, links resolve, every file has a line.
      Done; run it before every commit.
- [ ] **One document, one job.** Move `חלק ק — מפתח עבודה` out of `index.org`
      (it is a work queue; `PLAN.md` already exists) and leave the map a map.
      Keep the method and the warning at the top of `index.org` where a
      reader meets them first.
- [ ] **Two glyphs for two uncertainties.** Keep `⚠` for a reference not
      checked, and give an unchecked halachic claim its own mark (or no mark
      at all — an unmarked claim is not a claim of certainty). Then the
      count of `⚠` is again a count of references to resolve.
- [ ] **A header line per file, in the file.** One `#+` keyword line (or a
      property drawer) carrying part, branch, and siman range. This is what
      lets `index.org` be generated and the branch stop being guessed from
      the directory name.
- [ ] **Generate `index.org` from the files.** The titles and ordering live
      in the files; the map is a build product. `check_corpus.py` already
      names the invariant this would enforce.
- [ ] **Keep the study order as the spine.** `סדר לימוד מומלץ` is the one
      thing in the map that a learner actually follows. Making it the main
      reading path (of which the parts are the shelf behind it) turns the
      index from an inventory into a route.

Not scheduled: rewriting the corpus into a different file format, or moving
notes into Girsa's personal layer. This is a book, not a shelf.

## The dream

A person opens the repository and in one screen knows: what it is, where to
begin, and what *not* to trust yet. The route through the material is the map
itself; every file says its own branch and simanim so no tool has to guess;
the map is generated, so it cannot lie; and the only mark on a line says one
specific thing. Nothing in the repository is written twice, which is the same
rule Girsa is built on — one place for a fact, everything else pointing at it.

## Shortcuts taken that would be costly to reverse

None. The edits landed in git; any of them can be reverted one commit at a
time.
