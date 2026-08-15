# Coordinator mechanics: git, waking supervisors, stalls, sessions, conflicts

This is the operational layer that keeps a large parallel program from tearing itself
apart. Everything here was learned running dozens of concurrent supervisor agents against
one shared working tree.

## Git discipline on a shared working tree

All supervisors commit to one `main` branch in one working tree, concurrently. Rules:

- **Commit per run.** One run's outputs = one commit. Keeps attribution greppable.
- **Rebase before push.** `git pull --rebase --autostash origin main` then push. Never
  force push.
- **Retry on push race.** With 10+ supervisors pushing at once, a push will lose the race;
  rebase and retry until it lands. Tell supervisors to retry persistently.
- **Watch for caught files.** In a shared tree, another agent's staged files can ride along
  in your commit. Before committing, `git log`/`git status` to see what is actually staged;
  if your run's files are already in history under someone else's commit, do NOT double-commit
  - just finish any missing piece (e.g. your RUNS.md status row).
- **Stash protocol.** If a rebase is blocked by another agent's unfinished working-tree
  changes, stash -> rebase -> push -> stash pop. Never edit files you do not own; restore
  them untouched.
- **Commit trailers.** Standardize `Co-Authored-By:` and a session link so every run is
  traceable.

## Waking supervisors (the coordinator is the clock)

Background-run supervisor agents do NOT reliably wake themselves when their background
process finishes. The coordinator is the waker:

- Poll for completion: `ls <run-dir>/FINDINGS.md`, output file sizes, `pgrep -fl "agy|codex"`.
- When a run's files have landed but no commit/report followed, `SendMessage` the supervisor
  to run its finish steps: verify outputs, spot-check URLs, update RUNS.md, commit, push,
  report top findings.
- `idle_notification` messages are STATUS only, not requests. A supervisor going idle right
  after launch just means it started its background process and is waiting - no action.
- Batch your pings: when a quiet moment surfaces several finished runs, wake them together.

## Handling API stalls

An agent can die mid-turn with "API Error: Response stalled mid-stream". This is a transient
server error, not a work problem. The agent KEEPS its context.

- First check disk for what it produced before dying: uncommitted files, missing outputs.
- Resume via `SendMessage` describing the exact state ("X is written but not committed, Y is
  missing; continue from there"). If it died before producing anything, tell it to restart.
- Standing instruction to agents: commit intermediate results more often, so a later stall
  loses less.

## Web session isolation (mandatory in parallel)

Parallel web-skill agents share the browser-session pool per machine. One agent running
`web session destroy --all` kills every other agent's session mid-run.

- Each agent creates ONE session named by its run id: `web session ensure <run-id>`.
- Every web command targets it: `web --name <run-id> ...`.
- At the end, destroy ONLY its own: `web session destroy <run-id>`.
- `web session destroy --all` is FORBIDDEN in parallel. Put this in the RUNBOOK and broadcast
  it the moment you see session deaths.

## Self-correcting documentation

When any agent discovers a pipeline problem (a CLI flag changed, a URL-quality failure mode,
log-size blowup, a fabricated-quote pattern), the coordinator does two things immediately:

1. Have the doc owner write the fix into `docs/RUNBOOK.md` permanently, so every future run
   inherits it.
2. Broadcast an acute warning via `SendMessage` to all currently-active agents that could hit
   the same issue.

The RUNBOOK thus self-corrects from field observations. Verify contested facts yourself
(run the CLI's `--help`, a minimal test) before writing the "truth" - agents sometimes report
the same behavior from different angles and all are partly right.

## Conflict handling

- CONFLICTs are never resolved silently; they are RECORDED (see `verify-pipeline.md` phase 2) and
  resolved from the primary source in phase 3.
- Reliability ordering claude > codex > agy decides the "lean", but a quality flag overrides
  it and nothing is settled until phase 3.
- When two chapters would state the same contested fact, relay the shared CONFLICT from the
  first writer to the second so the second cross-references it rather than writing a duplicate
  block. One home + cross-references, always.

## The coordinator's own role

- Stay CLEAN and responsive. Delegate all substantive work to subagents - including
  documentation and skill-building. If the work needs your session context, fork; otherwise
  spawn a fresh agent.
- Relay to the user only what matters: material findings, decisions that need them, and
  blockers only they can clear (interactive logins). Keep status chatter out.
- Make the wave decisions: pilot -> measure -> scale; launch cross-checks when primaries land;
  seed the next wave from the OSINT idea catalogue; decide when gaps are on-site-only and it is
  time to move to the next phase.
