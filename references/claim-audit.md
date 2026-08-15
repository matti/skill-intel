# Claim audit: the stage where someone else checks the prose

## Why this stage exists

Source verification happens BEFORE the chapters are written, and it verifies sources. Nothing
in this pipeline used to check the CHAPTER: the sentence that was actually written, against
the quote that was actually stored. That gap is where a dossier rots, and it rots silently,
because every individual piece passes its own check:

- The quote really is on the page, so the gate says PASS. The quote is `"Standard"` and the
  sentence states four prices. Nothing was fabricated and nothing was verified.
- One citation sits at the end of one sentence, and the three sentences after it - with a
  competitor's margin, an operating profit, a bankruptcy date - ride along uncited.
- A quote gets shortened until the gate stops complaining about line breaks, and the
  shortened fragment no longer contains the figure it was cited for.
- A figure is derived in the prose ("3,3-kertainen alan keskiarvoon") and reads exactly like
  a measured one two paragraphs later.

The author cannot catch this. Not because the author is careless, but because the author
already believes the sentence; re-reading it retrieves the belief, not the evidence. The fix
is structural: **a different agent, which did not write the chapter, audits it claim by
claim, and the gate refuses to open without that audit.**

## The stage

After chapters exist and sources are locked, before the gate and before rendering.

- One auditor agent PER CHAPTER, in parallel. A different model family than the one that
  wrote the chapter whenever a second family is available.
- The auditor gets: the chapter file, `bibliography.md`, and read access to the primary
  documents and the corpus. It does NOT get the author's notes, the run findings, or the
  other chapters' audits.
- The auditor NEVER edits the chapter. It writes a verdict list. The author fixes. This
  separation is the whole point: an agent that can edit will edit instead of reporting.
- Output: `audit/<chapter-filename>.md`, one block per claim.

```
- claim: Konepaikka maksoi Summer 2025:ssa 99,50 - 149,50 euroa
  cite: a3-lippuhinnat-s25
  verdict: quote-does-not-support
  evidence: quote is "Standard" - carries no price at all
```

Verdicts:

| verdict | meaning |
|---|---|
| `supported` | the cited quote carries this exact claim |
| `uncited` | claim carries a figure, name or date and has no citation |
| `quote-does-not-support` | the citation exists, the quote does not contain the claim |
| `contradicts-source` | the primary document says something else |
| `derived-unmarked` | computed from other figures but reads as measured |
| `dropped` | the author removed or weakened the claim instead of sourcing it |

`supported` and `dropped` are the only verdicts the gate accepts. Everything else is a work
item, and the loop is: auditor reports, author fixes, auditor RE-audits. The gate compares
timestamps, so an audit older than its chapter counts as no audit at all.

## What the auditor is told

Paste-ready. Fill the two paths.

```
You are auditing ONE chapter of a report you did not write. You are not its editor and you
are not its defender: assume every claim is wrong until its cited quote proves otherwise.

Chapter: <path>          Bibliography: <path>

Enumerate EVERY claim in the chapter that carries a figure, a proper name, a date or a
causal assertion. Include claims inside tables and inside bolded summary sentences - those
are the ones that get quoted onward. For each, resolve the citation in the bibliography and
judge ONLY this: does the stored quote contain the claim?

Rules that decide the verdict:
- A citation covers the sentence it sits in. The next sentence needs its own.
- If the sentence states a number, that number must appear in the quote. A quote that names
  the topic but not the figure is quote-does-not-support, not supported.
- A figure computed from other figures is derived-unmarked unless the chapter says so in
  words next to it.
- A claim about a third party (a competitor, a supplier, a venue) needs a source about that
  party. An aggregate source does not cover a named entity's own number.
- Open the primary document when the quote is ambiguous or when the claim is load-bearing.
  Report contradicts-source only from the document itself, never from memory.
- Never repair a claim, never rewrite the chapter, never raise a confidence tag.

Write audit/<chapter-filename>.md as blocks of exactly:
- claim: <the sentence or figure, verbatim enough to find>
  cite: <cite-id or NONE>
  verdict: supported | uncited | quote-does-not-support | contradicts-source | derived-unmarked
  evidence: <the quote, or what the document actually says>

Be exhaustive. A chapter with no findings is a suspicious audit, not a clean one: say what
you checked and why nothing failed.
```

## Sizing

One auditor per chapter, always. This is the cheapest stage in the pipeline relative to what
it prevents: a wrong figure in a report that says "verified" on every page costs more than
every collection run put together. Small dossier, one chapter, one auditor - the check does
not scale down to zero.

## What the gate checks, and what it cannot

`scripts/verify.py` mechanically catches the narrow case: a cited sentence whose figure does
not appear anywhere in the quote (`VAITE`). That is a floor, not the audit. It cannot see an
uncited sentence riding on its neighbour, a quote that carries the number but means something
else, or a source about the wrong entity. That is what the auditor is for, and why its output
is a gate precondition rather than a nice-to-have.
