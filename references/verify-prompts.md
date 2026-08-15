# Prompt quality contract and run templates

## The quality contract (every run prompt must carry all of these)

These rules were learned the hard way: without them, models return domain-root URLs,
paraphrased-from-memory "quotes", fabricated citations, and padded source lists.

1. **Deep URLs only.** Every claim cites the EXACT page with full path that the agent
   actually opened. A bare domain root is rejected in review.
2. **No quoting unopened pages.** No citations reconstructed from memory or search-result
   snippets. If the agent did not open the page during the run, it cannot cite it.
3. **Exact supporting quote per claim.** Alongside the URL, quote the exact sentence or
   phrase the claim relies on. This makes phase-3 verification mechanical (the verifier
   just checks the quote is on the page).
4. **Primary sources first.** Official filings, regulator databases, company releases,
   contemporaneous press. Aggregator/flashcard/content-farm sources are forbidden.
5. **Copy IDs/URLs exactly.** Do not retype document IDs or URLs (base64 filing IDs and
   the like get corrupted; a one-character change breaks the link).
6. **Negative results are findings.** A required "Negative results" section: what was
   searched and NOT found, with the queries used. Absence of evidence is evidence.
7. **Confidence per claim** (high/medium/low or confirmed/probable/speculative). Never
   let a downstream agent raise a tag.
8. **Visit-count floor for broad sweeps.** Require visiting >= N distinct source pages
   (10 is a reasonable floor). Flag any run that finishes suspiciously fast as shallow.
9. **No em-dash / en-dash.** Use " - " or a colon. Output in the report's target language
   (usually English, since sources are English).

## Output format every run writes

- `FINDINGS.md`: each claim inline with `url` + exact quote + confidence; separate
  "Negative results" section. For synthesis, the citation form is `[source: path#section | url]`.
- `SOURCES.md`: numbered list, one URL per line, one-line description, access date.

## Run templates

Fill DIR with the absolute run directory. Keep the long prompt in `DIR/PROMPT.md` and feed
it in; never paste a long prompt on the command line except where noted.

### Antigravity (agy) - Gemini

```
agy --print "$(cat DIR/PROMPT.md)" --new-project --add-dir DIR \
    --dangerously-skip-permissions --model gemini-3.1-pro-high \
    --print-timeout 45m > DIR/agy-run.log 2>&1
```

- `--add-dir DIR` is REQUIRED; without it agy writes to its own scratch dir, not DIR.
- `--new-project` isolates parallel runs.
- `--print-timeout` default is short (5 min); raise it for research.
- Model: use the best available `agy models` entry (a pro-tier, not a flash-tier). A/B
  test before switching tiers (see `verify-tracks.md` - a newer flash tier lost badly).
- agy may exit non-zero with an empty log even when files were written correctly; judge
  completion by the output FILES, not the log.

### Codex - GPT

```
codex exec -C DIR --skip-git-repo-check --sandbox workspace-write \
    -c tools.web_search=true -m gpt-5.5 -c model_reasoning_effort="xhigh" \
    -o DIR/codex-last-message.md - < DIR/PROMPT.md > DIR/codex-run.log 2>&1
```

- Prompt is read from stdin when the final arg is `-`.
- Web search: `-c tools.web_search=true` is the durable form (web search is also on by
  default in recent versions). The `--search` flag is a TOP-LEVEL flag (`codex --search
  exec ...`), NOT an `exec` subflag - putting `--search` after `exec` crashes.
- Model/effort: take the best from `~/.codex/config.toml`; xhigh reasoning for research.
- Logs get large (300 kt - 1 MB+). If over ~300 kt, commit only
  `tail -c 200000 DIR/codex-run.log > DIR/codex-run.log.tail` and skip the full log.

### Claude - Fable subagents

The agent does the research itself with web tools (web:read, web:go, web:screenshot;
WebSearch), yt-dlp for transcripts, ffmpeg for video-frame inspection. It writes the same
`FINDINGS.md` / `SOURCES.md`. Enforce named web sessions (see `verify-coordination.md`).

## Non-obvious high-yield source angles

Direct search often stalls; these break gaps:

- **YouTube transcript mining** (yt-dlp `--write-auto-subs --sub-langs en --skip-download`),
  then grep for supplier/tech keywords. Long interviews and technical walkarounds leak
  vendor and architecture details no text source carries. Frame-grab the video for on-screen
  labels/UI.
- **Approval-number resolution**: read E-mark / R10 / R46 strings and FCC IDs off cabin
  photos and boot screens, then resolve them in VCA/KBA/UNECE/FCC registers to name the
  approval HOLDER (the supplier).
- **Statutory accounts notes**: related-party, commitments, contingent-liabilities and
  post-balance-sheet notes name counterparties and amounts that no press release does.
- **Grant/collaboration databases** (gtr.ukri.org, Innovate UK, APC, KTP, CORDIS): reveal
  technology areas and academic/industrial partners.
- **Trademark/patent registries** (national + WIPO Madrid + USPTO/Espacenet/Lens.org):
  new marks signal unannounced models and features; an ABSENCE of software/E-E patents is
  itself a finding.
- **Job-ad archaeology** (Wayback over expired postings) and **LinkedIn boolean authorship
  digs**: attribute specific subsystems to named engineers with datable CV bullets.
- **Supply-chain / bill-of-lading data** and **company co-address graphs**: link buyers to
  suppliers.

Keep a `docs/OSINT-SOURCES.md` catalogue and a `docs/OSINT-IDEAS.md` per-gap idea list;
have dedicated agents ideate these and let them seed the next wave.
