---
name: agent-mi6
description: Build a verified, source-cited intelligence dossier on a single target - a company, product, person, or technology - from open sources. Use when the task is "figure out who supplies what", "map this company's real capability (build vs buy)", "profile this target from OSINT", "who actually makes X", "trace the ownership/IP behind Y", or any question that needs primary-source proof and a confidence-tagged answer rather than a search-summary. Covers the source-angle playbook that breaks gaps direct search cannot, the confidence/verification method, and a ready dossier template. Sibling of the agent-research skill: agent-research is the multi-LLM ORCHESTRATION pipeline; agent-mi6 is the target-intelligence CONTENT and METHOD you run inside it (or on your own).
---

# MI6: OSINT target-intelligence dossiers

You are building a DOSSIER on one target: a verified, primary-sourced profile that answers
"what is this, what does it really own vs buy, who supplies it, what is coming, and what
can only be learned in person". Every claim carries a deep source URL, an exact supporting
quote, and a confidence tag. Absence of evidence is itself a finding.

This skill is the intelligence CONTENT and METHOD. When the target is big enough to need
many parallel runs across model families, drive it with the `agent-research` skill (the
orchestration pipeline) and use this skill's playbook and template inside each run.

Read this file, then pull the reference for what you are doing:

- `references/source-playbook.md` - the source angles, per angle: what question it answers,
  the tool/database, an example, and when to reach for it. THE core of this skill: these are
  the angles that broke gaps when direct search returned nothing.
- `references/methodology.md` - confidence models, why negative results matter, the
  image/approval-number technique, working around search-engine friction, the
  web-vs-on-site boundary, and the ethical limit to public professional data.
- `references/dossier-template.md` - a ready dossier skeleton plus a worked example claim
  with its citation.

## What a dossier is for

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

## Workflow

1. **Scope.** Write the target and the specific questions the dossier must answer. Rank them;
   the capability/supplier crux usually drives everything.
2. **Multi-angle collection.** Do NOT rely on one search. Run several angles in parallel from
   `source-playbook.md`, each blind to the others. When one angle stalls (auth walls, 429s,
   nothing indexed), switch angle rather than grinding - the lateral angles (transcripts,
   approval numbers, statutory notes, grants) are what actually break gaps.
3. **Cross-verify.** A claim is strong when two independent source TYPES agree (a filing plus
   a press release, a photo marking plus a registry). Disagreements are recorded as conflicts
   with a resolution route, never silently reconciled. Re-resolve every weak URL to a deep
   link with the exact quote on the page.
4. **Confidence-tagged dossier.** Assemble per the template. Tag every claim
   (confirmed / probable / speculative). Never raise a tag on your own authority. Keep the
   negative results - they carry as much signal as the positives.
5. **Deliverable (optional).** When the dossier must ship as a polished report, render it
   with the sibling `skill-gutenberg` skill: markdown chapters plus a bibliography built
   from the dossier's claims, typeset into one printable HTML file with two-way hover
   citations.

## Non-negotiables

- Every claim: deep source URL (exact page, not domain root) + exact supporting quote +
  confidence tag. No quoting a page you did not open. Primary sources first; aggregators and
  content farms are not sources.
- Negative results are findings. Record what was searched and NOT found, with the queries.
- Do not raise a confidence tag downstream. Do not reconcile a conflict silently.
- Stay to PUBLIC, PROFESSIONAL information. Do not collect private/contact/sensitive personal
  data; attribute subsystems to named people only from public professional CV text.
- Be explicit about what is web-knowable versus on-site-only, and hand the latter to the
  people who will be in the room.
- No em-dash or en-dash anywhere. Use " - " or a colon.
