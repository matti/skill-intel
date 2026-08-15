---
name: skill-intel
description: >-
  Produce source-verified intelligence on a single target and make it trustworthy. RECON is
  the digging craft: lateral source angles, a confidence model, and a dossier template.
  VERIFY is the systematic correction pipeline: independent multi-model collection, dedup,
  conflict surfacing, source re-resolution, and claim auditing. Use for OSINT target profiles,
  build-vs-buy or supplier mapping, ownership and IP tracing, deep sourced research, cited
  reports, or cross-model verification. Every assignment runs both phases; use RECON to find
  facts and VERIFY to establish that the findings can be trusted. Every claim carries a deep
  source URL, an exact supporting quote, and a confidence tag; negative results count as
  findings.
---

# skill-intel: source-verified intelligence production

Two phases of one job: GET the facts, then make them TRUSTWORTHY. Every claim carries a deep
source URL, an exact supporting quote, and a confidence tag. Absence of evidence is itself a
finding.

## One assignment, one pipeline

There is ONE way to run this skill, and the user never has to ask for quality. Every intel
assignment runs the whole thing, in order, whether or not the user mentions verification:

1. **Scope.** Restate the target and the questions the dossier must answer. If the user gave
   only a target, write the questions yourself and say what you chose.
2. **Recon, in parallel.** Fan out several collection angles at once, each blind to the
   others, using the best available model per agent. Never a single search, never one agent.
3. **Cross-model verification of everything load-bearing.** Any claim the conclusion rests on
   gets re-resolved from the primary document by a DIFFERENT model family than the one that
   found it. `codex` and `agy` are for this; do not use them as an optional extra.
4. **Conflict log.** Disagreements are recorded with both sides and a resolution route. Never
   reconciled silently, never averaged.
5. **Claim audit.** Every finished chapter is audited claim by claim by an agent that did NOT
   write it, against the stored quotes and the primary documents. See
   `references/claim-audit.md`. The author fixes, the auditor re-audits.
6. **The gate.** `scripts/verify.py` fetches every source and checks that every quote is
   really on the page. The dossier is NOT deliverable until it exits clean.
7. **Render.** Hand off to `skill-gutenberg`.

Steps 3, 5 and 6 are the ones a hurried model skips. They are not optional and not conditional
on the size of the job. A small target gets fewer agents, not fewer checks.

Step 5 is the one that was missing for a long time, and its absence is not visible from
inside: source verification proves the quote is on the page, and says nothing about whether
the SENTENCE that cites it is carried by it. Nobody but a fresh agent finds that.

## Maximum intelligence, maximum parallelism

- Use the BEST model available for every subagent. Tokens are cheap; a wrong dossier is not.
  Never downgrade a subagent to save budget unless the user asked for that.
- Run collection angles CONCURRENTLY, not in sequence. Independence is the point: an angle
  that can see another angle's findings is not a second opinion.
- Stay responsive in the main loop. Delegate the heavy reading; keep coordination, the
  load-bearing verification you do yourself, and the writing.

Read this file, then pull only the reference you need:

**RECON**
- `references/recon-playbook.md` - the source angles, per angle: what question it answers,
  the tool/database, an example, and when to reach for it. THE core of this phase: these are
  the angles that broke gaps when direct search returned nothing.
- `references/recon-method.md` - confidence models, why negative results matter, the
  image/approval-number technique, working around search-engine friction, the
  web-vs-on-site boundary, and the ethical limit to public professional data.
- `references/dossier-template.md` - a ready dossier skeleton plus a worked example claim
  with its citation.

**VERIFY**
- `references/claim-audit.md` - the independent per-chapter claim audit: why the author cannot
  do it, the auditor's prompt, the verdicts, and what the gate checks. Read it before writing
  any chapter, so the chapters are written to survive it.
- `references/verify-pipeline.md` - the 4 phases end to end, repo layout, steering docs.
- `references/verify-prompts.md` - the prompt quality contract every run must carry, plus
  ready-to-paste run templates for each track.
- `references/verify-tracks.md` - the model tracks, how to invoke each non-interactively,
  their measured quality profiles, and cross-check rules.
- `references/verify-coordination.md` - git discipline on a shared working tree, waking
  supervisors, handling API stalls, web-session isolation, conflict handling.

## Phase RECON: the digging craft

You are building a DOSSIER on one target: a verified, primary-sourced profile that answers
"what is this, what does it really own vs buy, who supplies it, what is coming, and what can
only be learned in person".

### What a dossier is for

Not a search summary. A dossier answers a decision-maker's real questions with proof:

- **Capability map**: what the target genuinely OWNS (designs, controls, holds the keys to)
  versus what it BUYS. This is usually the crux and the hardest thing to source.
- **Supplier / IP map**: who provides each subsystem, with a confidence tag per link, and an
  explicit list of what could NOT be attributed.
- **Corporate / financial reality**: ownership, control, money, from primary filings - often
  at odds with the press-release version.
- **Forward signals**: trademarks, patents, grants, job ads, that reveal unannounced plans.
- **Open questions**: split into (a) still web-fillable and (b) on-site / human-only. Naming
  what only a site visit can settle is a deliverable, not a failure.

### Workflow

1. **Scope.** Write the target and the specific questions the dossier must answer. Rank them;
   the capability/supplier crux usually drives everything.
2. **Multi-angle collection.** Do NOT rely on one search. Run several angles in parallel from
   `recon-playbook.md`, each blind to the others. When one angle stalls (auth walls, 429s,
   nothing indexed), switch angle rather than grinding - the lateral angles (transcripts,
   approval numbers, statutory notes, grants) are what actually break gaps.
3. **Cross-verify.** A claim is strong when two independent source TYPES agree (a filing plus
   a press release, a photo marking plus a registry). Disagreements are recorded as conflicts
   with a resolution route, never silently reconciled. Re-resolve every weak URL to a deep
   link with the exact quote on the page.
4. **Confidence-tagged dossier.** Assemble per the template. Tag every claim
   (confirmed / probable / speculative). Never raise a tag on your own authority. Keep the
   negative results - they carry as much signal as the positives.

## Phase VERIFY: systematic correction

You are the COORDINATOR. Your job is to stay clean and responsive while many subagents do the
heavy work. You delegate, wake stalled supervisors, resolve cross-agent conflicts, make wave
decisions, and relay only what matters to the user. You do NOT run research yourself in the
main loop.

### The core idea

Produce a huge amount of research as markdown, from SEVERAL model families in parallel, with
DELIBERATE overlap so findings cross-check. Then dedup, verify, and render. The overlap is not
waste: two independent tracks reaching the same primary source is your confidence signal; two
disagreeing is a CONFLICT you surface rather than silently resolve.

### The 4 phases (never skip or merge)

1. **Raw material.** Fan out many single-topic runs across tracks into `claude/`, `codex/`,
   `agy/` (one dir per run: `PROMPT.md`, `FINDINGS.md`, `SOURCES.md`). Deliberately cross-check
   the highest-value topics on a second track.
2. **Synthesis / dedup.** One markdown file PER CHAPTER (never a monolith). Merge overlapping
   claims to one canonical statement carrying its source ref; record disagreements as
   `CONFLICT:` blocks, do not resolve them here.
3. **Verification.** Re-resolve every source, resolve every CONFLICT from the primary document,
   lock citations. This is where noisy-track URLs get re-checked.
4. **Printable HTML.** Author stays in markdown; HTML is a PURE mechanical conversion. Never
   hand-write the report as HTML. This is where `skill-gutenberg` takes over.

### Steering docs at repo root (keep alive)

- `TOC.md` - the report outline with a coverage map (`strong|partial|thin|none`) and a
  prioritized gap list. Update as material lands; it steers which runs to launch.
- `RUNS.md` - the run manifest: one row per run (id, track, topic, TOC section, status,
  priority) plus a short brief and any quality flags.
- `docs/RUNBOOK.md` - the operational contract: directory convention, per-track command
  templates, prompt quality rules, git discipline. Authoritative for launching runs.
- `CLAUDE.md` - terse bullet list of hard constraints pointing into the above.

### First moves on any new research program

1. Inventory existing material and tool availability (which model CLIs are installed and
   logged in). Ask the user the few decisions that actually branch the work: directory vs
   branch layout, how aggressively to scale, report language, whether to run new material on
   all tracks or only some.
2. Restructure the repo per `references/verify-pipeline.md`; write `TOC.md`, `RUNS.md`,
   `docs/RUNBOOK.md`, `CLAUDE.md`.
3. Pilot ONE run per available track before scaling, to shake out the pipeline and measure
   output quality. Then scale to the full wave.
4. Keep a running OSINT source/idea catalogue (`docs/OSINT-SOURCES.md`, `docs/OSINT-IDEAS.md`)
   and let it seed later waves. Non-obvious source angles (YouTube transcript mining via
   yt-dlp, E-mark/approval-number resolution, statutory related-party notes, grant databases)
   tend to break gaps that direct search cannot.

## Shipping: gutenberg is a one-way street

`skill-gutenberg` is a separate skill on purpose. RECON and VERIFY ITERATE with each other:
digging raises new doubts, verification sends you back to dig. Rendering does not iterate. It
happens once, at the end, and there is no path back from it: the markdown chapters plus
`bibliography.md` are the source of truth and the HTML is a generated artifact you never
hand-edit. Keeping the press outside this skill also keeps it usable for reports that are not
intelligence at all: an audit, a briefing, any citation-backed document.

Hand off when the content is final: markdown chapters plus a bibliography built from the
dossier's claims, typeset into one printable HTML file with two-way hover citations. Its build
script mechanically flags cite ids with no bibliography entry and entries never cited, so treat
every warning it prints as a work item.

## Do not stop early: the standing self-check

A model in the middle of a job always wants to wrap up. That instinct is the single biggest
quality risk in this skill, larger than any one missing source, because it arrives disguised as
a reasonable judgement that there is nothing left to find. The stopping decision is therefore
NOT left to in-the-moment judgement. Before the first collection agent goes out, start a
recurring self-check:

```
/loop 10m Intel assignment in progress. Answer these five, briefly, then act on the biggest
gap before continuing: (1) Am I still answering the question the user actually asked, or have
I drifted to what was easy to find? (2) Which expected dimension of this target is still
uncovered? (3) Which source angle in references/recon-playbook.md have I not tried yet?
(4) Which claim am I treating as established that no primary source actually supports?
(5) Is anything I have found still only in my context and not written to disk?
```

Rules for answering it:

- "Nothing left to find" is not an acceptable answer unless TWO consecutive checks found
  nothing new AND a novel modality was tried between them. Text search running out is not the
  record running dry: new video uploads, long-form podcasts, official IP figures, app-store
  listings and trade press keep yielding after saturation has been called.
- Never answer the loop with a status report. Answer it with the next action, then take it.
- Stop the loop explicitly when the gate is clean and the report is rendered, not before.

## Persist as you go, so rendering is always one command away

Nothing lives only in the model's context. The report directory is created in the first minute
of the assignment and every finding lands in it as it is confirmed, in the format
`skill-gutenberg` already reads. A run that dies mid-way must lose nothing, and the user must
be able to render whatever exists at any moment without a synthesis step first.

The PROJECT ROOT is a git repository, and the working directory lives inside it as an ordinary
folder. Never run `git init` inside the working directory itself: a repo nested in a repo is
invisible to the outer one, so the project root reports that nothing is committed while the
work sits in a repo nobody is looking at. If the project root is not yet a repo, initialise it
THERE. The gate refuses to run on a nested repo.

The working directory is under git from the first minute. This is not a preference:
`scripts/verify.py` refuses to run without it, because detecting a raised confidence tag needs
history to compare against, and `git restore` is the only rollback this workflow has. Commit
after every wave, so a crashed run loses nothing and every agent's contribution is visible as
a diff.

```
intel/                     the working directory, created in the first minute AND git init'd
  report.toml              title, subtitle, lang, output, expected-chapters
  00-*.md .. NN-*.md       one markdown file per chapter, written as material lands
  bib/chNN.md              bibliography fragments, appended the moment a source is confirmed
  bibliography.md          merged from the fragments before each build
  raw/                     collection agent reports verbatim, never edited
  verify-exceptions.md     written reasons for sources the gate cannot read
```

Write the bibliography entry at the moment the source is verified, not at the end. An entry
written later from memory is exactly the fabricated-quote failure the gate exists to catch, and
writing it immediately is also what makes the loop's question five answerable.

## The report never explains how it was made

The deliverable is about the TARGET. It contains no runs, no tracks, no model families, no
subagents, no quotas, no CLI that returned 401, no story about the gate. A reader who asked
what a company earns did not ask which tool read the PDF. Production narration also ages into
a lie the moment the pipeline changes, and it is the fastest way to make a serious dossier
read like a lab notebook.

What this rules out, concretely:

- No "method" chapter, no "how reliable is this" section, no gate transcript, no note that a
  figure was found "by string search rather than from a transcription". The reader assumes the
  work was done; saying it adds nothing and invites doubt.
- The conflict chapter records disagreements between SOURCES, never between agents. "Two runs
  disagreed" is a fact about the pipeline. "The filing and the press release disagree" is a
  finding. Agent-vs-agent disputes are settled during verification and never surface.
- No internal provenance in `bibliography.md`. Fields like `source-run` render into the
  deliverable; keep run bookkeeping in `RUNS.md` where it belongs.
- **Never cite a collection run's own file.** `corpus:.../FINDINGS.md` as a source url means
  the chain of custody ends at something the pipeline wrote about itself. A run's report is
  where you go to FIND the primary document, never a substitute for it. Re-resolve to the
  document with its deep url and exact quote, or drop the claim.
- A tool limitation is never a caveat in the report. Something the record genuinely does not
  contain is - that is what the negative-results chapter is for.

The gate enforces this: `lint_process` closes the gate on production vocabulary anywhere in
the chapters or the bibliography, and a citation pointing into a run directory is a structural
error, not a SKIP.

Process notes still belong somewhere - just not in the report. `RUNS.md` and the run
directories keep every bit of it, and they are the honest place for it.

## A block is not a finding until the browser has tried

Most "this source is unreadable" notes are not facts about the target, they are facts about the
tool that was used. A JS-rendered page, an app shell, a consent wall, an HTTP 401 or 403 to a
scripted client: none of these mean the source is closed. They mean curl was the wrong client.

Before ANY source is recorded as blocked, unreadable, or JavaScript-only, it must have been
tried with the rendering browser skills (`web:read` for a page, `web:go` for anything needing
interaction). Only after the browser also fails does it become a negative result, and the note
must then say what the browser saw, not what curl saw.

This is not a small point. In one program the single most load-bearing corporate fact was
recorded as "the register page is a JavaScript application and its API returns 401", when
`web:read` on that exact URL returned the full record in one call. The dossier shipped with a
false limitation in it.

Practical notes: the browser session is a shared resource, so start it once and pass `--name`
when several agents run in parallel; a CDP timeout under contention is a reason to retry with a
named session, never a reason to fall back to curl for the rest of the program.

### A document without a text layer is not unreadable

The same mistake wearing a different hat. `pdftotext` returning nothing, a scanned filing, a
photographed page, an image-only annual report: none of that means the numbers cannot be
extracted. It means text extraction was the wrong tool. **Read the pages as images** - the
`Read` tool renders a PDF page by page (`pages: "1-8"`, max 20 per call) and you read the
figures off the page exactly as a person would.

Do that BEFORE writing any sentence about what could not be extracted, and prefer it to the
workarounds it tempts you into: sourcing a year's figures from a different year's comparison
column, or leaning on a transcript, is weaker evidence than the document itself and it is not
necessary.

The real case: a financial dossier shipped saying "the 2024 filing is the exception: only the
registry cover sheet has a text layer, the rest are scanned images; every other year's figures
could be extracted mechanically". All eight pages read cleanly as images in one call. The
figures had been right all along; what shipped was a false limitation and a citation pointing
at the wrong document.

## Nothing is left undone because time ran out

There is no "what this collection did not get to" section. An assignment ends when the gate is
clean and the remaining open questions are genuinely unanswerable from the web, not when the
run feels long enough.

- A subagent that dies, stalls or hits a limit is REPLACED, not documented. Losing an angle is
  work to redo, not a gap to disclose.
- An unfinished angle is not a caveat in the report. It is an item on the work list until it is
  finished or proven unfinishable.
- Disclosing a shortfall is honest, but honesty about stopping early is not a substitute for
  not stopping early. Write the caveat only about what is genuinely unknowable, never about
  what was merely unfinished.

## The gate: scripts/verify.py

Prose cannot guarantee anything. This script can, for the part that is mechanically checkable,
and it exists because a model under time pressure will otherwise quietly ship a quote it never
confirmed.

```
python3 scripts/verify.py <report-dir> --jobs 12
```

For every entry in `bibliography.md` it fetches the source in parallel and checks that the
exact quote occurs in it. It understands the source types this work actually uses: HTML pages,
PDFs (via pdftotext), JSON and CSV APIs (where the quote is a rendering of structured data, so
it checks that the significant tokens are present), and YouTube captions (fetched with yt-dlp,
because a video quote is never in the page HTML). It also enforces the structural rules: a deep
URL rather than a domain root, a non-empty quote, a valid confidence tag, an access date, and
no dash characters.

Four of its checks are about the deliverable rather than the sources:

- A citation url pointing into a run directory (`claude/`, `codex/`, `agy/`, any
  `FINDINGS.md`) is a structural error: the chain of custody must end at a document.
- `lint_process` closes the gate on production narration - runs, tracks, model families,
  quotas, tool failures, gate transcripts - anywhere in the chapters or the bibliography.
  When such words are genuinely a fact about the target, mark that line
  `<!-- intel:target-fact -->`; the escape is per line and shows up in the diff.
- `VAITE` flags a cited sentence whose figure appears nowhere in the quote. This is the
  mechanical floor under the claim audit, not a replacement for it.
- `AUDIT` refuses any chapter with no `audit/<chapter>.md`, with an unresolved verdict in it,
  or with an audit older than the chapter it audits.

Verdicts: `PASS`, `DERIVED`, `BLOCKED`, `DEAD`, `FAIL`, `SKIP`. The gate closes on any `FAIL`
or `DEAD`, on any structural error, and on any `BLOCKED` source that has no written reason in
`verify-exceptions.md` (`- <cite-id>: <reason>`). A paywall or a bot wall is an acceptable
reason. Silence is not: an unreadable source must be declared unreadable in the dossier, which
is exactly what the negative-results chapter is for.

Paste the gate's summary line into the delivery message. If you did not run it, say so plainly
rather than implying the dossier was verified.

## Non-negotiables

- Start the self-check loop before the first agent goes out, and do not stop early.
- Try the rendering browser before calling any source blocked. A tooling failure is not
  a finding about the target.
- A PDF with no text layer is read PAGE BY PAGE AS IMAGES before anything is called
  unextractable. Never source a figure from a substitute document when the original is
  sitting there readable.
- The report never narrates its own production: no runs, models, tracks, quotas, tool
  failures or gate stories in the chapters or the bibliography. Conflicts are between
  sources, never between agents.
- A citation points at the primary document. A collection run's own FINDINGS.md is never
  a source.
- Replace dead subagents; never ship an unfinished angle as a disclosed gap.
- Every confirmed source is written to the bibliography immediately, never at the end.
- The working directory is git-initialised and committed before collection starts.
- The gate must exit clean before delivery. No exceptions, no "it was a small job".
- Load-bearing claims are re-verified by a different model family than the one that
  found them. One model agreeing with itself is not corroboration.
- No chapter ships without a claim audit by an agent that did not write it, and the audit is
  re-run after every edit. Verifying your own prose is not verification: you retrieve what
  you meant, not what the quote says.
- A citation covers the sentence it sits in. A figure that is not in the quote has no source
  yet - find one, widen the quote, or delete the figure.
- Every claim: deep source URL (exact page, not domain root) + exact supporting quote +
  confidence tag. No quoting a page you did not open. Primary sources first; aggregators and
  content farms are not sources.
- Negative results are findings. Record what was searched and NOT found, with the queries.
- Do not raise a confidence tag downstream, and never on your own authority. Do not reconcile
  a conflict silently.
- Cross-check runs must NOT read their primary run's directory. Independence is the point.
- Reliability ordering when tracks disagree: claude > codex > agy, UNLESS a quality flag says
  otherwise.
- Stay to PUBLIC, PROFESSIONAL information. Do not collect private/contact/sensitive personal
  data; attribute subsystems to named people only from public professional CV text.
- Be explicit about what is web-knowable versus on-site-only, and hand the latter to the
  people who will be in the room.
- Commit per run; `git pull --rebase` before push; never force push.
- Parallel web-skill agents use named browser sessions only; never `web session destroy --all`.
- No em-dash or en-dash anywhere (code, prose, commits, files). Use " - " or a colon.
