#!/usr/bin/env python3
"""Targeted FY2026-proxy watch: the 8 watch CIKs from the 465th note (52).

Lands in scripts/ in the 538th review (allowlist class 1, deliberate
pipeline tools, same standing as scripts/sweep_def14a_full_roster.py).
Light re-confirm between full-roster sweeps, not a re-sweep: for each CIK
fetch data.sec.gov submissions and report the latest DEF 14A date +
accession plus the newest filing of any form. UA per the task body (SEC
limit 10 req/s); ~0.3s spacing, 8 fetches, seconds of wall time.

Known states (535th/537th notes, re-verified 538th; MU/INTU updated 651st):
SKYD and FDXF have never filed a DEF 14A; VMRK's latest is the pre-merger
EQR 2026-04-14 proxy; ACN's latest is its FY2025 proxy
(2025-12-12). JBL's FY2026 proxy 2026-12-10
(acc 0001628280-26-078411) was ingested in the 761st review, so a
latest-DEF-14A date of 2026-12-10 (JBL) is NOT a new task.
COST's FY2026 proxy 2026-12-09
(acc 0000909832-26-000176) was ingested in the 750th review, so a
latest-DEF-14A date of 2026-12-09 (COST) is NOT a new task. MU's FY2026 proxy 2026-11-24
(acc 0000723125-26-000034) was ingested in the 582nd review (cd20cc1)
and INTU's FY2026 proxy 2026-11-25 (acc 0000896878-26-000053) in the
595th review (f085aac); the 651st review independently re-extracted both
SCTs and all 24 rows match stored values component-for-component, so a
latest-DEF-14A date of 2026-11-24 (MU) / 2026-11-25 (INTU) is NOT a new
enrichment task. A latest DEF 14A dated after the stored proxy FY is a
real enrichment task. Do NOT send
Accept-Encoding: gzip: urllib does not decompress it and the parse fails
with a UTF-8 decode error on the gzip magic bytes (538th lesson)."""
import json, time, urllib.request
UA = "Kit/1.0 (factoryfactorykit@gmail.com)"
WATCH = {
    "SKYD": "0002041610", "JBL": "0000898293", "COST": "0000909832",
    "ACN": "0001467373", "MU": "0000723125", "INTU": "0000896878",
    "VMRK": "0000906107", "FDXF": "0002082247",
}
for ticker, cik in WATCH.items():
    url = "https://data.sec.gov/submissions/CIK%s.json" % cik.zfill(10)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            sub = json.load(r)
    except Exception as e:
        print("%s: FETCH ERROR %s: %s" % (ticker, type(e).__name__, e))
        time.sleep(0.3)
        continue
    rec = sub.get("filings", {}).get("recent", {})
    forms = rec.get("form", [])
    dates = rec.get("filingDate", [])
    accs = rec.get("accessionNumber", [])
    def14a = [(d, a) for f, d, a in zip(forms, dates, accs) if f == "DEF 14A"]
    latest = def14a[0] if def14a else None
    # 828th review: ACN filed a PRE 14A 2026-12-07 (acc 0001308179-26-000443)
    # that this DEF-only watch never surfaced. A PRE 14A newer than the latest
    # DEF 14A means the definitive proxy (and its SCT) is imminent: report it.
    pre14a = [(d, a) for f, d, a in zip(forms, dates, accs) if f == "PRE 14A"]
    latest_pre = pre14a[0] if pre14a else None
    pre_note = ""
    if latest_pre and (not latest or latest_pre[0] > latest[0]):
        pre_note = " | PRE 14A PENDING %s acc %s (DEF imminent)" % latest_pre
    newest_any = (forms[0], dates[0]) if forms else (None, None)
    print("%s: latest DEF 14A %s acc %s | newest filing %s %s | n DEF 14A in recent: %d%s"
          % (ticker, latest[0] if latest else "NONE", latest[1] if latest else "-",
             newest_any[0], newest_any[1], len(def14a), pre_note))
    time.sleep(0.3)
