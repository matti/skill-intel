# agent-mi6

A Claude Code skill: a playbook for building a verified, source-cited intelligence dossier on
a single target - a company, product, person, or technology - from open sources. It answers a
decision-maker's real questions with primary-source proof and a confidence tag on every claim:
what the target genuinely owns versus buys, who supplies each subsystem, the corporate and
financial reality behind the press release, forward signals, and the open questions that only
a site visit can settle.

The value is the SOURCE-ANGLE PLAYBOOK: the lateral angles that break gaps when direct search
returns nothing - media-transcript mining, regulatory approval-number resolution off imagery,
statutory-accounts notes, grant and IP registries, job-ad archaeology, LinkedIn boolean
authorship digs, and corporate co-address graphs - plus a confidence method where negative
results count and no tag is ever raised downstream.

## Relationship to agent-research

- `agent-research` is the ORCHESTRATION pipeline: one coordinator driving many background
  subagents across model families through a 4-phase raw-to-report process.
- `agent-mi6` is the target-intelligence CONTENT and METHOD you run inside that pipeline (or
  on your own for a smaller target). Research is how you run many agents; mi6 is what each
  agent should look for and how to verify it.

Use them together on a big target, or use mi6 alone on a focused one.

A third sibling, `agent-gutenberg`, is the PRESS: it typesets a finished dossier
(markdown chapters + bibliography) into one printable HTML report with two-way
hover citations. mi6 produces the verified content; gutenberg renders the
deliverable.

## Contents

- `SKILL.md` - what a dossier is, the workflow (scope, multi-angle collection, cross-verify,
  confidence-tagged dossier), and the non-negotiables.
- `references/source-playbook.md` - the source angles, per angle: what it answers, the
  tool/database, an example, and when to use it.
- `references/methodology.md` - confidence models, the value of negative results, the
  image/approval-number technique, search-engine friction workarounds, the web-vs-on-site
  boundary, and the ethical limit.
- `references/dossier-template.md` - a ready dossier skeleton plus a worked example claim.

## Install

Symlink it into your Claude Code skills directory:

```
mkdir -p ~/.claude/skills
ln -sfn /Users/Shared/dev/agent-mi6 ~/.claude/skills/agent-mi6
```

The skill is project-agnostic: point it at any target that needs a sourced, verified profile.
