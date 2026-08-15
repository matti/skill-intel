# The model tracks: quality profiles and cross-check rules

Three tracks give you three independent voices. Their value is DIVERSITY, so do not
collapse them onto one model - a weaker track running the strongest model is just a worse
copy of the strong track and you lose the cross-check.

## Measured quality profile (from a real program, ~27 runs)

- **claude (Fable subagents)** - BEST. Deep sources, genuine verbatim quotes, the biggest
  breakthroughs, honest negative results. Best web tooling (browser, yt-dlp, ffmpeg).
  Default for the hardest reasoning, visual evidence, and lateral OSINT.
- **codex (GPT-5.x, xhigh)** - STRONG. Quotes hold up in spot-checks almost always,
  excellent numbered source lists, precise on registries/databases/filings. Trust its
  citations but still spot-check.
- **agy (Gemini pro)** - NOISY BUT USEFUL. Finds real leads (produced the single most
  valuable lead in the program) and pulls correct filing PDFs, BUT: emits domain-root URLs,
  occasionally FABRICATES a quote that is not on the cited page, cites 404/reconstructed
  URLs, corrupts base64 document IDs, pads source lists to hit minimums, and over-states
  confidence on narrative claims. Hard facts (company numbers, statuses, figures) survive;
  narrative claims and every URL must be RE-RESOLVED before citing. Its logs can be empty
  even on success - judge by output files.

Consequence for later phases: reliability ordering when tracks disagree is
**claude > codex > agy**, unless a quality flag overrides it. Every agy source is treated
as unresolved until phase 3 re-checks it; mark them `url UNRESOLVED-AGY` in synthesis.

## Model policy

- Use the BEST available model per tool (tokens are cheap, quality and the coordinator's
  responsiveness are not). Verify what each CLI actually offers (`agy models`,
  `~/.codex/config.toml`); do not trust memory for model names/tiers.
- A/B test before changing tiers. In one program a newer flash tier
  (gemini-3.6-flash-high) was tested against the pro tier (gemini-3.1-pro-high) on the same
  topic and lost badly (half the runtime, reconstructed URLs, padded sources) - it was
  rejected and the pro tier kept. Run the A/B as a real dated run and record the verdict in
  RUNS.md and RUNBOOK.

## Cross-check rules

- Pick the 3-5 highest-value / most-uncertain topics. Run each on a SECOND track after the
  primary lands.
- The cross-check supervisor is FORBIDDEN from reading the primary run's directory, and its
  prompt forbids the agent from reading other repo dirs. Write the cross-check prompt blind.
- When you want a specific claim tested, phrase it NEUTRALLY ("determine whether X exists
  and has a citable link") so you do not steer the result toward the expected answer.
- Two tracks reaching the same primary source = your confidence signal (promote toward
  confirmed). Two disagreeing = a CONFLICT block, resolved from the primary in phase 3.

## Login / availability

- Check each CLI is installed AND logged in before planning around it. Interactive browser
  logins (e.g. `codex login`) are the one thing you cannot do for the user - surface it and
  have them run it, then proceed.
- Suggest the user run interactive commands via the session's `! <command>` prefix so
  output lands in the conversation.
