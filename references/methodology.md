# Methodology

## Confidence model

Tag every claim, and treat the tags as load-bearing:

- **confirmed** - a primary source states it directly, with a deep URL and an exact quote you
  verified is on the page; ideally two independent source types agree.
- **probable** - strong indirect evidence (geography + track record, a SERP snippet, a single
  secondary source) but no primary confirmation. Most "who supplies X" answers start here.
- **speculative** - inference or a lead worth chasing, not evidence. Say so plainly.

Rules:

- NEVER raise a tag downstream. A synthesis or summary step inherits the writer's tag; it does
  not get to promote probable to confirmed because the claim is convenient.
- Two independent source TYPES agreeing is the promotion signal (a filing + a press release; a
  photo marking + a registry; a transcript + a job ad). Two of the same type is not.
- Distinguish "confirmed absent" from "not found". "The customer list does not include the
  target" (read live) is stronger than "no evidence found".

## Negative results are findings

Record what you searched and did NOT find, with the queries used. Absence carries signal:

- Zero E-E/software patents, or zero electronics grants over many years, is positive proof
  that capability is bought, not built.
- A supplier's own customer list omitting the target weakens a suspected link.
- A wired module never radiates, so it never gets an FCC ID - the absence proves nothing about
  the module, and saying so prevents a false negative being read as a finding.

Every "not found" should say WHY where you can (behind a panel; auth-walled; radio-silent;
registry has no public number search), so a later reader knows if it is worth retrying.

## The image / approval-number technique

- Pull imagery at FULL resolution before reading markings: auction studio photos (often
  1920x1440+), 4K video frames. Markings are unreadable at 1080p; the same footage at 4K
  yields E-marks and part numbers.
- Read: E-mark (circled E + country number = the approving authority, e.g. E11 = UK), UNECE
  R-numbers, part numbers, FCC IDs, vendor logos, boot/splash screens, UI typography (can hint
  at the GUI toolchain).
- Resolve the number in the register to the APPROVAL HOLDER (the supplier). When the holder's
  expected country does not match the E-mark country, that mismatch is itself intelligence -
  turn it into a precise on-site question.

## Working around search-engine friction

Hard targets trip anti-bot defenses. Expect and route around:

- Google: 429 / "unusual traffic" CAPTCHA on `site:linkedin.com/in` and heavy dorking.
- LinkedIn: every `/in/` profile behind an auth wall - you get SERP snippets only.
- Bing (MS login), Mojeek/DuckDuckGo-html (403), Ecosia (Cloudflare) frequently blocked.
- Usually usable, with rate limits: DuckDuckGo Lite, Brave, Startpage. Rotate engines; slow
  down after a few queries.
- Registry PDFs and gov sites often 403 to curl but load in a real browser session; use the
  browser tool, and if a sandbox blocks the download, read the note in-browser and record it.
- Record the friction in negative results so a reader knows a "not found" may be a block, not
  an absence, and what a logged-in pass would add.

When the search UIs degrade, stop grinding the box and go API-first - structured endpoints stay
open when search engines wall up:

- Wayback CDX (web.archive.org/cdx), Google Patents XHR (patents.google.com/xhr/query), Socrata
  open data (registry JSON), fccid.io, the iTunes Search API, TMview / EUIPO eSearch / WIPO
  Global Brand and Design, and the UKRI GtR API all return JSON/XML and are rarely bot-flagged.
- For consent-walled or Cloudflare-Turnstile outlets, the browser tool can pass the challenge
  (tab+space through the interstitial, the clearance cookie then holds) where curl/WebFetch
  return ERR_BLOCKED. Some outlets are hard WAF refusals (ERR_BLOCKED_BY_RESPONSE, no solvable
  challenge) - record which, so a "not found" reads as a block, not an absence.

## Web versus on-site boundary

Be explicit, per open question, about what is web-knowable and what only a site visit or a
person can settle. This is a deliverable. Typical on-site-only items:

- A module's manufacturer label / E-mark read in person; the part number on the box.
- Who holds the firmware signing keys and reflash rights (the real change-control lever).
- Which supplier and which contract clause actually gate a process, and who approves changes.
- Contractual IP/licence/reuse rights that no public filing spells out.

Hand these to the people who will be in the room, phrased as sharp, specific questions.

## Verify load-bearing claims yourself

Assistants, sub-agents, and forks hallucinate confidently, and a fabricated line in a dossier is
worse than a gap. Before any load-bearing claim goes in, re-verify it YOURSELF against the
artifact - do not trust a relayed quote. Field failure modes:

- An agent "described" registered-design figures in detail - but the register had disabled the
  high-res images, so it was reading an error page and INVENTED the geometry. View the actual
  image; if it will not load, say so, do not describe it.
- Agents quoted a page footer and a spec phrase that could not be reproduced on the live page -
  JS-rendered SPAs and A/B content differ from what an agent claims it saw.
- An agent "refuted" a fact that a direct check confirmed was correct: it had queried the wrong
  system and missed the record.

So: VIEW the image, FETCH and GREP the page or transcript, open the register record, before it
counts. Catching one fabricated figure pays for the minutes many times over. This applies to
your own earlier notes too - re-open the source, do not quote from memory.

## Closing out: completeness-critic, and not stopping too early

- **Completeness-critic pass.** Near the end, run a dedicated pass that maps every EXPECTED
  dimension of the target COVERED vs MISSING (for a vehicle: power distribution, harness
  connectors, keyless/immobiliser, TPMS, cluster panel/glass, HVAC electronics, restraint ECU,
  telematics, lighting driver, homologation electronics), then does API-first digging on the top
  gaps. Whatever it still cannot fill because the fact is structurally undisclosed
  (supplier-confidential, never filed) becomes the ON-SITE question list, not a reason to grind.
- **Do not declare saturation prematurely.** Text search exhausting is not the record running
  dry. Novel MODALITIES keep yielding: the newest video uploads (fresh caption mining of what an
  earlier sweep missed), long-form podcasts, official IP figures, app-store listings,
  challenge-gated specialist/trade press. Switch modality before concluding there is nothing
  left - in the field, each new modality surfaced real, verified facts after "saturation" had
  already been called.

## Ethical limit

Public, professional information only. Attribute subsystems to named people solely from public
professional CV text (a LinkedIn headline or bullet that a search engine indexed). Do not
collect contact details, private accounts, home addresses, or sensitive personal data, and do
not infer protected characteristics. The dossier is about capability and supply, not people's
private lives.
