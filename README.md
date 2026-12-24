# סמיכה — Smicha study corpus

A corpus of sugya notes for smicha study: one Org-mode file per topic, built
around the *yesodos* and the *machlokos* rather than around cases. Each dין is
learned at its root — the source, the machloket among the rishonim with each
shittah's סברא, the psak, the nosei kelim, the nafka mina lemaaseh — and the
practical case falls out of that.

**These files are a map, not a pesak.** Marei mekomot were written from memory
and marked `⚠` where the author was not sure; every unflagged reference still
has to be opened before it is relied on. See `index.org`, section
*אזהרה למעשה*.

## Where to start

- **`index.org`** — the map: the method, the marker legend, every file grouped
  by part, a recommended order of study, and the warning above.
- **`tools/verify_citations.py`** — resolves the references in the notes against
  a local Girsa shelf (offline, read-only). See *Checking it* below.
- **`tools/check_corpus.py`** — holds `index.org` and the directory together.
- **`PLAN.md`** — the work queue. **`docs/ORGANIZATION.md`** — how the
  repository is laid out and what it should become.

## Layout

```
<topic>/NN-slug.org     one sugya file, NN in reading order inside the topic
index.org               the map and the method
tools/                  verify_citations.py, check_corpus.py, the old PS script
docs/                   organization, conventions
```

Topics are the 17 directories at the root (`shabbos`, `issur-veheter`,
`choshen-mishpat`, …). A file name is always `<topic>/NN-slug.org`.

## Checking it

```sh
# the map and the directory agree; exit 1 on drift
python3 tools/check_corpus.py

# resolve every reference the notes spell out, against the local shelf
python3 tools/verify_citations.py \
    --corpus ~/ink-land/girsa/corpus \
    --personal ~/ink-land/girsa/personal \
    --index ~/ink-land/girsa/index
```

`verify_citations.py` reports settled / ambiguous / unresolved and writes
`--tsv` or `--json` for a list you can work through. It does not edit the notes:
a reference that resolves to a real page is not yet a note that quotes that page
right.
