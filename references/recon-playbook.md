# Source-angle playbook

Direct search ("who supplies the X in the Y") almost always fails on a hard target: the
answer is not on a web page in those words. These angles reach the answer sideways. Each
was field-tested and broke a gap that direct search could not. Run several in parallel,
each blind to the others; switch angles the moment one stalls.

For each angle: what it answers, the tool/database, an example, when to reach for it.

## 1. Media transcript mining (video/audio)

- Answers: supplier names, architecture details, roadmap intent, headcount, in a founder's
  or engineer's own words that no text source carries.
- How: `yt-dlp --skip-download --write-auto-subs --sub-langs en --sub-format vtt <url>` for
  every long interview, technical walkaround, conference talk, and owner review. Convert to
  timestamped text, then grep for supplier/tech keywords and read the context. Frame-grab the
  video (`ffmpeg`) for on-screen labels, boot screens, UI, part markings.
- Example: a founder saying on a podcast "this car's got 55 [electronics boxes]" and "the
  last thing is always the software" anchored a whole distributed-architecture thesis; an
  interview naming the ABS/ESP supplier that no filing or press release mentioned.
- When: early and always. Cheap, high-yield, and the transcript corpus is reusable - later
  keyword sweeps are seconds of work.

## 2. Approval-number resolution (E-mark / R-series / FCC)

- Answers: the SUPPLIER behind a physical module, via the approval holder.
- How: read regulatory markings off high-resolution photos and video frames - E-mark
  (circled E + country number), UNECE R-numbers (R10 EMC, R46 mirrors/CMS, R118), FCC IDs -
  then resolve each in the approval registers (VCA, KBA, UNECE, fccid.io / fcc.report) to name
  the holder. FCC grantee-code families (all IDs under one code) map a supplier's whole
  customer base.
- Example: an FCC grantee code resolving a body/keyless module to a named tier supplier;
  reading a camera-mirror pod's "E11" (UK) marking that CONTRADICTED the assumed German
  vendor, turning into a sharp on-site question.
- When: whenever you have imagery of the hardware. Pull the photos at FULL resolution first
  (auction studio shots, 4K video) - markings are unreadable at 1080p. Many modules are
  behind panels or radio-silent (a wired unit gets no FCC ID); note that as a documented
  limit, not a failure.

## 3. Statutory accounts notes (the fine print)

- Answers: real ownership and control, money, and RELATED-PARTY dealings - who paid whom, how
  much, under what agreement - that press releases invert or omit.
- How: pull the full filing PDFs (Companies House and equivalents) and read the notes VERBATIM:
  related-party transactions, commitments, contingent liabilities, post-balance-sheet events,
  going-concern language, auditor and controlling-party statements.
- Example: a "strategic investment" press release that the PSC register showed was actually a
  change of control 12 days earlier; a related-party note naming a sister company, the exact
  purchase figure, and that the arrangement had ended.
- When: for any corporate target. The notes, not the headline numbers, hold the intelligence.
- Scanned filings are still readable: registry copies are often image-only, and older or
  small-company filings routinely have no text layer at all. Read the pages as images with
  `Read` (`pages: "1-8"`) and take the figures off the page. Never downgrade to another year's
  comparison column or to a transcript while the original sits there unopened, and never write
  that a filing "could not be extracted" before trying it.

## 4. Grant and collaboration databases

- Answers: technology areas, funded partners (academic and industrial), and program timing -
  and, by ABSENCE, what the target has never invested in.
- How: search gtr.ukri.org (Gateway to Research), Innovate UK, the Advanced Propulsion Centre,
  KTP, and Horizon/CORDIS for the target and its entities. Capture project title, fund, amount,
  dates, partners, tech area.
- Example: a lead-partner consortium dating a next-generation platform's commercialization
  window; and, as a structural finding, ZERO electronics/software grants in 17 years - proof
  that capability was always bought, never built.
- When: for any company doing R&D, especially to test a build-vs-buy thesis from a new angle.

## 5. IP registries: trademarks and patents

- Answers: unannounced models and features (new marks), and what the target treats as
  strategic IP - or does NOT (an absence of software/E-E patents is a finding).
- How: national trademark registries + WIPO Global Brand / Madrid Monitor + USPTO/TSDR for
  marks; Espacenet, Google Patents, Lens.org for patents (search by assignee AND inventor,
  follow the current-assignee across renames). Read status, classes, dates.
- Example: new model-name marks (filed, and separately "sold out" per the accounts) signalling
  the next two products; a house-mark filed across software/diagnostics classes; and zero
  utility patents on E-E/software - the whole portfolio mechanical.
- Registered DESIGNS are the third IP register: EUIPO Registered Community Designs, national
  design registries (UK IPO), and the WIPO Global Design Database (designdb.wipo.int) show the
  physical FORMS a target protects - instrument cluster, dashboard, console, steering wheel -
  with applicant, Locarno class, and a priority claim tying the EU record to its national one.
  Caveat: the GDD may disable high-res figure images ("ongoing system abuse") - the record and
  metadata still resolve even when the drawing does not, so never describe a drawing you could
  not actually load.
- When: for forward signals and to cross-check the capability map from the IP side.

## 6. Job-ad archaeology (live + archived)

- Answers: in-house vs bought (what roles exist), the toolchains named, and org structure.
- How: sweep the careers site, LinkedIn Jobs, and niche/industry job boards; use the Wayback
  Machine (web.archive.org) over EXPIRED postings - old ads name suppliers, tools, and
  "in collaboration with tier-1 suppliers" phrasing that current pages have scrubbed. Note the
  posting entity (a since-renamed company dates the ad).
- Example: expired ads proving a tier-1-integrator model and defining "provide requirements to
  tier-1 suppliers"; a hiring freeze (two open roles, none technical) as a strategy signal.
- When: to establish the build-vs-buy line and to date capability shifts.

## 7. LinkedIn boolean authorship dig

- Answers: attribution of a specific subsystem to a named engineer with a datable CV bullet.
- How: profiles are auth-walled, so query via a search engine: `site:linkedin.com/in "Target"
  (harness OR BCM OR VCU OR gateway OR <supplier>)`. You are reading SERP snippets, not
  profile bodies - tag every such claim "snippet-confirmed, probable" and record the SERP URL
  separately from the profile URL. Also find SUPPLIER engineers who name the target's project.
- Example: engineers whose bullets attributed ISO-26262 work to a supplier that its product
  pages denied - resolving a capability conflict; technicians confirming an in-house build.
- When: to put a name and a subsystem together, and as a human-source cross-check on filings
  and photos. Ethics: public professional CV text only, never contact or personal data.

## 8. Corporate graph: co-address and shared directors

- Answers: hidden entity relationships, carve-outs, and the real group perimeter.
- How: in the company registry, walk registered addresses and director/PSC overlaps to build
  the entity graph; follow renames and incorporation-same-day twins (a common carve-out tell).
- Example: mapping a dormant "Electronics" shell to its true parent chain up to a foreign
  state owner, showing the in-house electronics arm had been sold years earlier.
- When: whenever ownership is more complex than the public story.

## 9. FCC grantee-code family as a customer map

- Answers: a supplier's proven customer base and product classes (a credibility proxy for an
  unproven target link).
- How: list every FCC ID under one grantee code (fccid.io/company/...), date them, read the
  device types and exhibits. Gaps in the numbering within a known product window are weak
  signals to note (with the caveat that radio-silent units never get an ID).
- When: to judge whether a suspected supplier is plausible even when the target link is unproven.

## 10. Supply-chain / trade data

- Answers: physical component flows from supplier to buyer.
- How: bill-of-lading / customs-data services (ImportGenius, Panjiva, Volza and similar) keyed
  to the target and suspected suppliers.
- When: as a paid, higher-effort angle when a supplier link resists every free source. Flag
  cost/access.

## 11. Open-data type-approval / registry fingerprint

- Answers: a model's full technical fingerprint - engine code, cylinders, displacement, gearbox
  type and ratios, power at rpm, emissions, dimensions, kerb mass - and the brand behind a code,
  with zero cooperation from the target. Distinct from angle 2: there you resolve a number to a
  HOLDER; here the open data returns the whole spec record.
- How: national vehicle open-data portals expose the type-approval and registered-vehicle
  datasets as queryable JSON (e.g. the Dutch RDW Socrata SODA API: the TGK basis / merk /
  aandrijving / versnelling / energiebron tables). Key every table on one approval number to
  assemble the powertrain and dimensions; the registered-vehicle table spells the brand name in
  full, upgrading a bare brand-code to a confirmed link.
- Example: an EU whole-vehicle approval number resolving, across five linked open-data tables,
  to engine code, twelve cylinders, ~4.0 l, a six-speed manual, EURO 6 and the exact body
  dimensions - a complete powertrain fingerprint the maker never published in one place, and a
  primary-state cross-check on a "no hybrid, manual only" claim.
- When: for any type-approved vehicle in a jurisdiction with an open registry (NL/RDW is
  richest). API-first, never bot-flagged.

## 12. FCC "contained module" nested-ID pivot

- Answers: an embedded sub-module and ITS vendor hiding inside a larger unit.
- How: a grant's label or exhibits carry "Contains FCC ID: X" - the ID of an internal radio
  module. Resolve X separately (fccid.io) to name the module and its maker; read its exhibits
  for the band/standard (LTE, BT, Wi-Fi).
- Example: an "automotive infotainment head unit" grant whose "Contains FCC ID" resolved to a
  named cellular-modem vendor's LTE module - proving embedded cellular the spec sheet never
  mentioned.
- When: on any composite unit's FCC record. Cheap follow-on to angle 2: the outer grant names
  the integrator, the contained ID names the module supplier.

## 13. App-store listing as a vendor + target pair

- Answers: the SOFTWARE vendor behind a companion app (owner app, tracker, diagnostics,
  configurator), often naming the target and the supplier on one page.
- How: query the iTunes Search API (`itunes.apple.com/search?term=<target>&entity=software`)
  and Google Play. Read the developer/seller field, the bundle/package id, and the copy. A
  factory app is frequently published by the SUPPLIER, not the target - the developer field
  names the supplier while the title and package id carry the target.
- Example: a factory vehicle-tracker app on the store published by a telematics supplier, its
  package id ending in the target's name and its copy naming the model - one page giving
  supplier, product, and link. A clean no-app result is also a finding (the diagnostics/owner
  software is not a public store item).
- When: whenever the target ships a phone app, tablet, or connected service. JSON API, never
  bot-flagged.

## 14. Supplier product-generation match

- Answers: the full internal stack (SoC, OS, HMI framework, bus) of a unit whose supplier is
  known, by matching a filed part/model number to the supplier's own published product line.
- How: take a model/part number from a filing (an FCC model, a spec sheet) and find the
  supplier's published product generation carrying the same designation; read its documented
  platform. State the stack as INFERENCE keyed on the number match, held probable - the supplier
  page rarely names the target.
- Example: an FCC model number matching a supplier's Nth-generation controller, whose own pages
  document the SoC + hypervisor + Android-Automotive + HMI-framework stack - giving the probable
  in-vehicle compute platform behind an "analogue" cockpit.
- When: after a supplier is confirmed but the internal architecture is undisclosed; the number
  is the bridge.

## Combining angles

The strongest dossier findings come from angle CONVERGENCE: a transcript name + a filing note
+ an FCC family, or a photo marking + a registry holder. When two independent angles land on
the same primary source, promote toward confirmed. When they disagree, that is a conflict for
the record with an on-site or primary-doc resolution route.
