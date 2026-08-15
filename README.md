# skill-intel

A Claude Code skill: produce source-verified intelligence on a single target, and make it
trustworthy. Two phases of one job, in one skill.

- **RECON** is the digging craft. The source-angle playbook for facts that direct search will
  not surface (media transcripts, approval numbers, statutory notes, open registries, grant
  databases), the confidence model, and the dossier template. Reach for it when you cannot
  FIND something.
- **VERIFY** is the systematic correction pipeline. One coordinator drives many background
  subagents across several model families (Claude, Codex/GPT, Antigravity/Gemini) with
  deliberate overlap, then dedup, conflict surfacing, and a verification phase that
  re-resolves every source from the primary document. Reach for it when you cannot TRUST what
  was found.

Every target runs through both phases. A small, focused target gets fewer parallel collection
angles; it does not skip cross-model verification, the independent claim audit, or the gate.

The two phases were separate skills (`agent-mi6` and `agent-research`) until they were merged:
they are two halves of one activity, they share a vocabulary (confidence tags, conflicts,
primary sources), and the boundary between them needed more explaining apart than together.

## Contents

- `SKILL.md` - entry point: the complete RECON-to-VERIFY workflow and shared non-negotiables.
- `references/recon-playbook.md` - the source angles, per angle: what it answers, the
  tool/database, an example, when to reach for it.
- `references/recon-method.md` - confidence model, negative results, the
  image/approval-number technique, search-engine friction, the web-vs-on-site boundary, the
  ethical limit to public professional data.
- `references/dossier-template.md` - dossier skeleton plus a worked example claim.
- `references/claim-audit.md` - independent, claim-by-claim chapter audit contract.
- `references/verify-pipeline.md` - the 4 phases end to end, repo layout, steering docs.
- `references/verify-prompts.md` - prompt quality contract and per-track run templates.
- `references/verify-tracks.md` - the model tracks, quality profiles, cross-check rules.
- `references/verify-coordination.md` - git on a shared tree, waking supervisors, API stalls,
  web-session isolation, conflict handling.

## The gate

`scripts/verify.py` is what makes this skill different from a checklist. It reads
`bibliography.md`, fetches every source in parallel, and checks that each exact quote really
occurs in it. It handles HTML, PDF (pdftotext), JSON and CSV APIs, and YouTube captions (via
yt-dlp, because a video quote is never in the page HTML), and it enforces the structural rules
too: deep URLs, non-empty quotes, valid confidence tags, access dates, no dash characters.

```
python3 scripts/verify.py <report-dir> --jobs 12
```

It closes on any `FAIL` (quote not on the page) or `DEAD` (source gone), on structural errors,
and on any `BLOCKED` source lacking a written reason in `verify-exceptions.md`. Paywalls and
bot walls are acceptable reasons; unaccounted silence is not.

The verifier itself uses only the Python standard library. PDF extraction requires
`pdftotext`, and YouTube-caption verification requires `yt-dlp`. A browser-capable `web` CLI,
when available, is used as a fallback for JavaScript-rendered and bot-protected pages.

It also closes on four things that are about the report rather than the sources: a citation
pointing at a collection run's own file instead of the primary document; production narration
- runs, tracks, model families, quotas, tool failures, gate transcripts - in the chapters or
the bibliography; a cited sentence whose figure appears nowhere in its quote; and any chapter
that has not been claim-audited by an agent that did not write it.

That last one is the stage the pipeline lacked longest. Verifying sources proves a quote is on
a page; it says nothing about whether the sentence citing it is carried by it, and the author
cannot see the difference, because re-reading their own sentence retrieves what they meant
rather than what the quote says. So a separate agent audits every chapter claim by claim
(`references/claim-audit.md`), reports verdicts without editing, and the gate refuses to open
on a missing, unresolved or stale audit.

The point is narrow and worth stating plainly: prose in a SKILL.md cannot guarantee anything,
because nothing checks whether the model followed it. This script checks the one failure mode
that matters most, the fabricated or drifted quote, and it does so for every source rather
than for the handful a tired model chose to spot-check.

## Relationship to skill-gutenberg

`skill-gutenberg` is the PRESS, and it is deliberately a separate skill: rendering is a
ONE-WAY street. RECON and VERIFY iterate with each other, because digging raises doubts and
verification sends you back to dig. Rendering happens once, at the end, and nothing comes
back from it: the markdown chapters plus `bibliography.md` stay the source of truth and the
HTML is a generated artifact you never hand-edit.

Keeping the press outside this skill also keeps it usable for documents that are not
intelligence at all: an audit, a briefing, any citation-backed report.

Rule of thumb across the two skills: RECON when you cannot FIND it, VERIFY when you cannot
TRUST it, gutenberg when you need to SHIP it.

## Install

```
./install.sh              # this user
sudo ./install.sh --all-users   # every account on the machine
./install.sh --check      # what is installed where
./install.sh --uninstall  # remove this user's link
```

The script reads the skill name from `SKILL.md` rather than guessing it from the repo
directory, so the repo and the skill can be named differently on purpose. Re-running is
safe: the symlink is replaced, never duplicated. Manual install below if you prefer.

Clone directly into your Claude Code skills directory:

```
mkdir -p ~/.claude/skills
git clone https://github.com/matti/skill-intel ~/.claude/skills/skill-intel
```

Alternatively, clone it anywhere and run `./install.sh` to create the symlink. The
`--all-users` option is for macOS, where user accounts are discovered through `dscl`.

Then invoke it by name (`/skill-intel`) or let it trigger on intelligence and sourced-research
tasks.
