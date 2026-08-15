#!/usr/bin/env python3
"""Mechanical gate for an intel dossier.

Reads bibliography.md (skill-gutenberg format) and, for every entry, fetches the source
and checks that the exact quote actually occurs on the page. Structural rules are checked
without network access. Fetches run in parallel with a per-host throttle and an on-disk
cache, so a rerun is cheap.

Verdicts
  PASS     quote found in the fetched source
  DERIVED  source is structured data (JSON/CSV); the quote is a rendering of it, and every
           significant token of the quote was found in the payload
  BLOCKED  source could not be read (paywall, bot wall, JS-only shell, 401/403/429)
  DEAD     source does not resolve (404/410, DNS failure)
  FAIL     source was read fine and the quote is NOT in it  <-- the one that matters
  SKIP     listed in the exceptions file with a written reason

Exit code is non-zero if any FAIL or DEAD remains, or if any BLOCKED lacks a reason in the
exceptions file. Being unreadable is allowed; being unaccounted for is not.
"""

import argparse, concurrent.futures, hashlib, html, json, os, re, subprocess, sys, threading, time, unicodedata
import urllib.error, urllib.parse, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
VALID_TAGS = {"confirmed", "probable", "speculative"}
MIN_FRAGMENT = 24          # ignore quote fragments shorter than this when matching
DASHES = "—–"    # em dash, en dash

# ---------------------------------------------------------------- parsing

def parse_bibliography(path):
    entries, cur = [], None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        m = re.match(r"^###\s+([a-z0-9-]+)\s*$", line)
        if m:
            cur = {"id": m.group(1), "fields": {}, "line": line}
            entries.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"^-\s+([a-z-]+):\s*(.*)$", line)
        if m:
            cur["fields"][m.group(1)] = m.group(2).strip()
            cur["_last"] = m.group(1)
        elif line.strip() and cur.get("_last"):
            cur["fields"][cur["_last"]] += " " + line.strip()
    return entries

def parse_exceptions(path):
    """id -> reason. Format: '- id: reason' lines."""
    out = {}
    if path and os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            m = re.match(r"^-\s+([a-z0-9-]+):\s*(.+)$", line.strip())
            if m and len(m.group(2).strip()) >= 10:
                out[m.group(1)] = m.group(2).strip()
    return out

# ---------------------------------------------------------------- normalising

def norm(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("’", "'").replace("‘", "'")
    s = s.replace("“", '"').replace("”", '"')
    s = re.sub(r"[‐-―]", "-", s)
    s = re.sub(r"[ ​‎‏]", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()

def strip_wrapper(quote):
    """The bibliography stores quotes wrapped in double quotes, sometimes followed by the
    writer's own parenthetical note. Only the material INSIDE the outermost quotes is
    source text; the note is commentary and must never be matched against the page."""
    q = quote.strip().replace('\\"', '"')
    if q.startswith('"') and '"' in q[1:]:
        q = q[1:q.rfind('"')]
    return q.strip()

def fragments(quote):
    """A quote may stitch passages with ' ... '. Each piece must be found separately."""
    # Split on ellipsis (stitched passages) AND on any internal double quote: material
    # inside quote marks is source text, the connective tissue between them is the
    # writer's own (a question and its answer, two utterances, two pages).
    parts = re.split(r'\s*\.\.\.\s*|\s*\[\.\.\.\]\s*|"', strip_wrapper(quote))
    return [p for p in (norm(x) for x in parts) if len(p) >= MIN_FRAGMENT]

def significant_tokens(quote):
    """For structured data: identifiers, dates, numbers, capitalised words."""
    toks = re.findall(r"[0-9][0-9\-\./]{3,}|[A-Za-zÄÖÅäöå]{4,}", strip_wrapper(quote))
    stop = {"name", "quote", "true", "false", "null", "https", "http", "value", "type"}
    return [t.lower() for t in toks if t.lower() not in stop][:40]

# ---------------------------------------------------------------- fetching

_host_locks, _host_last, _lock = {}, {}, threading.Lock()

def throttle(host, delay):
    with _lock:
        lk = _host_locks.setdefault(host, threading.Lock())
    with lk:
        prev = _host_last.get(host, 0.0)
        wait = delay - (time.time() - prev)
        if wait > 0:
            time.sleep(wait)
        _host_last[host] = time.time()

def cache_path(cache_dir, url):
    return os.path.join(cache_dir, hashlib.sha256(url.encode()).hexdigest()[:32] + ".bin")

def youtube_id(url):
    q = urllib.parse.urlparse(url)
    if "youtube.com" in q.netloc and q.path == "/watch":
        return urllib.parse.parse_qs(q.query).get("v", [None])[0]
    if "youtu.be" in q.netloc:
        return q.path.lstrip("/") or None
    return None

_ytdlp_lock = threading.Lock()

CAPTION_LANGS = ["en.*", "fi.*", "de.*"]

def fetch_youtube_captions(vid, timeout, attempts=3):
    """Captions are the source for a video quote; the HTML page never contains it.

    Languages are fetched ONE AT A TIME, and a failure in one never cancels the others.
    Asking yt-dlp for 'en.*,fi.*,de.*' in a single call means a 429 on the first language
    aborts the whole download and the directory comes back empty, which the caller then
    reads as DEAD. That is a false failure about the tool, not a finding about the source,
    and it is the exact mirror of a false pass: a quote that is really in the captions gets
    reported as an unreachable page. A Finnish-language video would fail on a throttled
    English track it never needed.
    """
    import tempfile

    def run(outdir, langs):
        cmd = ["yt-dlp", "--skip-download", "--write-auto-subs", "--write-subs",
               "--ignore-errors", "--no-warnings",
               "--sub-langs", langs, "--sub-format", "vtt",
               "-o", os.path.join(outdir, "s"), f"https://www.youtube.com/watch?v={vid}"]
        try:
            with _ytdlp_lock:
                subprocess.run(cmd, capture_output=True, timeout=timeout * 6)
        except Exception:
            pass
        return [f for f in os.listdir(outdir) if f.endswith(".vtt")]

    text = []
    with tempfile.TemporaryDirectory() as td:
        # Fast path: one call for every language. This is what succeeds most of the time and
        # it costs one request. Only when it comes back empty is the per-language fallback
        # worth its extra round trips.
        fast = os.path.join(td, "all")
        os.makedirs(fast, exist_ok=True)
        got = run(fast, ",".join(CAPTION_LANGS))
        dirs = [fast]
        if not got:
            for i, lang in enumerate(CAPTION_LANGS):
                sub = os.path.join(td, lang.replace(".*", ""))
                os.makedirs(sub, exist_ok=True)
                for n in range(attempts):
                    if run(sub, lang):
                        break
                    time.sleep(2 + 3 * n)   # 429 is rate limiting: back off, do not hammer
                dirs.append(sub)
        for d in dirs:
            for root, _, files in os.walk(d):
                for fn in files:
                    if fn.endswith(".vtt"):
                        text.append(open(os.path.join(root, fn), encoding="utf-8",
                                         errors="replace").read())
    return "\n".join(text) or None

def vtt_to_text(raw):
    """Caption files carry cue timings and rolling duplicates; both break quote matching."""
    out, prev = [], None
    for line in raw.splitlines():
        line = line.strip()
        if not line or "-->" in line or line.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")):
            continue
        line = re.sub(r"<[^>]+>", "", line).strip()
        if not line or line == prev:
            continue
        out.append(line)
        prev = line
    return " ".join(out)

def extract_text(body, ctype, url):
    if "vtt" in ctype:
        return vtt_to_text(body.decode("utf-8", "replace")), "vtt"
    if b"%PDF" == body[:4]:
        try:
            r = subprocess.run(["pdftotext", "-layout", "-", "-"], input=body,
                               capture_output=True, timeout=120)
            return r.stdout.decode("utf-8", "replace"), "pdf"
        except Exception:
            return "", "pdf"
    txt = body.decode("utf-8", "replace")
    looks_json = "json" in ctype or url.rstrip("/").endswith(".json")
    if not looks_json and txt.lstrip()[:1] in "[{":
        try:
            json.loads(txt)
            looks_json = True
        except Exception:
            looks_json = False
    if looks_json:
        return txt, "json"
    if "csv" in ctype or url.endswith(".csv"):
        return txt, "csv"
    t = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", txt)
    t = re.sub(r"(?is)<br\s*/?>|</(p|div|li|tr|h[1-6])>", "\n", t)
    t = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))
    return t, "html"

def fetch(url, timeout, cache_dir, delay):
    cp = cache_path(cache_dir, url) if cache_dir else None
    if cp and os.path.exists(cp):
        meta = json.load(open(cp + ".meta", encoding="utf-8"))
        return open(cp, "rb").read(), meta["status"], meta["ctype"]
    vid = youtube_id(url)
    if vid:
        throttle("youtube.com", delay)
        caps = fetch_youtube_captions(vid, timeout)
        body, status, ctype = (caps or "").encode(), (200 if caps else 599), "text/vtt"
    else:
        host = urllib.parse.urlparse(url).netloc
        throttle(host, delay)
        req = urllib.request.Request(url, headers={
            "User-Agent": UA, "Accept": "*/*", "Accept-Language": "fi,en;q=0.8",
            "Referer": f"{urllib.parse.urlparse(url).scheme}://{host}/"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body, status, ctype = r.read(), r.status, r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            body, status, ctype = (e.read() or b""), e.code, e.headers.get("Content-Type", "") if e.headers else ""
        except Exception:
            body, status, ctype = b"", 599, ""
    if cp:
        open(cp, "wb").write(body)
        json.dump({"status": status, "ctype": ctype}, open(cp + ".meta", "w", encoding="utf-8"))
    return body, status, ctype

# ---------------------------------------------------------------- checking


_web_session = [None]
_web_lock = threading.Lock()

GATE_SESSION = "verify-gate"

def web_session():
    """Resolve a browser session name once; None if the web skill is unavailable.

    The gate gets its OWN named session rather than borrowing whichever session happens to
    be up. Borrowing was the old behaviour and it quietly corrupted verdicts: during a
    parallel wave the first 'Up' session belongs to a collection agent that is actively
    driving it, so the gate's CDP calls time out under contention and readable sources come
    back BLOCKED. A verdict that depends on which other agents happen to be running is not
    a verdict. Override with WEB_SESSION when you want a specific one.
    """
    with _web_lock:
        if _web_session[0] is not None:
            return _web_session[0] or None
        name = os.environ.get("WEB_SESSION", "")
        if not name:
            try:
                subprocess.run(["web", "session", "ensure", "--name", GATE_SESSION],
                               capture_output=True, timeout=120)
                out = subprocess.run(["web", "session", "list"],
                                     capture_output=True, timeout=30).stdout.decode()
                name = GATE_SESSION if re.search(rf"^{re.escape(GATE_SESSION)}\s+Up", out, re.M) else ""
                if not name:   # session machinery unavailable: borrow rather than give up
                    m = re.search(r"^(\S+)\s+Up", out, re.M)
                    name = m.group(1) if m else ""
            except Exception:
                name = ""
        _web_session[0] = name
        return name or None

def browser_read(url, timeout):
    """A rendering browser is the arbiter of whether a source is really unreadable.
    curl failing is a tooling result, not a finding about the source.

    Two passes, because one is not enough to make that arbitration honest. 'extract reader'
    is a single shot that returns whatever is in the DOM at that instant, so a JSF or SPA
    record page hands back its shell and the source gets recorded as unreadable. Navigating
    first and waiting for the network to settle is what actually renders those pages: a WIPO
    PATENTSCOPE record that this function previously reported as browser-failed returns its
    full bibliographic data through the navigate-then-extract path.

    Calling a source blocked is a claim about the world that ends up in the dossier as a
    negative result, so it has to survive the better tool, not just the cheaper one.
    """
    name = web_session()
    if not name:
        return None

    def big(txt):
        return txt if len(txt.strip()) > 200 else None

    try:
        r = subprocess.run(["web", "extract", "reader", url, "--name", name],
                           capture_output=True, timeout=timeout * 4)
        txt = big(r.stdout.decode("utf-8", "replace"))
        if txt:
            return txt
    except Exception:
        pass
    try:
        subprocess.run(["web", "go", url, "--name", name, "--wait", "network-idle"],
                       capture_output=True, timeout=timeout * 4)
        r = subprocess.run(["web", "extract", "text", "--name", name],
                           capture_output=True, timeout=timeout * 4)
        return big(r.stdout.decode("utf-8", "replace"))
    except Exception:
        return None

# A citation must point at the document that carries the claim. A collection run's own
# FINDINGS.md is where you go to FIND that document, never a substitute for it: citing it
# means the chain of custody ends at something the pipeline wrote about itself.
SELF_CITE_RE = re.compile(r"(^|[:/])(claude|codex|agy|raw|runs)/|/(FINDINGS|SOURCES|PROMPT)\.md",
                          re.IGNORECASE)

# Provenance the pipeline needs internally and the reader must never see. The renderer
# prints unknown fields, so an internal field in bibliography.md ships to the deliverable.
INTERNAL_FIELDS = {"source-run", "run", "track", "agent", "model", "wave"}

BLOCK_HINTS = ("just a moment", "enable javascript", "captcha", "are you a robot",
               "access denied", "please wait", "cloudflare", "tilaajille", "subscribe to continue",
               "maksullinen", "kirjaudu sisään")

def check_entry(e, args):
    f = e["fields"]
    url, quote = f.get("url", ""), f.get("quote", "")
    structural = []
    if not url:
        structural.append("url puuttuu")
    if not quote:
        structural.append("quote puuttuu")
    if f.get("confidence") not in VALID_TAGS:
        structural.append(f"confidence puuttuu tai virheellinen ({f.get('confidence')!r})")
    if not f.get("accessed"):
        structural.append("accessed puuttuu")
    if url and not url.startswith("corpus:"):
        p = urllib.parse.urlparse(url)
        if not p.scheme.startswith("http"):
            structural.append("url ei ole http(s)")
        elif p.path in ("", "/") and not p.query:
            structural.append("url on verkkotunnuksen juuri, ei syvalinkki")
    for k in ("url", "quote"):
        if any(d in f.get(k, "") for d in DASHES):
            structural.append(f"{k} sisaltaa viivamerkin")
    if url and SELF_CITE_RE.search(url):
        structural.append("url osoittaa keruuajon omaan tiedostoon, ei alkuperaislahteeseen")
    for k in f:
        if k in INTERNAL_FIELDS:
            structural.append(f"kentta '{k}' on sisaista tuotantotietoa, ei kuulu lahdeluetteloon")

    if url.startswith("corpus:") or not url or not quote:
        return {"id": e["id"], "verdict": "SKIP" if url.startswith("corpus:") else "FAIL",
                "detail": "sisainen korpusviite" if url.startswith("corpus:") else "; ".join(structural),
                "structural": structural, "status": None}

    body, status, ctype = fetch(url, args.timeout, args.cache, args.delay)
    if status in (404, 410) or (status == 599 and not body):
        return {"id": e["id"], "verdict": "DEAD", "detail": f"HTTP {status}", "structural": structural, "status": status}
    text, kind = extract_text(body, ctype, url)
    ntext = norm(text)

    if kind in ("json", "csv"):
        toks = significant_tokens(quote)
        missing = [t for t in toks if t not in ntext]
        hit = 1 - (len(missing) / max(1, len(toks)))
        if hit >= 0.75:
            return {"id": e["id"], "verdict": "DERIVED", "detail": f"{kind}: {int(hit*100)}% tokeneista loytyi",
                    "structural": structural, "status": status}
        return {"id": e["id"], "verdict": "FAIL", "detail": f"{kind}: vain {int(hit*100)}% tokeneista loytyi",
                "structural": structural, "status": status}

    frs = fragments(quote)
    if not frs:
        whole = norm(strip_wrapper(quote))
        if len(whole) >= 8:
            frs = [whole]          # a short quote is still a quote
        else:
            return {"id": e["id"], "verdict": "FAIL", "detail": "quote liian lyhyt tarkistettavaksi",
                    "structural": structural, "status": status}
    missing = [fr for fr in frs if fr not in ntext]
    if not missing:
        return {"id": e["id"], "verdict": "PASS", "detail": f"{len(frs)}/{len(frs)} katkelmaa", "structural": structural, "status": status}

    low = ntext[:4000]
    blocked = status in (401, 403, 429) or len(ntext) < 800 or any(h in low for h in BLOCK_HINTS)
    if blocked:
        # RULE AS A CHECK: never accept "blocked" on a scripted client's word alone.
        rendered = browser_read(url, args.timeout)
        if rendered:
            nb = norm(rendered)
            still = [fr for fr in frs if fr not in nb]
            if not still:
                return {"id": e["id"], "verdict": "PASS", "detail": "selaimella luettu, sitaatti loytyi",
                        "structural": structural, "status": status}
            return {"id": e["id"], "verdict": "FAIL",
                    "detail": f"selain luki sivun mutta {len(still)}/{len(frs)} katkelmaa puuttuu",
                    "structural": structural, "status": status}
        return {"id": e["id"], "verdict": "BLOCKED",
                "detail": f"HTTP {status}, {len(ntext)} merkkia; myos selain epaonnistui",
                "structural": structural, "status": status}
    return {"id": e["id"], "verdict": "FAIL",
            "detail": f"{len(missing)}/{len(frs)} katkelmaa puuttuu: {missing[0][:70]!r}",
            "structural": structural, "status": status}


STOP_PHRASES = ["ei ehditty", "ei ehtinyt", "jai kesken", "jäi kesken", "aika loppui",
                "did not get to", "ran out of time", "collection gap", "keruun omat aukot",
                "we could not complete", "left undone"]

def lint_chapters(report_dir):
    """Stopping-language lint: a shortfall disclosed in prose is work that was abandoned."""
    hits = []
    for fn in sorted(os.listdir(report_dir)):
        if not re.match(r"^\d\d-.*\.md$", fn):
            continue
        text = open(os.path.join(report_dir, fn), encoding="utf-8").read().lower()
        for p in STOP_PHRASES:
            if p in text:
                hits.append((fn, p))
    return hits

# The report is about the TARGET, never about how the report was made. These are the words
# of a pipeline describing itself: runs, tracks, model families, quotas, tool failures, the
# gate. A reader asked what the company earns, not which CLI returned 401.
PROCESS_PHRASES = ["keruuajo", "keruukulm", "keruurait", "keruuvaih", "keruun oma", "keruuna",
                   "malliperhe", "model family", "subagent", "sub-agent", "aliagent",
                   "rinnakkaista ajoa", "parallel runs", "collection run", "collection angle",
                   "401 unauthorized", "rate limit", "hakukiintio", "hakukiintiö",
                   "kiintio loppui", "kiintiö loppui", "quota ran out", "websearch",
                   "varmistusport", "verification gate", "portti auki", "portti kiinni",
                   "verify.py", "source-run", "findings.md", "sources.md", "prompt.md",
                   "merkkijonohaulla", "tekstitranskripti", "this report was produced",
                   "raportti tuotettiin", "selvitys tehtiin monikulmai"]
MODEL_RE = re.compile(r"\b(claude|codex|gemini|chatgpt|gpt-[0-9]|opus|sonnet|haiku|llm)\b", re.I)
# Pipeline words only. 'malli'/'model' is deliberately absent: a report may well be ABOUT a
# model, and a rule that fires on that gets switched off, which is worse than no rule.
PRODUCTION_RE = re.compile(r"\b(ajo|ajoa|ajon|ajoja|ajolla|raita|raidan|raidalla|poiminta|"
                           r"keruu|subagent|run|runs|track|prompt|pipeline)\w*\b", re.I)
ALLOW_MARK = "<!-- intel:target-fact -->"

def lint_process(report_dir):
    """Production-narration lint. The deliverable must not describe its own manufacture.

    When the words really are a fact about the TARGET (an AI company, a tool vendor), mark
    that line with ALLOW_MARK. The escape is per line and visible in the diff on purpose:
    a silent global switch would be used to turn the rule off wholesale.
    """
    hits = []
    names = [fn for fn in sorted(os.listdir(report_dir))
             if re.match(r"^\d\d-.*\.md$", fn) or fn == "bibliography.md"]
    for fn in names:
        for n, line in enumerate(open(os.path.join(report_dir, fn), encoding="utf-8"), 1):
            if ALLOW_MARK in line:
                continue
            low = line.lower()
            for p in PROCESS_PHRASES:
                if p in low:
                    hits.append((fn, n, p))
                    break
            else:
                # A model name alone can be legitimate. It is production narration only
                # together with a pipeline word.
                if MODEL_RE.search(line) and PRODUCTION_RE.search(line):
                    hits.append((fn, n, "mallin nimi + tuotantosana"))
    return hits

# A figure that carries weight: a decimal, a grouped thousand, or four-plus digits. Plain
# years are excluded - they date a claim, they are not the claim.
FIGURE_RE = re.compile(r"\d[\d   .,]*\d")
CITE_RE = re.compile(r"\[\^([a-z0-9-]+)\]")

def figure_key(s):
    """Normalise a figure for comparison: 966 487,01 / 966.487,01 / 966487.01 -> 96648701."""
    return re.sub(r"\D", "", s)

def load_bearing(unit):
    out = set()
    for m in FIGURE_RE.finditer(unit):
        raw = m.group(0)
        k = figure_key(raw)
        if len(k) < 3 or not k.strip("0"):
            continue                      # 45, 19, 0,00: not a figure worth a source of its own
        if re.fullmatch(r"(19|20)\d\d", raw.strip()):
            continue                      # a year
        if re.fullmatch(r"\d+\.\d+\.(19|20)\d\d", raw.strip()):
            continue                      # a date
        out.add(k)
    return out

def lint_claim_support(report_dir):
    """The quote must carry the CLAIM, not merely exist on the page.

    The gate's original check - does this exact string occur at that url - is satisfied by a
    quote like "Standard" or "PARTNERSHIP PRICES 2026" sitting next to a sentence that states
    four prices. Nothing is fabricated and nothing is verified either. So: when the cited
    sentence states a load-bearing figure, at least one of those figures must appear in the
    quote. If it does not, the figure has no source, whatever the bibliography says.
    """
    bib = {e["id"]: e["fields"].get("quote", "")
           for e in parse_bibliography(os.path.join(report_dir, "bibliography.md"))}
    hits = []
    for fn in sorted(os.listdir(report_dir)):
        if not re.match(r"^\d\d-.*\.md$", fn):
            continue
        text = open(os.path.join(report_dir, fn), encoding="utf-8").read()
        # Newline -> space keeps every offset identical while un-wrapping the prose, so a
        # sentence broken over two lines is still one sentence. Sentence boundaries are
        # punctuation and table cell walls, never the wrap.
        flat = text.replace("\n", " ")
        for m in CITE_RE.finditer(flat):
            cid = m.group(1)
            if cid not in bib:
                continue
            start = max(flat.rfind(c, 0, m.start()) for c in ".!?|")
            unit = flat[max(start + 1, m.start() - 400):m.start()]
            figs = load_bearing(unit)
            if not figs:
                continue
            qkeys = {figure_key(x.group(0)) for x in FIGURE_RE.finditer(bib[cid])}
            if not (figs & qkeys):
                line = text.count("\n", 0, m.start()) + 1
                hits.append((fn, line, cid))
    return hits

AUDIT_OK = ("supported", "dropped")

def lint_audit(report_dir):
    """Every chapter must carry a claim audit written by an agent that did not write it.

    Mechanically checkable: the file exists, every claim in it has a verdict, every verdict
    is resolved, and the audit is not older than the chapter. The last one is the check that
    matters in practice - an audit passed before the last edit has audited nothing.
    """
    problems = []
    adir = os.path.join(report_dir, "audit")
    for fn in sorted(os.listdir(report_dir)):
        if not re.match(r"^\d\d-.*\.md$", fn):
            continue
        path = os.path.join(adir, fn)
        if not os.path.exists(path):
            problems.append((fn, "auditointi puuttuu"))
            continue
        if os.path.getmtime(path) < os.path.getmtime(os.path.join(report_dir, fn)):
            problems.append((fn, "luku on muuttunut auditoinnin jalkeen"))
        verdicts = re.findall(r"^\s*-?\s*verdict:\s*(\S+)", open(path, encoding="utf-8").read(),
                              re.M | re.I)
        if not verdicts:
            problems.append((fn, "auditoinnissa ei ole yhtaan verdict-rivia"))
        for v in verdicts:
            if v.lower() not in AUDIT_OK:
                problems.append((fn, f"ratkaisematon vaite: {v}"))
    return problems

def lint_tag_escalation(report_dir):
    """Confidence tags must never move up. Compare the committed bibliography with the
    working copy and flag any entry that was promoted.

    Returns (escalations, failure_reason). A failure_reason is NOT a pass: if the baseline
    cannot be read, this check did not run, and a check that did not run must say so out
    loud. Silence here used to read as '0 tagikorotusta', which is the exact shape of a
    vacuous pass: the gate reported a clean line for a comparison it never made.

    The path must be resolved against the repository TOPLEVEL, not the report dir. A
    'HEAD:<path>' revision is always root-relative, so 'HEAD:bibliography.md' only resolves
    when the report dir happens to be the repo root. With the report dir one level down -
    which is the layout this skill mandates - it returns 128 every time.
    """
    rank = {"speculative": 0, "probable": 1, "confirmed": 2}
    bib = os.path.join(report_dir, "bibliography.md")
    try:
        top = subprocess.run(["git", "-C", report_dir, "rev-parse", "--show-toplevel"],
                             capture_output=True, timeout=30)
        if top.returncode != 0:
            return [], "git rev-parse --show-toplevel epaonnistui"
        rel = os.path.relpath(os.path.abspath(bib), top.stdout.decode().strip())
        old = subprocess.run(["git", "-C", report_dir, "show", f"HEAD:{rel}"],
                             capture_output=True, timeout=30)
        if old.returncode != 0:
            return [], f"HEAD:{rel} ei ole committoitu, vertailukohtaa ei ole"
        prev = {}
        cur_id = None
        for line in old.stdout.decode("utf-8", "replace").splitlines():
            m = re.match(r"^###\s+([a-z0-9-]+)", line)
            if m:
                cur_id = m.group(1)
            m = re.match(r"^-\s+confidence:\s*(\w+)", line)
            if m and cur_id:
                prev[cur_id] = m.group(1)
    except Exception as e:
        return [], f"tagivertailu kaatui: {e}"
    out = []
    for e in parse_bibliography(bib):
        was, now = prev.get(e["id"]), e["fields"].get("confidence")
        if was in rank and now in rank and rank[now] > rank[was]:
            out.append((e["id"], was, now))
    return out, None

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("report_dir")
    ap.add_argument("--jobs", type=int, default=12)
    ap.add_argument("--timeout", type=int, default=45)
    ap.add_argument("--delay", type=float, default=1.5, help="min seconds between hits on one host")
    ap.add_argument("--cache", default=None, help="cache dir (default <report>/.verify-cache)")
    ap.add_argument("--exceptions", default=None, help="default <report>/verify-exceptions.md")
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--only", default=None, help="check only ids matching this regex")
    args = ap.parse_args()

    # HARD PRECONDITION: no git, no run. Two of the checks below (tag escalation, and any
    # comparison against what was previously delivered) are meaningless without history, and
    # git restore is the only rollback this workflow has. Refusing is the point.
    g = subprocess.run(["git", "-C", args.report_dir, "rev-parse", "--is-inside-work-tree"],
                       capture_output=True)
    if g.returncode != 0 or g.stdout.decode().strip() != "true":
        sys.exit(f"KIELTAYDYN: {args.report_dir} ei ole git-repo.\n"
                 f"Historia ei ole tassa tyonkulussa valinnainen: luottamustasojen korotusten\n"
                 f"havaitseminen ja muutosten peruminen molemmat vaativat sen.\n"
                 f"Korjaa nain:\n"
                 f"  git -C {args.report_dir} init && git -C {args.report_dir} add -A \\\n"
                 f"    && git -C {args.report_dir} commit -m 'intel: lahtotilanne'")
    top = subprocess.run(["git", "-C", args.report_dir, "rev-parse", "--show-toplevel"],
                         capture_output=True).stdout.decode().strip()
    parent = os.path.dirname(os.path.abspath(args.report_dir))
    p = subprocess.run(["git", "-C", parent, "rev-parse", "--is-inside-work-tree"],
                       capture_output=True)
    if (os.path.abspath(top) == os.path.abspath(args.report_dir)
            and p.returncode == 0 and p.stdout.decode().strip() == "true"):
        sys.exit(f"KIELTAYDYN: {args.report_dir} on OMA git-reponsa toisen repon sisalla.\n"
                 f"Sisakkaiset repot tekevat tyohakemiston nakymattomaksi ulommalle repolle,\n"
                 f"jolloin projektin juuresta katsottuna mitaan ei ole committoitu.\n"
                 f"Yksi repo projektin juuressa. Korjaa nain:\n"
                 f"  rm -rf {os.path.join(args.report_dir, '.git')}\n"
                 f"  git -C {parent} add -A && git -C {parent} commit -m 'intel: lahtotilanne'")
    if subprocess.run(["git", "-C", args.report_dir, "rev-parse", "HEAD"],
                      capture_output=True).returncode != 0:
        sys.exit(f"KIELTAYDYN: {args.report_dir} on git-repo mutta ilman yhtaan committia.\n"
                 f"Tee lahtotilanteen committi ensin, muuten vertailukohtaa ei ole.")

    bib = os.path.join(args.report_dir, "bibliography.md")
    if not os.path.exists(bib):
        sys.exit(f"bibliography.md puuttuu hakemistosta {args.report_dir}")
    args.cache = args.cache or os.path.join(args.report_dir, ".verify-cache")
    os.makedirs(args.cache, exist_ok=True)
    args.exceptions = args.exceptions or os.path.join(args.report_dir, "verify-exceptions.md")
    exc = parse_exceptions(args.exceptions)

    entries = parse_bibliography(bib)
    if args.only:
        entries = [e for e in entries if re.search(args.only, e["id"])]
    print(f"tarkistetaan {len(entries)} lahdetta, {args.jobs} rinnakkaista, {args.delay}s per isanta\n", flush=True)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(check_entry, e, args): e for e in entries}
        for i, fu in enumerate(concurrent.futures.as_completed(futs), 1):
            r = fu.result()
            if r["verdict"] == "BLOCKED" and r["id"] in exc:
                r["verdict"], r["detail"] = "SKIP", "perusteltu: " + exc[r["id"]][:60]
            results.append(r)
            if i % 25 == 0:
                print(f"  ... {i}/{len(entries)}", flush=True)

    order = {"FAIL": 0, "DEAD": 1, "BLOCKED": 2, "DERIVED": 3, "SKIP": 4, "PASS": 5}
    results.sort(key=lambda r: (order[r["verdict"]], r["id"]))
    counts = {}
    for r in results:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1

    print("\n" + "=" * 78)
    for r in results:
        if r["verdict"] not in ("PASS", "SKIP", "DERIVED") or r["structural"]:
            print(f"  {r['verdict']:<8} {r['id']:<32} {r['detail']}")
            for s in r["structural"]:
                print(f"           rakenne: {s}")
    print("=" * 78)
    print("  " + "  ".join(f"{k}={counts.get(k,0)}" for k in ["PASS", "DERIVED", "SKIP", "BLOCKED", "DEAD", "FAIL"]))

    stops = lint_chapters(args.report_dir)
    proc = lint_process(args.report_dir)
    claims = lint_claim_support(args.report_dir)
    audit = lint_audit(args.report_dir)
    esc, esc_broken = lint_tag_escalation(args.report_dir)
    for fn, p in stops:
        print(f"  LOPETUS  {fn:<32} sisaltaa keskenjaamisen ilmauksen: {p!r}")
    for fn, n, p in proc:
        print(f"  TUOTANTO {fn + ':' + str(n):<32} kertoo miten raportti tehtiin: {p!r}")
    for fn, n, cid in claims:
        print(f"  VAITE    {fn + ':' + str(n):<32} sitaatti ei kanna lauseen lukua: {cid}")
    for fn, why in audit:
        print(f"  AUDIT    {fn:<32} {why}")
    for i, a, b in esc:
        print(f"  KOROTUS  {i:<32} luottamustaso nostettu {a} -> {b}")
    if esc_broken:
        print(f"  AJAMATTA {'tagikorotustarkistus':<32} {esc_broken}")

    unaccounted = [r for r in results if r["verdict"] == "BLOCKED"]
    hard = [r for r in results if r["verdict"] in ("FAIL", "DEAD")]
    struct = [r for r in results if r["structural"]]
    if args.json_out:
        json.dump(results, open(args.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    if hard or struct or unaccounted or stops or proc or claims or audit or esc or esc_broken:
        tags = f"{len(esc)} tagikorotusta" if not esc_broken else "tagikorotus AJAMATTA"
        print(f"\nPORTTI KIINNI: {len(hard)} FAIL/DEAD, {len(struct)} rakennevirhetta, "
              f"{len(unaccounted)} perustelematonta BLOCKED-lahdetta, "
              f"{len(stops)} keskenjaamisilmausta, {len(proc)} tuotantoselostusta, "
              f"{len(claims)} kantamatonta vaitetta, {len(audit)} auditointipuutetta, {tags}.")
        print("Perustele estetyt lahteet tiedostossa verify-exceptions.md muodossa '- <id>: <syy>'.")
        if proc:
            print(f"Tuotantoselostus poistetaan raportista. Jos rivi on aito havainto KOHTEESTA,\n"
                  f"merkitse se rivin loppuun: {ALLOW_MARK}")
        if claims:
            print("Kantamaton vaite: lauseen luku ei esiinny sitaatissa. Hae luvulle oma lahde,\n"
                  "laajenna sitaatti kantamaan se, tai poista luku.")
        if audit:
            print("Jokainen luku auditoidaan vaite kerrallaan agentilla joka ei kirjoittanut sita:\n"
                  "references/claim-audit.md. Tulos: audit/<luku>.md, uudempi kuin luku itse.")
        return 1
    print("\nPORTTI AUKI: jokainen lahde luettu ja jokainen sitaatti loytyi sivulta.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
