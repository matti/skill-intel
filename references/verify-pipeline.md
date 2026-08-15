# The pipeline, repo layout, and steering docs

## Repo layout

One directory per producer/track, shared working tree on a single `main` branch:

```
<repo>/
  claude/
    opus/            # any pre-existing corpus from an earlier model
    fable/           # imported prior work (git subtree keeps history)
    runs/            # new Claude subagent runs: run-NN-slug/
  agy/               # Antigravity (Gemini) runs: run-NN-slug/
  codex/             # Codex (GPT) runs: run-NN-slug/
  synthesis/         # phase 2 output: one file per chapter + CONFLICTS.md + QA-REPORT.md
  final/             # phase 4: chapter markdown + bibliography + converter + HTML
  docs/              # RUNBOOK.md, OSINT-SOURCES.md, OSINT-IDEAS.md
  TOC.md  RUNS.md  CLAUDE.md  README.md
```

Each run directory holds: `PROMPT.md` (the task, for provenance), `FINDINGS.md`,
`SOURCES.md`, and the raw run log. Prefer directories-in-main over branches-per-producer:
phase 2 dedup needs every source in one working tree.

Importing a prior repo with history: `git subtree add --prefix=claude/fable <path> main`.

## Phase 1 - raw material

- Decompose the report into single-topic runs. Map each to a TOC section.
- Assign tracks by fit: registry/database precision -> codex; broad multi-source sweep
  -> agy; visual/boolean/Wayback/transcript work and the hardest reasoning -> claude.
- Deliberately DOUBLE-run the 3-5 highest-value topics on a second track as cross-checks.
  The cross-check prompt is written blind and forbidden from reading the primary's dir.
- Launch each run under its own supervising subagent that: writes the prompt, starts the
  tool in the background, waits, verifies the output landed, spot-checks a few URLs,
  updates `RUNS.md`, commits, and reports top findings + a quality read.
- Pilot first (one per track), measure, then scale. Scale to whatever the user asked for;
  "be comprehensive" -> also split partial TOC subsections into their own runs.

## Phase 2 - synthesis / dedup

- A synthesis architect writes `synthesis/PLAN.md`: per-chapter source map, expected
  overlaps, dedup rules, parallelization plan, and the known CONFLICT list.
- One writer agent per chapter, in parallel (different files, trivial rebases). Rules:
  - Dedup overlapping claims to ONE canonical statement.
  - Every statement keeps a ref: `[source: path#section | url]`.
  - Disagreements become `CONFLICT:` blocks with each side + its source + a "lean"; never
    resolve silently.
  - A fact/story gets ONE home chapter; other chapters cross-reference it.
  - Fresher run beats legacy corpus on facts; legacy keeps its value for analysis.
  - Preserve negative results as "Not found" blocks. Do not raise confidence tags.
  - No new research, no URL verification (that is phase 3), no style polish (phase 4).
- A QA agent then aggregates all CONFLICT blocks into `synthesis/CONFLICTS.md` (each with
  a phase-3 resolution instruction), checks TOC coverage, lints citation format and
  dashes, checks cross-chapter dedup, and writes `synthesis/QA-REPORT.md` with a
  per-chapter ready-for-phase-3 verdict.

## Phase 3 - verification

- Resolve every CONFLICT from the primary document named in `CONFLICTS.md`.
- Re-resolve every noisy-track URL (see `verify-tracks.md`: agy quotes/URLs are not trusted until
  re-checked). Replace domain-root URLs with deep links; confirm each quote appears on the
  page verbatim.
- **Promote every run-file ref to a real citation.** Phase 2 refs point into `claude/`,
  `codex/`, `agy/` because that is where the claim was written down; a citation must point at
  the DOCUMENT instead. Open the run's `SOURCES.md`, take the primary url, confirm the quote
  on the page. A claim whose underlying source cannot be recovered is dropped, not shipped
  citing the run that made it. The gate treats a url inside a run directory as a structural
  error.
- Strip internal provenance from the bibliography (`source-run`, track, model, wave). It is
  rendered to the reader; keep it in `RUNS.md`.
- Read the chapters once for production narration - runs, tracks, models, quotas, tool
  failures, the gate - and delete it. Rewrite agent-vs-agent conflicts as source-vs-source or
  remove them.
- Lock the citation set: produce `final/` chapter files plus a shared bibliography where
  each citation id maps to {url, quote, access date, confidence}.

## Phase 3.5 - claim audit (never merged into phase 3)

- One auditor agent per chapter, different model family than the author, reading the chapter
  and the bibliography but not the run material. Full contract and prompt in
  `references/claim-audit.md`.
- The auditor reports; the author fixes; the auditor re-audits. Auditors never edit chapters.
- `audit/<chapter>.md` must be newer than the chapter and carry no unresolved verdict, or the
  gate refuses to open.
- This is separate from phase 3 on purpose: phase 3 verifies SOURCES, phase 3.5 verifies the
  SENTENCES that cite them. Passing the first says nothing about the second.

## Phase 4 - printable HTML

- Report is AUTHORED IN MARKDOWN, one file per chapter, plus the bibliography.
- The converter is a small script: concatenate chapter files in order, render markdown,
  add print CSS, and turn each citation marker into a hover-preview that pulls the entry
  from the bibliography (so the reader never has to jump to a reference list). Inline
  everything; the HTML must be self-contained and printable.
- Re-runnable: any markdown edit + re-run of the converter reproduces the HTML.

## Steering docs

- `TOC.md`: living outline. Each subsection tagged `[coverage: strong|partial|thin|none]`
  with a source pointer. A prioritized "Research gaps" list split into (a) web-fillable and
  (b) on-site/human-only. Update coverage as runs land; mark resolved gaps with the run id.
- `RUNS.md`: the manifest. Table + per-run brief + quality flags (e.g. "do not cite",
  "superseded by run-NN", "URLs unresolved"). Carry flags forward into synthesis.
- `docs/RUNBOOK.md`: the operational contract new supervisors read before launching.
