# Dossier template

Copy this skeleton per target. Keep sections even when thin - an empty section is a visible
gap. Every claim carries `[source: <deep-url> | "exact quote" | confidence]`. Keep negative
results inline; do not delete them in editing.

```
# Dossier: <target name>
Access date: <YYYY-MM-DD>  |  Compiled from open sources  |  Confidence tags: confirmed / probable / speculative

## 0. Bottom line
- Three to five sentences: what the target is, the single most important capability finding
  (own vs buy), and the sharpest open question.

## 1. Target background
- What it is, structure, ownership, history, sites. Entity graph if the corporate structure is
  non-trivial (renames, carve-outs, ultimate parent).

## 2. Capability map (own vs buy)
- What the target genuinely OWNS: designs, controls, holds keys/rights to.
- What it BUYS. Where the line is uncertain, say so and cite the evidence each way.
- A single explicit verdict sentence a decision-maker can act on.

## 3. Supplier / IP map
- Table: subsystem | supplier (or "unattributed") | evidence | confidence.
- Explicit list of subsystems that could NOT be attributed and why.
- IP position: what is patented/trademarked, and notable ABSENCES.

## 4. Corporate and financial reality
- Ownership and control (from the register/PSC, not the press release).
- Money: revenue, result, cash, going-concern, related-party dealings - from filing NOTES.
- Conflicts between the filings and the public narrative, recorded not reconciled.

## 5. Forward signals
- Trademarks, patents, grants, job ads, media statements that reveal unannounced plans, with
  dates.

## 6. Open questions
### (a) Web-fillable
- Numbered, each with the source angle that would answer it.
### (b) On-site / human-only
- Numbered, each phrased as a sharp question for someone in the room.

## 7. Negative results
- What was searched and NOT found, with the queries, and WHY not found where known
  (behind panel / auth-walled / radio-silent / no public registry search / engine block).

## 8. Conflicts
- id | claim | side A (source) | side B (source) | lean | how to resolve (primary doc / on-site).
- Both sides are SOURCES. Two collection runs disagreeing is not a conflict, it is unfinished
  verification: settle it before writing and leave no trace of it here.

## Sources
- Numbered deep URLs, one-line descriptions, access date. No bare domain roots.
```

## Worked example claim

Capability map, supplier link, showing the citation form and an honest confidence tag:

> The T.50 infotainment head unit and dual-screen cluster are supplied by Skyships Automotive
> Ltd (a UK electronics house), which describes the program on its own site.
> `[source: https://www.skyships.co.uk/#gordon-murray-automotive-t50 | "Skyships partnered with Gordon Murray Automotive to supply our custom designed dual screen cluster to the T.50 Supercar, featuring Apple CarPlay" | confirmed]`
> Independently corroborated by a Companies House record for the entity and a matching FCC ID
> for an automotive infotainment head unit.
> `[source: https://find-and-update.company-information.service.gov.uk/company/03546846 | "SKYSHIPS AUTOMOTIVE LIMITED ... SIC 29310" | confirmed]`
> The same-family T.33 link stays PROBABLE: the vendor's site names only the T.50, and no
> production T.33 cabin imagery yet shows the powered-on UI.
> `[source: <t33 evidence url> | "<quote>" | probable]`

Note what the example does: two independent source types promote the T.50 link to confirmed;
the T.33 link is held at probable with the reason stated; and the open item (production-car UI)
is named for the web-fillable or on-site list rather than glossed.
