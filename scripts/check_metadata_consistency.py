#!/usr/bin/env python3
"""Metadata truthfulness guard for data/compensation.json.

Asserts that every metadata count field equals an independent recount of
the stored records, so stale-count drift can never be committed again.
History: 2026-09-07 (7c6a07b) synced 6700->6750, 2026-09-09 (a3be999)
synced 6759->6764, 2026-09-09 07:30 run synced buckets after 3f1a80c's
pension-repair run left data_quality at the old bucket values.

History: 2026-09-20 06:00 PT run added the last_dq_repair convention (section 3):
every DQ batch script sets BOTH top-level last_updated and
metadata.last_dq_repair to the run date; the footer's "Last repair" prefers
metadata.last_dq_repair, so it can never lag a DQ batch by a day again.
The guard asserts last_dq_repair is a valid ymd date and not later than
top-level last_updated.

History: 2026-09-29 15:30 PT run added section 17 (aggregate_stats +
sector_medians recount) after finding both stale since the 2026-08-14-era
pipeline: all 11 sector medians wrong (Real Estate stored $14.16M vs live
$11.36M), aggregate median/mean/min/total_companies drifted; recomputed
from live company records with the pipeline's exact semantics, plus
verified-anchor coverage fields per sector.

History: 2026-09-29 18:00 PT run added section 18 (peer-network
section-desc copy recount) after finding index.html's "Covers 512 of the
514 tracked companies: AOS and CPRT have no network node" had drifted
two roster batches (512->514->518) with no guard coverage; ARES and VMRK
had joined the coverage gaps unannounced. The section recounts company
node coverage from the live JSONs and asserts the section-desc's "Covers
N of the M tracked companies" phrase plus the naming of every live gap
ticker.

History: 2026-10-11 02:00 PT run added section 20 (available_years
descending order + proxy_fiscal_year == max(available_years)) after the
data-freshness screen of the FY2025 anchor promotion found 18 companies
with ascending available_years (a repair script wrote them unsorted; the
guard never asserted order) and 11 with proxy_fiscal_year stale or bogus
(5 at 2024 despite FY2025 SCT rows, 5 at 2026 on calendar-FY companies,
WMT at 2024 on an FY2026 proxy). Semantics per the 2026-09-28 DQ
batches: proxy_fiscal_year is the source filing's fiscal year (the
CSV-export fallback for exec rows missing year), NOT the anchor
fiscal_year - so it must equal the latest year in the filing.

Usage:
  python3 scripts/check_metadata_consistency.py          # manual run
  cp scripts/check_metadata_consistency.py .git/hooks/pre-commit  # install hook

Exit 0 when all asserts pass, non-zero with a failure list otherwise.
The check is read-only: it never modifies the JSON.

Section 4 additionally asserts that the hand-typed headline numbers in
README.md, index.html, and the js/app.js dataq static fallback match the
live JSON buckets. The pre-commit guard cannot re-verify data, but it CAN
kill the recurring stale-copy class (2026-09-11 18:11 batch left README at
99.1%/6,718 for ~80 min; 22:00 batch left the README audit trail missing)
by refusing commits whose static copy contradicts the JSON it commits.
History: 2026-09-12 (this run) added section 4.
History: 2026-09-12 11:30 PT run added the def14a_verified_20260912 label
(rounding-bucket collapse: 24 rows re-verified vs primary DEF 14A SCTs).
History: 2026-09-12 18:00 PT run added section 5 (company-aggregate recount)
after finding DQ row repairs (PNC Parsley, LULU Frank) left company-level
total_neo_compensation stale by +3.57M / -4.41M.
History: 2026-09-12 22:00 PT run added section 6 (CEO name/total pairing)
after finding MAA paired successor-CEO A. Bradley Hill's name with
predecessor H. E. Bolton Jr.'s FY2024 SCT total $8,445,660 (no such SCT row
exists); repaired to Hill's verified 2025 SCT total $5,453,480.
History: 2026-09-13 02:00 PT run added section 7 (NEO name/title hygiene)
after repairing 12 name rows + REGN ceo_name + 151 title rows carrying
parser artifacts (" Board co-Chair" footnote suffix, " East/West Region"
labels, title stray-comma class " and, "/"Vice, President"/"Senior, Vice").
History: 2026-09-13 06:00 PT run added section 6b (CEO title-awareness) after
re-pairing 4 CEO anchors whose section-6 name/total pairing was satisfied by
the wrong person's SCT row (NKE Friend/CFO, GE Stokes/segment "Former CEO",
HOLX Oberton/CFO, PSA Boyle/COO); extended section 7 with the trailing
footnote-digit name class (MLM x9), the residual "Executive Vice, " comma
class (22 rows), missing-space title joins (46 + 31 rows), the general
',[A-Z]' missing-space-after-comma rule (caught PNW 'Guldner,Former' and AIZ
'Luthi,Former'), and the split-name reassembly class (PNW 'Andrew D'/Cooper,
COF 'Matthew W'/Cooper).
History: 2026-09-13 15:30 PT run added section 4b (dataq-modal truthfulness)
after finding the Data Verification methodology modal's hand-typed $1-$2
taxonomy count (246, two recounts stale vs README's 273) and the Coverage
static fallback's audit date (2026-09-10 vs metadata 2026-09-12) had drifted
past the section-4 headline checks. The section-4b recount uses the
8-component set (pension_change included — 21 rows store pension there); a
History: 2026-09-14 03:30 PT run extended section 4 (taxonomy-header row
count) after finding the README Data Verification Taxonomy header said
"(as of the 2026-09-12 audit: 6,781 rows)" while the JSON had 6,785 rows
(+1 CBRE 2026-09-13 06:00, +1 LHX Rambeau 2023 restore 10:00, +2 ABNB Mertz
2026-09-13 18:00); the table's bucket cells were current, only the
header count was stale — a blind spot the headline-pattern checks did
not cover. The header now asserts the live count.
History: 2026-09-14 07:30 PT run added section 10 (peer-network <-> company
coverage) after the first-ever cross-check of data/peer-network.json against
the 500 companies: 0 dangling edges, degrees recount-exact, 0 self-loops, 0
duplicate edges — but AOS and CPRT have no network node (no extractable DEF
14A peer-group disclosure in the 2026-07-19 network build) and 8 nodes are
non-S&P companies cited as benchmarking peers (DDOG, MRVL, PINS, RBLX, SNAP,
SNOW, SPOT, XYZ; all out_degree 0). Index-membership drift also confirmed:
DDOG joined the S&P 500 in July 2025 yet is absent from the 500-company
list — a company-list refresh vs current index membership is queued (needs
EDGAR), not attempted here.
History: 2026-09-14 10:00 PT run added section 11 (CEO-anchor transition
tripwire + pay-ratio methodology screen) after a normalized CEO-anchor
screen found 493/500 anchors clean but 7 companies where ceo_name is the
current post-2024-transition CEO while fiscal_year=2024 rows cover the
prior CEO and total_compensation matches no 2024 row (TMUS, NKE, SWKS, CCI,
PSA, MAA — queued for DEF 14A re-read), plus a pay-ratio recompute screen
showing 156/499 deviations as a methodology class (transition-year CEO-pay
figures and pension-swing years, spot-verified CMG/MO), not a parse class.
History: 2026-09-14 14:00 PT run added section 12 (cross-company exec-name
collision tripwire) after a normalized (name, year) screen found 13
collisions across companies: 6 legit mid-year transitions, 2 same-name
coincidences, 1 suspicious (LULU/WSM Burgoyne, queued for DEF 14A
re-read). History: 2026-09-14 18:00 PT run added section 13
(title footnote-bleed/truncation tripwire) after a title-artifact screen
found bullet-bleed and mid-phrase-truncation classes section 7 missed:
repaired COR/ROST/SHW trailing markers mechanically (8 rows, base titles
verified via browser path), queued DOC/ALLE/APA/DPZ/VST (+UHS, STLD
already queued) for EDGAR re-reads.
History: 2026-09-15 07:30 PT run added section 4d (dataq-modal live-block
fallback truthfulness) after finding the pay-ratio, executive-transitions,
and title-artifacts static fallbacks were the last hand-typed headline
copies with no guard coverage: all three recount-exact today (pay ratio
343/499/33/10/113, 13 collision tuples, 27 rows at 8 companies), and any
future EDGAR batch that moves one of those numbers will now trip the
pre-commit hook until the fallback is re-synced. KNOWN_TITLE_ARTIFACTS
hoisted to module level for the 4d titles recount.
History: 2026-09-15 10:00 PT run repaired the DOC/APA bullet-bleed titles
(13 rows; base titles verified via the browser path) and removed their 5
tuples from KNOWN_TITLE_ARTIFACTS; the 4d titles fallback now recounts 14
rows at 6 companies (ALLE, DPZ, VST, TAP, UHS, STLD) and the js/app.js
fallback copy was re-synced to match.
History: 2026-09-15 12:00 PT run repaired the ALLE/DPZ/VST/STLD title
truncations (12 rows; exact SCT principal-position wording verified
verbatim in the 2026 proxy/DEF 14A filings via the browser path, all 36
stored totals matched) and removed their 4 tuples from
KNOWN_TITLE_ARTIFACTS; the 4d titles fallback now recounts 2 rows at 2
companies (TAP, UHS) and the js/app.js fallback copy was re-synced to
match. TAP stays queued (parenthetical tail not exposed verbatim in any
indexed primary source); UHS stays queued in the name-ambiguity queue
(org-label name row).
History: 2026-09-15 14:00 PT run repaired the last 2 org-label name rows via
the browser path - UHS 2023 'Behavioral Health' -> Matthew J. Peterson (SCT
name+title cell split; person verified via SEC Form 4 officer signature,
Becker's 2023-05-19, and the stored 2024/2025 rows) and STLD 2023 'Flat Roll
Steel' -> Christopher A. Graham (2026 STLD proxy CD&A NEO list names him
'Senior Vice President, Flat Roll Steel Group'; steeldynamics.com bio and
the stored 2025 row confirm); titles rejoined from the split fragments, all
numbers asserted unchanged. TAP Goyal 2025 'CEO of our Company (currently'
gained an in-record note documenting the truncation and the verified role
history (CSO 2019-Sep 30, 2025; President/CEO since Oct 1, 2025) - still
queued, no guessing. ORG_LABEL_UNRESOLVED emptied (tripwire kept), UHS tuple
removed from KNOWN_TITLE_ARTIFACTS (now 1 row at 1 company), section-4d
expected phrase made singular/plural-aware, js/app.js fallback re-synced
(33->34 repaired), side finding logged: UHS FY2023 has 3 rows vs 4 in
FY2024/2025 - Edward H. Sim's FY2023 row was dropped by the parser, queued
for the EDGAR re-read.
History: 2026-09-15 15:30 PT run added section 14 (name-ambiguity
resolution regression) after deleting 5 stale same-person duplicate rows
proven via primary sources: OKE 'Walter S. Hulse' 2023/2024/2025 (ONEOK's
own site: Walter S. Hulse III) and DRI 'Raj Vennam' 2023/2024 (Darden 2020
announcement "Rajesh (Raj) Vennam", Form 4 "Vennam Rajesh"); canonical
'III'/'Rajesh' rows kept, OKE/DRI FY2024 aggregates re-anchored
(total_neo $33.7M->$27.7M / $23.6M->$19.7M, neo_count 5->4 / 4->3). The
deleted name forms fail if reintroduced; AJG's adjudicated-distinct pair
(Patrick M. Gallagher EVP/COO since 2024 vs J. Patrick Gallagher Jr.
Chairman/CEO) fails if merged; new same-ticker same-year name-prefix pairs
warn for triage (STLD Barry/Barry T. known, queued for EDGAR pass).
History: 2026-09-15 18:00 PT run repaired 8 title-split/name-fragment rows
offline (MET Bill Pappas 2023-2025 heading-bleed '...GTO 2025 Total
Compensation:' -> 'EVP and Head of GTO'; LEN Sustana 2024 dangling comma ->
'Former Vice President'; MTD 'Richard Wong Head of Asia and Pacific'
2023-2025 -> name 'Richard Wong'; GNRC 'Raj Kanuru VP' 2025 -> name 'Raj
Kanuru'; all numeric fields asserted byte-identical) and queued 20 rows at
8 companies for the EDGAR title-column pass (COF Cooper 2024/2025 dangling
'President, ' clause; FFIV/JBHT name-title split fragments; PNC/EXPE/LEN
leading-'and' titles; MTD/GNRC full title wording). Section 7 gained
NAME_ROLE_FRAGMENT (hard fail on recurrence - zero remain) and
NAME_TITLE_GLUE (fail on new instances, warn on the 5 known FFIV/JBHT
tuples); section 13 gained dangling-punctuation, 'Total Compensation'
heading-bleed, and leading-'and' title screens with 8 queued tuples added
to KNOWN_TITLE_ARTIFACTS (now 9 tuples: 17 rows at 7 companies); the
dataq modal titles block and its live mirror were re-synced (34->41
repaired).
History: 2026-09-15 22:00 PT run repaired the 8 queued all-caps full-phrase
title rows via the EDGAR title-column re-read (egress recovered): AFL
Bradley E. Dyslin 2023-2025 'EXECUTIVE VICE PRESIDENT' -> 'Executive Vice
President, Global Chief Investment Officer; President, Aflac Global
Investments' (DEF 14A 2026-03-19 acc. 000162828026019621, filed Title Case
- caps were an extraction artifact); MHK Paul F. De Cock 2023-2025
'PRESIDENT AND CHIEF OPERATING OFFICER' -> 'President and Chief Operating
Officer; Former President - Flooring North America'; MHK Mauro Vandini
2024-2025 'PRESIDENT' -> 'President - Global Ceramic' (fn 4: appointed
President, Global Ceramic 2024-09-15) (DEF 14A 2026-04-03 acc.
000110465926039491); all numeric fields asserted byte-identical. Section 15
TITLE_ALLCAPS_FULLPHRASE_QUEUED drained to empty (n_full asserted 0), the
34 abbreviation rows stay locked as filing-conventional.
Headline buckets 99.7% (6,759/6,780).
"""
import json
import os
import re
import statistics
import sys
from collections import Counter

# Sibling import: the verified-genuine cross-sector marking logic and the
# shared fingerprint-target table live in the marking module (single source
# of truth; this guard enforces the marks). scripts/ is sys.path[0] when
# this file is exec'd as a script; the insert covers odd invocations.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mark_verified_cross_sector_20261001 import (  # noqa: E402
    FINGERPRINT_TARGETS, build_repair_map)

HERE = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(HERE, "..", "data", "compensation.json")
PEER_JSON_PATH = os.path.join(HERE, "..", "data", "peer-network.json")
PVP_JSON_PATH = os.path.join(HERE, "..", "data", "pay_vs_performance.json")

# record-level _total_source label -> metadata data_quality key
LABEL_TO_KEY = {
    "verified": "verified",
    "DEF14A-verified 2026-09-07": "def14a_verified_20260907",
    "DEF14A-verified 2026-09-08": "def14a_verified_20260908",
    "DEF14A-verified 2026-09-09": "def14a_verified_20260909",
    "DEF14A-verified 2026-09-10": "def14a_verified_20260910",
    "recomputed": "recomputed",
    "rounding": "rounding",
    "incomplete_components": "incomplete_components",
    "bloated_component": "bloated_component",
    "recomputed_implausible_total": "recomputed_implausible_total",
    "def14a_verified_20260907": "def14a_verified_20260907",
    "def14a_verified_20260908": "def14a_verified_20260908",
    "def14a_verified_20260909": "def14a_verified_20260909",
    "def14a_verified_20260910": "def14a_verified_20260910",
    "def14a_verified_20260912": "def14a_verified_20260912",
    "def14a_verified_20260916": "def14a_verified_20260916",
    "def14a_verified_20260917": "def14a_verified_20260917",
    "def14a_verified_20260918": "def14a_verified_20260918",
    "def14a_verified_20260919": "def14a_verified_20260919",
    "def14a_verified_20260924": "def14a_verified_20260924",
    "def14a_verified_20260925": "def14a_verified_20260925",
    "def14a_verified_20260926": "def14a_verified_20260926",
    "def14a_verified_20260927": "def14a_verified_20260927",
    "def14a_verified_20260928": "def14a_verified_20260928",
    "def14a_verified_20261007": "def14a_verified_20261007",
    # 2026-11-12 (433rd review): DEF 14A enrichment batch - 44 NEO rows
    # re-verified vs primary DEF 14A SCTs (TSLA 2026-10-19, EA 2025-06-24,
    # TECH 2025-09-19, K 2024-03-04 proxies).
    "def14a_verified_20261112": "def14a_verified_20261112",
    "component_mismatch": "component_mismatch",
}
# Canonicalize a record-level _total_source label to its metadata bucket key.
# DEF14A labels exist in two spellings (raw "DEF14A-verified 2026-09-09" and
# normalized "def14a_verified_20260909"); both must bucket to the same key so
# the guard stays green regardless of which spelling a writer emits.
def canon(label):
    return LABEL_TO_KEY.get(label, label)


# keys that must NOT appear in the bucket-sum (derived / non-bucket)
SUM_EXCLUDED = {"verified_total"}

# metadata keys counted as "verified" for the verified_total derived field
VERIFIED_KEYS = {"verified"} | {
    key for key in LABEL_TO_KEY.values() if key.startswith("def14a_verified_")
}


def fail(msg, failures):
    failures.append(msg)


# -- Section 4: static-copy truthfulness -------------------------------------
# Hand-typed headline numbers in README.md, index.html, and the js/app.js
# dataq static fallback must match the live JSON buckets. Each pattern is
# built from the JSON-derived values (not hardcoded), so the guard stays
# correct as buckets legitimately move; it only fires when static copy was
# hand-edited to a value the JSON no longer supports (the 2026-09-11 DQ
# batches each shipped exactly this drift within hours of writing the copy).
# Patterns are exact substrings chosen to be stable copy phrasing: the
# audit-trail sentences they live in may grow new batches, but the headline
# clause itself must keep these numbers or be deleted entirely (deletion
# also fails the guard — the copy is required, not optional).
def check_static_copy(n, vt, rounding, recomputed, mismatch, failures):
    pct = f"{vt / n * 100:.1f}%"
    fmt = lambda x: f"{x:,}"

    # file -> expected substrings, all derived from live JSON values
    checks = {
        "README.md": [
            f"{pct} verified component-total consistency ({fmt(vt)} of {fmt(n)} records",
            f"{fmt(vt)} ({pct})",
            f"Component-total consistency verified: {pct} verified "
            f"({fmt(vt)} of {fmt(n)} total NEO records), {rounding} rounding-gap rows, "
            f"{recomputed} recomputed",
            f"{mismatch} filing-side component mismatches",
            # taxonomy table header carries the live row count, not a date-frozen
            # one (2026-09-14: header said 6,781 rows while JSON had 6,785;
            # the audit-trail sentences above legitimately keep old counts as
            # history, but the header must track the current row count).
            f"{fmt(n)} rows):",
        ],
        "index.html": [
            f"{fmt(n)} Named Executive Officer records",
        ],
        "js/app.js": [
            f"{fmt(vt)} of {fmt(n)} NEO rows verified ({pct}): "
            f"{rounding} rounding, {recomputed} recomputed, {mismatch} component_mismatch",
        ],
    }
    repo_root = os.path.join(HERE, "..")
    for fname, patterns in checks.items():
        path = os.path.join(repo_root, fname)
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except OSError as e:
            fail(f"static-copy check: cannot read {fname}: {e}", failures)
            continue
        for pat in patterns:
            if pat not in text:
                fail(
                    f"static-copy drift in {fname}: expected headline "
                    f"{pat!r} (from live JSON: {n} rows, {vt} verified, "
                    f"{rounding}/{recomputed}/{mismatch} buckets) not found — "
                    f"sync the static copy to the JSON values before committing",
                    failures,
                )


# -- Section 4c: metadata.description self-consistency ----------------------------
# metadata.description is itself hand-typed headline copy living INSIDE the
# JSON ("500 companies, 6783 NEO records, 500 companies enriched"). It
# drifted to 6783 while the live count was 6785 — section 4 checks README,
# index.html, and js/app.js, but nobody checked the JSON's own headline.
# The description uses the raw integer (no thousands separator), unlike the
# comma-formatted copies elsewhere, so the pattern is f"{n} NEO records".
def check_json_description(n, meta, failures):
    desc = meta.get("description", "")
    want = f"{n} NEO records"
    if want not in desc:
        fail(
            f"metadata.description drift: expected {want!r} (live recount {n}) "
            f"in description {desc!r} -- sync the JSON's own headline copy",
            failures,
        )


# -- Section 4e: header company-count badge truthfulness --------------------
# The header pill (index.html, id="header-company-count") renders live from
# metadata.total_companies at load, but the hand-typed no-JS fallback has
# drifted on three consecutive roster batches (512 -> 514 -> 518), because
# sections 4/4b/4c/4d never covered it and the live render masked the drift
# in every headed QA pass (2026-09-26 03:30 PT run). Guard the fallback
# against metadata.total_companies (comma-formatted, same as the JS live
# renderer), and cross-check total_companies itself against the live company
# count so the metadata source cannot drift silently either.


def check_header_company_badge(companies, meta, failures):
    tc = meta.get("total_companies")
    ncos = len(companies)
    if not (isinstance(tc, int) and not isinstance(tc, bool) and tc > 0):
        fail(f"metadata.total_companies={tc!r} not a positive int", failures)
        return
    if tc != ncos:
        fail(
            f"metadata.total_companies={tc} != live company count {ncos} — "
            f"sync metadata after roster adds",
            failures,
        )
    want = (
        f'<span class="badge" id="header-company-count">{tc:,} Companies</span>'
    )
    repo_root = os.path.join(HERE, "..")
    path = os.path.join(repo_root, "index.html")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        fail(f"section 4e: cannot read index.html: {e}", failures)
        return
    if want not in text:
        fail(
            f"header-badge fallback drift in index.html: expected {want!r} "
            f"(from metadata.total_companies={tc}) — sync the static "
            f"fallback so the no-JS view matches the live badge",
            failures,
        )


# -- Section 4b: dataq-modal truthfulness ------------------------------------
# The Data Verification methodology modal (js/app.js) hand-types two values
# the section-4 headline checks do not cover: the taxonomy-decision count of
# verified-family rows whose components foot within $1-$2, and the "last
# audit" date in the Coverage static fallback / live-render default. Both
# drifted undetected (2026-09-13 15:30 run: modal said 246 rows, README said
# 273 — two recounts stale; static fallback said "last audit 2026-09-10"
# while metadata said 2026-09-12).
#
# The $1-$2 recount MUST use the 8-component set: pension values live in
# either pension_nqdc or pension_change (never both; 21 rows use
# pension_change). A 7-component recount silently returns 272 instead of 273
# — the exact trap the 15:30 run fell into before checking the key set.
COMP_FIELDS_8 = [
    "salary", "bonus", "stock_awards", "option_awards",
    "non_equity_incentive", "pension_nqdc", "pension_change", "all_other",
]


def _int_or_zero(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else 0


def recount_small_delta_rows(companies):
    n12 = 0
    for c in companies:
        for r in c.get("executives", []):
            src = r.get("_total_source", "")
            if src != "verified" and not src.startswith("def14a_verified"):
                continue
            s = sum(_int_or_zero(r.get(k)) for k in COMP_FIELDS_8)
            if abs(s - _int_or_zero(r.get("total"))) in (1, 2):
                n12 += 1
    return n12


def check_dataq_modal_truthfulness(companies, meta, failures):
    n12 = recount_small_delta_rows(companies)
    last_audit = meta.get("data_quality", {}).get("last_audit")
    if not last_audit:
        fail("dataq-modal truthfulness: metadata.data_quality.last_audit missing", failures)
        return
    checks = {
        # README taxonomy-decision line (en dash U+2013 between $1 and $2)
        "README.md": [f"{n12} `verified` rows carry $1\u2013$2 deltas"],
        "js/app.js": [
            # modal taxonomy copy (HTML-escaped en dash)
            f"{n12} <em>verified</em> rows carry $1&ndash;$2 deltas",
            # static fallback header shown before data loads
            f"Coverage (last audit {last_audit})",
            # live-render default used when dq.last_audit is absent
            f"|| '{last_audit}'",
        ],
    }
    repo_root = os.path.join(HERE, "..")
    for fname, patterns in checks.items():
        path = os.path.join(repo_root, fname)
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except OSError as e:
            fail(f"dataq-modal truthfulness: cannot read {fname}: {e}", failures)
            continue
        for pat in patterns:
            if pat not in text:
                fail(
                    f"dataq-modal drift in {fname}: expected {pat!r} "
                    f"(from live JSON: {n12} $1-$2 verified rows, "
                    f"last_audit {last_audit}) not found — sync the modal "
                    f"copy to the JSON values before committing",
                    failures,
                )


# -- Section 4d: dataq-modal live-block fallback truthfulness ----------------
# The Data Verification methodology modal's pay-ratio, executive-
# transitions, and title-artifacts blocks are live-computed at modal-open
# time, but each ships a hand-typed static fallback ("As of the 2026-09-14
# screen: ...") shown before the data loads. Sections 4/4b/4c guard every
# other hand-typed headline on the site, but nothing asserted these three
# fallbacks: any EDGAR batch that legitimately moved the numbers (a title
# repair shrinking the 27-row queue, a new (name, year) tuple, a changed
# pay ratio) would leave the pre-load copy stale with no tripwire.
# This section recounts each block with the exact rule its live-computing
# function mirrors (pay ratio: guard section 11's 3%-tolerance rule;
# transitions: section 12's normalized (name, year) -> tickers screen;
# titles: rows whose (ticker, title) is in the section-13 allowlist) and
# fails the commit if the fallback phrases no longer carry those numbers.
# The triage breakdowns (6 transitions / 5 coincidences / 2 suspicious)
# are human judgment and are not recounted; only the tuple total is.
def check_dataq_modal_live_blocks(companies, failures):
    # pay-ratio distribution (mirrors _dataqPayRatioHtml and section 11)
    within = twox = half = other = 0
    for c in companies:
        pr = c.get("pay_ratio")
        mw = c.get("median_worker_pay")
        ct = c.get("total_compensation")
        if pr in (None, 0) or mw in (None, 0) or ct is None:
            continue
        r = (ct / mw) / pr
        if abs(r - 1) <= max(2 / pr, 0.03):
            within += 1
        elif 1.9 <= r <= 2.1:
            twox += 1
        elif 0.4 <= r <= 0.6:
            half += 1
        else:
            other += 1
    pr_n = within + twox + half + other

    # exec-name collision tuples (mirrors section 12's screen)
    def _coll_key(name):
        return re.sub(r"[^a-z ]", "", (name or "").lower()).strip()

    _person_year = {}
    for c in companies:
        for e in c.get("executives", []):
            nm = _coll_key(e.get("name"))
            yr = e.get("year")
            if nm and yr:
                _person_year.setdefault((nm, yr), set()).add(c.get("ticker"))
    n_coll = sum(1 for tickers in _person_year.values() if len(tickers) > 1)

    # title-artifact queue rows (rows whose (ticker, title) is allowlisted)
    n_art = 0
    art_cos = set()
    for c in companies:
        for e in c.get("executives", []):
            key = (c.get("ticker"), (e.get("title") or "").strip())
            if key in KNOWN_TITLE_ARTIFACTS:
                n_art += 1
                art_cos.add(c.get("ticker"))

    checks = [
        # pay-ratio fallback (JS-escaped apostrophe avoided in patterns)
        (f"{within} of {pr_n} screened companies",
         f"pay ratio within={within} of {pr_n}"),
        (f"{twox} cluster near 2x, {half} near 0.5x, {other} differ otherwise",
         f"pay ratio classes {twox}/{half}/{other}"),
        # transitions fallback
        (f"{n_coll} (name, fiscal year) tuples appear",
         f"transitions {n_coll} tuples"),
        (f"all {n_coll} triaged by tuple",
         f"transitions triage count {n_coll}"),
        # title-artifacts fallback (singular/plural-aware since 2026-09-15
        # 14:00 PT, when the queue fell to 1 row at 1 company)
        (f"leaving {n_art} row{'s' if n_art != 1 else ''} at "
         f"{len(art_cos)} compan{'ies' if len(art_cos) != 1 else 'y'} "
         f"shown exactly as parsed",
         f"title artifacts {n_art} rows at {len(art_cos)} companies"),
    ]
    path = os.path.join(os.path.join(HERE, ".."), "js", "app.js")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        fail(f"dataq-modal 4d: cannot read js/app.js: {e}", failures)
        return
    for pat, label in checks:
        if pat not in text:
            fail(
                f"dataq-modal 4d drift: expected {label} ({pat!r}) in "
                f"js/app.js static fallback: recount from live JSON "
                f"(pay ratio {within}/{pr_n}, {twox}/{half}/{other}; "
                f"transitions {n_coll} tuples; titles {n_art} rows at "
                f"{len(art_cos)} companies) disagrees with the hand-typed "
                f"fallback; sync the fallback before committing",
                failures,
            )


# Section-13 title-artifact allowlist, hoisted to module level so section 4d
# can recount the title-artifacts fallback's queued rows and companies.
# History: 2026-09-15 10:00 PT removed the 5 repaired tuples (DOC x4, APA x1;
# 13 rows) after base titles were verified via the browser path (Healthpeak
# IR for DOC, SEC Form 4 for APA) and the bullet-bleed stripped.
# History: 2026-09-15 12:00 PT removed the 4 repaired tuples (ALLE, DPZ, VST,
# STLD; 12 rows) after the exact SCT principal-position wording was verified
# verbatim in the 2026 proxy/DEF 14A filings via the browser path (all 36
# stored totals matched the filings). Remaining queue: TAP ("CEO of our
# Company (currently" -- parenthetical tail not exposed verbatim in any
# indexed primary source, do not guess) and UHS ("Executive Vice President
# and President of our" -- org-label name row, belongs to the
# name-ambiguity queue). 2 rows at 2 companies.
# History: 2026-09-15 22:00 PT drained all 9 queued tuples (19 rows at 7
# companies: TAP Goyal, COF Cooper x2, FFIV Werner/Maddison/Pelzer x5,
# JBHT Delco/Kuhlow x4, PNC Reilly x3, EXPE Dzielak x3, LEN Jaffe 2023)
# after every title cell was verified verbatim in the filed DEF 14A SCTs
# (VM egress recovered; User-Agent Kit/1.0). The same pass also repaired
# adjacent finds outside the queue: COF LaPrade 2023-2025 name/title glue
# (name 'Frank G. LaPrade, III', title restored as filed), LEN Jaffe
# 2024/2025 + Bessette 2023-2025 split-title rows, and the STLD
# 'Barry Schneider' 2023/2024 phantom rows (re-attributed to Glenn A.
# Pushis, Senior Vice President - see section 14). All 29 rows' numeric
# fields asserted byte-identical. 0 queued rows: the static fallback must
# now say "0 rows at 0 companies" and the guard fails on ANY title artifact
# match - the allowlist is empty by design, not by omission.
KNOWN_TITLE_ARTIFACTS = set()


# Section-14 name-ambiguity resolution guard (2026-09-15 15:30 PT).
# Two same-person duplicate families were proven via primary sources and
# deleted: OKE 'Walter S. Hulse' 2023/2024/2025 (stale doubles of
# 'Walter S. Hulse, III' - ONEOK's own management page styles him
# "Walter S. Hulse III", 2019 SEC-filed annual-report exhibit signed
# "/s/ Walter S. Hulse III") and DRI 'Raj Vennam' 2023/2024 (stale doubles
# of 'Rajesh Vennam' - Darden's 2020 announcement "Rajesh (Raj) Vennam",
# Form 4 "Vennam Rajesh"). The deleted name forms must never reappear for
# those tickers (fail). AJG's 'Pat Gallagher' vs 'Patrick Gallagher' pair
# was adjudicated DISTINCT persons (Patrick M. Gallagher EVP/COO since
# 2024 per AJG's own 2023 announcement; J. Patrick Gallagher Jr.
# Chairman/CEO) - both 2025 rows must survive; a future merge is a fail.
# The class screen is warning-only: same ticker + same year, one
# normalized name a strict prefix of the other, or same last name with a
# first-token prefix / middle-token difference (suffix, nickname, and
# dropped-middle-initial double-count signatures). The STLD pair was
# resolved 2026-09-15 22:00 PT: the stored 'Barry Schneider' 2023/2024
# 'SVP, Steel Operations' rows were Glenn A. Pushis's 2025-DEF-14A SCT rows
# (acc. 0001558370-25-002901, totals match to the dollar; 'SVP, Steel
# Operations' appears nowhere as a title in either filing; the 2026 filing
# bio: "Barry T. Schneider has been our President and Chief Operating
# Officer since March 2023" - one Barry Schneider exists). Both rows were
# re-attributed to 'Glenn A. Pushis', title 'Senior Vice President' as
# filed; numeric fields byte-identical. The pair is removed from the known
# set so any 'Barry Schneider' reappearance warns as NEW; anything NEW
# warns for triage, never auto-merges (section 12's rule: rows are never
# merged by a guard).
RESOLVED_DUPLICATE_NAMES = {
    ("OKE", "Walter S. Hulse"),
    ("DRI", "Raj Vennam"),
}
ADJUDICATED_DISTINCT_NAME_PAIRS = {
    ("AJG", "Pat Gallagher", "Patrick Gallagher"),
}
KNOWN_NAME_PREFIX_PAIRS = set()


def _norm_name(n):
    n = (n or "").lower()
    n = re.sub(r"[^a-z ]", " ", n)
    return re.sub(r"\s+", " ", n).strip()


# Section-15 title all-caps styling screen (2026-09-15 19:30 PT).
# A fresh offline screen found 41 NEO rows whose title is all-caps (every
# alpha character uppercase, >=4 alpha chars so plain 'CEO'/'CFO'/'COO' are
# out of scope). The pattern is stable across years per person (systematic,
# not random parse noise). Two sub-classes, locked separately:
#   (a) TITLE_ALLCAPS_ABBREV (14 tuples, 34 rows, 13 companies): standard
#       corporate title abbreviations ('SVP, COO', 'CEO, AWM', 'EVP & CFO',
#       'CHRO', 'CEO PMI U.S.', ...). Companies print these abbreviated forms
#       in their SCTs as a matter of convention; treated as as-disclosed,
#       no repair. Locked so a parser change cannot silently introduce
#       more.
#   (b) TITLE_ALLCAPS_FULLPHRASE_QUEUED (3 tuples, 8 rows, 2 companies):
#       full title phrases in all caps while sibling NEOs at the same
#       company extract in Title Case - AFL 'EXECUTIVE VICE PRESIDENT'
#       (Dyslin 2023-2025), MHK 'PRESIDENT AND CHIEF OPERATING OFFICER'
#       (De Cock 2023-2025), MHK 'PRESIDENT' (Vandini 2024-2025). The
#       company's own primary sources style Dyslin's title in Title Case
#       (SEC Form 4 "Executive Vice President"; 2026 proxy bio "Executive
#       Vice President, Global Chief Investment Officer, Aflac"), so the
#       caps are likely an extraction artifact - but the SCT title cell
#       itself is unverified (VM egress down since 2026-09-12 ~16:20 PT)
#       and the as-disclosed rule forbids re-casing on a hunch. Queued for
#       the EDGAR title-column re-read
#       (title_allcaps_queue_20260915_1930.md); warn, do not fail, do not
#       repair offline.
#   Update 2026-09-15 22:00 PT: EDGAR re-read complete (egress recovered).
#   Filed SCT title cells are Title Case, not all caps - the caps were an
#   extraction artifact. Repaired: AFL Dyslin 2023-2025 ->
#   "Executive Vice President, Global Chief Investment Officer; President,
#   Aflac Global Investments" (DEF 14A 2026-03-19 acc. 000162828026019621);
#   MHK De Cock 2023-2025 -> "President and Chief Operating Officer;
#   Former President - Flooring North America"; MHK Vandini 2024-2025 ->
#   "President - Global Ceramic" (fn 4: appointed President, Global Ceramic
#   2024-09-15) (DEF 14A 2026-04-03 acc. 000110465926039491). Queue EMPTY:
#   n_full asserted 0; any all-caps title outside the abbrev allowlist is
#   a new styling regression and fails hard.
# Any all-caps title outside both sets is a new styling regression and
# fails hard. Recounts are asserted exact so a future repair of any of
# these rows forces the allowlist update.
TITLE_ALLCAPS_ABBREV = {
    ("AAPL", "SVP, COO"),
    ("JPM", "CEO, AWM"),
    ("PEP", "CEO, EMEA"),
    ("CAT", "CHRO"),
    ("GD", "SVP, CFO"),
    ("PM", "CEO PMI U.S."),
    ("DOV", "SVP & CHRO"),
    ("DOW", "EVP, R&D"),
    ("CCI", "EVP & CTRO"),
    ("ECL", "CHAIRMAN"),
    ("AES", "EVP & CFO"),
    ("AES", "EVP & COO"),
    ("WAT", "SVP & CFO"),
    ("ESS", "CIO AND EVP"),
}
# Repaired 2026-09-15 22:00 PT via EDGAR re-read - empty. Kept as a named
# set so the section-15 screen still references the drained queue.
TITLE_ALLCAPS_FULLPHRASE_QUEUED = set()


def _is_allcaps_title(t):
    alpha = [ch for ch in t if ch.isalpha()]
    return len(alpha) >= 4 and all(ch.isupper() for ch in alpha)


def check_title_allcaps(companies, failures):
    n_abbrev = n_full = 0
    for c in companies:
        for e in c.get("executives", []):
            t = (e.get("title") or "").strip()
            if not t or not _is_allcaps_title(t):
                continue
            key = (c.get("ticker"), t)
            if key in TITLE_ALLCAPS_ABBREV:
                n_abbrev += 1
                continue
            if key in TITLE_ALLCAPS_FULLPHRASE_QUEUED:
                n_full += 1
                print(f"  warning: all-caps full-phrase title (queued, "
                      f"15): {c.get('ticker')} {e.get('name')} "
                      f"{e.get('year')} title={t!r} - the 2026-09-15 "
                      f"22:00 PT EDGAR repair drained this queue; "
                      f"unexpected recurrence")
                continue
            fail(f"new all-caps title not in the 2026-09-15 allowlists: "
                 f"{c.get('ticker')} {e.get('name')} {e.get('year')} "
                 f"title={t!r} (15)", failures)
    if n_abbrev != 34 or n_full != 0:
        fail(f"all-caps title recount drift: abbrev {n_abbrev} (want 34), "
             f"full-phrase {n_full} (want 0 - queue drained 2026-09-15 "
             f"22:00 PT) (15)", failures)


def check_name_ambiguity(companies, failures):
    # deleted stale forms must not reappear
    for ticker, dead_name in sorted(RESOLVED_DUPLICATE_NAMES):
        for c in companies:
            if c.get("ticker") != ticker:
                continue
            for e in c.get("executives", []):
                if e.get("name") == dead_name:
                    fail(
                        f"resolved duplicate name reappeared ({ticker} "
                        f"{dead_name!r} {e.get('year')}) - the 2026-09-15 "
                        f"15:30 PT batch deleted this stale same-person "
                        f"double; do not reintroduce (14)",
                        failures,
                    )
    # adjudicated-distinct pairs must keep both rows
    for ticker, na, nb in sorted(ADJUDICATED_DISTINCT_NAME_PAIRS):
        names = {e.get("name") for c in companies
                 if c.get("ticker") == ticker
                 for e in c.get("executives", [])}
        for want in (na, nb):
            if want not in names:
                fail(
                    f"adjudicated-distinct person row missing ({ticker} "
                    f"{want!r}) - AJG 'Pat Gallagher' (J. Patrick Gallagher "
                    f"Jr., Chairman/CEO) and 'Patrick Gallagher' (Patrick M. "
                    f"Gallagher, EVP/COO since 2024) are different people; "
                    f"do not merge (14)",
                    failures,
                )
    # warning-only class screen
    for c in companies:
        by_year = {}
        for e in c.get("executives", []):
            by_year.setdefault(e.get("year"), {})[_norm_name(
                e.get("name"))] = e.get("name")
        for yr in sorted(by_year):
            keys = sorted(k for k in by_year[yr] if k)
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    a, b = keys[i], keys[j]
                    if a == b:
                        continue
                    ta, tb = a.split(), b.split()
                    prefix = a.startswith(b) or b.startswith(a)
                    first_tok = (ta[-1] == tb[-1] and ta[0] != tb[0]
                                 and (ta[0].startswith(tb[0])
                                      or tb[0].startswith(ta[0]))
                                 and min(len(ta[0]), len(tb[0])) >= 3)
                    mid_tok = (len(ta) != len(tb) and ta[0] == tb[0]
                               and ta[-1] == tb[-1]
                               and abs(len(ta) - len(tb)) <= 2)
                    if not (prefix or first_tok or mid_tok):
                        continue
                    na, nb = by_year[yr][a], by_year[yr][b]
                    pair = (c.get("ticker"),) + tuple(sorted((na, nb)))
                    if pair in {(t,) + tuple(sorted((x, y)))
                                for t, x, y in ADJUDICATED_DISTINCT_NAME_PAIRS}:
                        continue
                    tag = "known" if pair in KNOWN_NAME_PREFIX_PAIRS else "NEW"
                    print(
                        f"  warning: same-ticker same-year name-prefix pair "
                        f"({tag}, 14): {c.get('ticker')} {yr} "
                        f"{na!r} vs {nb!r} - triage via primary sources; "
                        f"never auto-merge")


# -- Section 16: PvP coverage metadata truthfulness ---------------------------
# (2026-09-21 07:30 PT): wave 6 expanded coverage 49->59 companies but left
# metadata.methodology's hand-typed "all 242 company-years passed" from
# wave 5 (the true total was 292 = 58x5 + GEV's 2). This section asserts the
# PvP metadata counts recount-exact and that the methodology prose carries
# the current total, so the wave-5 stale-count class cannot recur.
def check_pvp_metadata(failures):
    with open(PVP_JSON_PATH, encoding="utf-8") as f:
        pvp = json.load(f)
    cos = pvp.get("companies", {})
    meta = pvp.get("metadata", {})
    n_comp = len(cos)
    n_years = sum(len(c.get("years", [])) for c in cos.values())
    if meta.get("companies") != n_comp:
        fail(f"pvp metadata.companies={meta.get('companies')} != recount "
             f"{n_comp}", failures)
    if meta.get("company_years") != n_years:
        fail(f"pvp metadata.company_years={meta.get('company_years')} != "
             f"recount {n_years}", failures)
    method = meta.get("methodology", "")
    if f"all {n_years} company-years passed" not in method:
        fail(f"pvp methodology prose does not carry the current "
             f"{n_years} company-year total (stale-count drift)", failures)


# -- Section 17: aggregate_stats + sector_medians truthfulness ----------------
# (2026-09-29 15:30 PT): both were last computed by the 2026-08-14-era
# pipeline and never recomputed by any DQ batch, while Sept roster adds and
# CEO-anchor repairs changed company.total_compensation values. Found stale:
# all 11 sector medians (e.g. Real Estate stored $14,155,801 vs live
# $11,359,954; Industrials $18,141,012 vs $15,699,684), median_ceo_pay
# $16,715,485.5 vs $16,628,568, min_ceo_pay $100,000 vs $2.75 (XYZ Dorsey),
# total_companies 506 vs 518. These feed the "vs Sector Median" detail panel
# and the Sector Spread insight card. This section recounts them from the
# live company records with the pipeline's exact semantics, plus the
# verified-anchor coverage fields added by the same run (verified_anchors /
# documented_anchors / undocumented_anchors / verified_pct), so the
# stale-aggregate class cannot recur.
def _anchor_row_for(c):
    ceo, fy, tot = c.get("ceo_name", ""), c.get("fiscal_year"), c.get("total_compensation", 0)
    if not tot:
        return None
    rows = [e for e in c.get("executives", [])
            if e.get("name") == ceo and e.get("year") == fy]
    if not rows:
        rows = [e for e in c.get("executives", []) if e.get("total") == tot]
    return rows[0] if rows else None


def _is_verified_source(src):
    return bool(src) and (src.startswith("verified") or src.startswith("def14a_verified"))


def check_aggregate_stats(companies, meta, failures):
    ceo_pays = [c["total_compensation"] for c in companies
                if c.get("total_compensation", 0) > 0]
    worker_pays = [c["median_worker_pay"] for c in companies
                   if c.get("median_worker_pay") and c["median_worker_pay"] > 0]
    ratios = [c["pay_ratio"] for c in companies
              if c.get("pay_ratio") is not None and c["pay_ratio"] > 0]
    expect_agg = {
        "total_companies": len(companies),
        "companies_with_pay_ratio": len(ratios),
        "median_ceo_pay": int(statistics.median(ceo_pays)),
        "mean_ceo_pay": int(statistics.mean(ceo_pays)),
        "max_ceo_pay": max(ceo_pays),
        "min_ceo_pay": min(ceo_pays),
        "median_worker_pay": int(statistics.median(worker_pays)) if worker_pays else 0,
        "median_pay_ratio": int(statistics.median(ratios)) if ratios else 0,
    }
    agg = meta.get("aggregate_stats", {})
    for k, v in expect_agg.items():
        if agg.get(k) != v:
            fail(f"aggregate_stats.{k}={agg.get(k)!r} != live recount {v!r} "
                 f"(stale-aggregate class, 17)", failures)

    sector_pays = {}
    for c in companies:
        if c.get("total_compensation", 0) > 0:
            sector_pays.setdefault(c.get("sector", "Unknown"), []).append(c["total_compensation"])
    sector_cov = {}
    for c in companies:
        a = _anchor_row_for(c)
        if a is None:
            continue
        s = c.get("sector", "Unknown")
        r = sector_cov.setdefault(s, {"ver": 0, "doc": 0, "undoc": 0})
        src = a.get("_total_source") or ""
        if _is_verified_source(src):
            r["ver"] += 1
        elif a.get("_note"):
            r["doc"] += 1
        else:
            r["undoc"] += 1
    sm = meta.get("sector_medians", {})
    if set(sm.keys()) != set(sector_pays.keys()):
        fail(f"sector_medians sectors={sorted(sm.keys())} != live sectors "
             f"{sorted(sector_pays.keys())} (17)", failures)
    for s, p in sector_pays.items():
        e = sm.get(s, {})
        cov = sector_cov.get(s, {"ver": 0, "doc": 0, "undoc": 0})
        expect = {
            "median_ceo_pay": int(statistics.median(p)),
            "count": len(p),
            "min": min(p),
            "max": max(p),
            "verified_anchors": cov["ver"],
            "documented_anchors": cov["doc"],
            "undocumented_anchors": cov["undoc"],
            "verified_pct": round(100.0 * cov["ver"] / len(p), 1),
        }
        for k, v in expect.items():
            if e.get(k) != v:
                fail(f"sector_medians[{s}].{k}={e.get(k)!r} != live recount "
                     f"{v!r} (17)", failures)


# -- Section 4f: phantom-compensation-removed metadata + static fallback ----
# metadata.phantom_removed is the exact cumulative campaign total, seeded by
# the 2026-09-27 23:30 PT run from a git-blob computation over the 63
# DQ-labeled data-repair commits (2026-09-12 to 2026-09-27):
#   phantom_i = sum(parent exec totals) - sum(commit exec totals)
# Every figure in the iteration log's prose for those batches matches the
# blob computation to the dollar, so this is a recount, not an estimate.
# DQ batch scripts must increment the fields via hidden_files/phantom_record.py
# AND re-sync the js/app.js static fallback below — this section fails the
# commit if the fallback drifts from the metadata. Sibling guard
# scripts/check_phantom_delta_sync.py closes the other half: a staged
# compensation.json change that moves exec totals without bumping
# phantom_removed.batches (i.e. record_batch() was skipped) fails the commit.
def check_phantom_metadata(meta, failures):
    pr = meta.get("phantom_removed")
    if not isinstance(pr, dict):
        fail("metadata.phantom_removed missing or not a dict", failures)
        return
    for key in ("cumulative", "gross_removed", "restored", "batches"):
        v = pr.get(key)
        if not isinstance(v, int):
            fail(f"metadata.phantom_removed.{key}={v!r} not an int", failures)
    if not all(isinstance(pr.get(k), int) for k in ("cumulative", "gross_removed", "restored")):
        return
    if pr["cumulative"] != pr["gross_removed"] - pr["restored"]:
        fail(
            f"metadata.phantom_removed.cumulative={pr['cumulative']:,} != "
            f"gross_removed - restored = "
            f"{pr['gross_removed'] - pr['restored']:,}",
            failures,
        )
    if pr["gross_removed"] < 0 or pr["restored"] < 0 or pr["batches"] < 1:
        fail(
            f"metadata.phantom_removed has implausible values: "
            f"gross_removed={pr['gross_removed']}, restored={pr['restored']}, "
            f"batches={pr['batches']}",
            failures,
        )
    # static fallback truthfulness: the hand-typed fallback in js/app.js must
    # carry the live numbers
    repo_root = os.path.join(HERE, "..")
    path = os.path.join(repo_root, "js", "app.js")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        fail(f"phantom-metadata check: cannot read js/app.js: {e}", failures)
        return
    patterns = [
        f"${pr['cumulative']:,}",
        f"${pr['restored']:,}",
        f"{pr['batches']} re-verification batches",
        "dataq-phantom-block",
    ]
    for pat in patterns:
        if pat not in text:
            fail(
                f"phantom fallback drift in js/app.js: expected {pat!r} "
                f"(from metadata.phantom_removed) not found — sync the "
                f"static fallback to the JSON values before committing",
                failures,
            )


# -- Section 4g: repair-diffs.json truthfulness ------------------------------
# data/repair-diffs.json carries per-row before/after values for rows repaired
# by the DQ campaign (built by goal hidden_files/repair-diffs/
# build_repair_diffs.py, 2026-09-28). If a later DQ batch changes a diffed
# row's components, the "after" values go stale and mislead the diff view —
# this section fails the commit so the batch regenerates the file.
DIFF_FIELDS = ("salary", "bonus", "stock_awards", "option_awards",
               "non_equity_incentive", "pension_nqdc", "all_other", "total")


def check_repair_diffs(companies, failures):
    repo_root = os.path.join(HERE, "..")
    path = os.path.join(repo_root, "data", "repair-diffs.json")
    try:
        with open(path, encoding="utf-8") as f:
            diffs = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        fail(f"repair-diffs check: cannot parse data/repair-diffs.json: {e}", failures)
        return
    rows = diffs.get("rows")
    meta = diffs.get("meta", {})
    if not isinstance(rows, dict):
        fail("repair-diffs check: 'rows' missing or not a dict", failures)
        return
    if meta.get("rows_with_repair_diff") != len(rows):
        fail(
            f"repair-diffs check: meta.rows_with_repair_diff="
            f"{meta.get('rows_with_repair_diff')} != len(rows)={len(rows)}",
            failures,
        )
    live = {}
    for c in companies:
        t = c.get("ticker")
        for e in c.get("executives", []) or []:
            live[(t, e.get("name"), e.get("year"))] = e
    bad = 0
    for key, entry in rows.items():
        parts = key.split("|")
        if len(parts) != 3:
            fail(f"repair-diffs check: malformed key {key!r}", failures)
            bad += 1
            continue
        lk = (parts[0], parts[1], int(parts[2]) if parts[2].lstrip("-").isdigit() else parts[2])
        e = live.get(lk)
        if e is None:
            fail(f"repair-diffs check: key {key!r} resolves to no live row", failures)
            bad += 1
            continue
        if not isinstance(entry, dict):
            fail(f"repair-diffs check: entry for {key!r} not a dict", failures)
            bad += 1
            continue
        for field, pair in entry.items():
            if field not in DIFF_FIELDS or not isinstance(pair, list) or len(pair) != 2:
                fail(f"repair-diffs check: bad field entry {key!r}.{field}", failures)
                bad += 1
                continue
            live_v = e.get(field)
            live_v = live_v if isinstance(live_v, (int, float)) else 0
            if pair[1] != live_v:
                fail(
                    f"repair-diffs check: stale 'after' for {key!r}.{field}: "
                    f"diff says {pair[1]:,} but live row is {live_v:,} — "
                    f"regenerate via build_repair_diffs.py",
                    failures,
                )
                bad += 1
            if pair[0] == pair[1]:
                fail(f"repair-diffs check: no-op diff {key!r}.{field}", failures)
                bad += 1
            if bad > 10:
                fail("repair-diffs check: too many errors, stopping early", failures)
                return


# -- Section 18: peer-network section-desc copy truthfulness ---------------
# index.html's Compensation Peer Network section ships a hand-typed
# coverage sentence ("Covers N of the M tracked companies: <gaps> have no
# network node"). Nothing asserted it, so it drifted two roster batches
# (512->514->518) while ARES and VMRK joined the coverage gaps
# unannounced (found 2026-09-29 18:00 PT run). This section recounts node
# coverage from the live JSONs: covered = companies with a peer-network
# node, gaps = company tickers with no node. It fails the commit if the
# section-desc's "Covers N of the M tracked companies" phrase disagrees
# with the recount, or if any live gap ticker is not named in the
# section copy. (Section 10 already fails on NEW gap regressions and
# warns on the known gaps; this section only guards the prose copy.)
def check_network_section_desc(companies, failures):
    with open(PEER_JSON_PATH, encoding="utf-8") as f:
        peer = json.load(f)
    comp_tickers = {c.get("ticker") for c in companies}
    node_tickers = {n.get("ticker") for n in peer.get("nodes", [])}
    gaps = sorted(comp_tickers - node_tickers)
    n_cov = len(comp_tickers) - len(gaps)
    n_tot = len(comp_tickers)

    path = os.path.join(HERE, "..", "index.html")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        fail(f"network section-desc 18: cannot read index.html: {e}", failures)
        return
    start = text.find('id="peer-network-section"')
    seg = text[start:start + 2500] if start >= 0 else ""
    mat = re.search(r"Covers (\d+) of the (\d+) tracked companies", seg)
    if not mat:
        fail("network section-desc 18: peer-network section has no "
             "'Covers N of the M tracked companies' copy", failures)
        return
    if int(mat.group(1)) != n_cov or int(mat.group(2)) != n_tot:
        fail(f"network section-desc 18 drift: copy says Covers "
             f"{mat.group(1)} of {mat.group(2)}, live recount is "
             f"{n_cov} of {n_tot} (gaps: {', '.join(gaps)}); sync "
             f"index.html before committing", failures)
    for g in gaps:
        if not re.search(r"\b" + re.escape(g) + r"\b", seg):
            fail(f"network section-desc 18 drift: gap ticker {g} not named "
                 f"in the section copy (gaps: {', '.join(gaps)}); sync "
                 f"index.html before committing", failures)


# -- Section 19: extractor-fingerprint cross-sector queue -------------------
# The sweep extractor's false-positive fingerprint is a fixed set of absurd
# cross-sector targets (documented across the 2026-09-30 batch-2/batch-3
# repairs: GIS, COF, PFG, BLK, STT, CHTR, NDAQ, PSA, WM, KMI, IP, TGT, FRT,
# HSY, PG, CVX, MSFT). Batch-3's "GIS appears as a target 0 times" claim
# was FALSE (full-universe recount 2026-10-01: 173 GIS-citers, 91 COF-citers)
# because the batch-3 scan only covered thin sources.
#
# FINGERPRINT_TARGETS lives in mark_verified_cross_sector_20261001.py
# (imported above; single source of truth). This section lists queued
# edges where a fingerprint target is cited by a source outside the
# target's home sectors -- the review queue for future fingerprint-repair
# batches. Edges verified filing-verbatim by the 2026-09-30/10-01 repair
# series are marked in metadata.verified_cross_sector (source, target,
# filing, batch) and excluded from the pending count; the marks are
# enforced exact here: stale marks, drifted marks, and unmarked
# repaired-source edges are hard failures, so the queue can never again
# conflate "reviewed genuine" with "pending review".


def check_fingerprint_queue(failures):
    with open(PEER_JSON_PATH, encoding="utf-8") as f:
        peer = json.load(f)
    sectors = {n.get("ticker"): n.get("sector") for n in peer.get("nodes", [])}
    edge_pairs = {(e.get("source"), e.get("target"))
                  for e in peer.get("edges", [])}
    offenders = []
    for e in peer.get("edges", []):
        tgt = e.get("target")
        home = FINGERPRINT_TARGETS.get(tgt)
        if not home:
            continue
        src, ssec = e.get("source"), sectors.get(e.get("source"))
        if ssec not in home:
            offenders.append((src, ssec, tgt, sectors.get(tgt)))
    offender_pairs = sorted({(s, t) for s, _, t, _ in offenders})

    verified_meta = peer.get("metadata", {}).get("verified_cross_sector", [])
    for v in verified_meta:
        if not all(k in v for k in ("source", "target", "filing", "batch")):
            fail(f"verified_cross_sector entry missing keys: {v}", failures)
    marked = {(v.get("source"), v.get("target")) for v in verified_meta}
    marked_live = sorted(marked & set(edge_pairs))
    # (a) stale marks: no such edge exists anymore
    for v in verified_meta:
        if (v.get("source"), v.get("target")) not in edge_pairs:
            fail(f"verified_cross_sector mark {v.get('source')}->"
                 f"{v.get('target')} has no such edge (stale mark; "
                 f"re-run the marking script)", failures)
    # (b) drift: marked edge no longer matches the queue pattern
    offender_set = set(offender_pairs)
    for s, t in sorted(set(marked_live) - offender_set):
        fail(f"verified_cross_sector mark {s}->{t} no longer matches the "
             f"cross-sector fingerprint pattern (sector/table changed?) - "
             f"remove it", failures)
    # (c) unmarked repaired-source edges: a queued edge from a fully
    # repaired source (outbound set == the documented repair filing)
    # must be marked; otherwise a future batch re-repairs verified work.
    repair_map = build_repair_map()
    src_filings = {}
    for e in peer.get("edges", []):
        src_filings.setdefault(e.get("source"), set()).add(e.get("filing"))
    unmarked = []
    for s, t in offender_pairs:
        if (s, t) in marked:
            continue
        if s in repair_map and src_filings.get(s) == {repair_map[s][1]}:
            unmarked.append(f"{s}->{t}")
    if unmarked:
        fail(f"{len(unmarked)} queued cross-sector edges from fully-repaired "
             f"sources lack verified_cross_sector marks "
             f"(e.g. {', '.join(unmarked[:8])}) - run "
             f"scripts/mark_verified_cross_sector_20261001.py", failures)

    pending = [p for p in offender_pairs if p not in marked]
    n_verified = len(set(marked_live) & offender_set)
    if not pending and not n_verified:
        print("  fingerprint queue 19: clean (0 cross-sector fingerprint "
              "edges)")
        return
    show = ", ".join(f"{s}->{t}" for s, t in pending[:15])
    suffix = f" (+{len(pending) - 15} more)" if len(pending) > 15 else ""
    print(f"  warning: fingerprint queue 19: {len(pending)} cross-sector "
          f"fingerprint-target edges pending primary-source review: {show}"
          f"{suffix}; {n_verified} verified-genuine (filing-verbatim, "
          f"marked)")


def check_available_years_proxy_fy(companies, failures):
    """Section 20: available_years must be descending; proxy_fiscal_year
    must equal max(available_years) (the source filing's fiscal year,
    which is the CSV-export fallback for exec rows missing year)."""
    bad_order, bad_proxy = [], []
    for c in companies:
        y = c.get("available_years")
        if not y:
            continue
        if y != sorted(y, reverse=True):
            bad_order.append((c.get("ticker"), list(y)))
        pf = c.get("proxy_fiscal_year")
        if pf is not None and pf != max(y):
            bad_proxy.append((c.get("ticker"), pf, max(y)))
    if bad_order:
        show = ", ".join(f"{t}={y}" for t, y in bad_order[:10])
        if len(bad_order) > 10:
            show += f" (+{len(bad_order) - 10} more)"
        fail(f"available_years not descending at {len(bad_order)}: {show} "
             f"(20)", failures)
    if bad_proxy:
        show = ", ".join(f"{t}={pf}->want {m}" for t, pf, m in bad_proxy[:10])
        if len(bad_proxy) > 10:
            show += f" (+{len(bad_proxy) - 10} more)"
        fail(f"proxy_fiscal_year != max(available_years) at "
             f"{len(bad_proxy)}: {show} (20)", failures)


# -- Section 21: top-level metadata duplicate parity + README peer-network
#     headline parity (2026-10-11 22:00 PT; company-count prefix added
#     2026-10-12 15:30 PT) ------------------------------------------------
# New failure-mode class: hand-typed copies that live NEXT TO a
# guard-verified value but are never themselves walked by a guard.
# (1) metadata.verified_total (top-level) drifted to 7046 while the
# recount-exact data_quality.verified_total was 7045 — the fossil already
# misled three runs' iteration-log prose (2026-10-11 11:30/15:30/18:02 PT).
# (2) metadata.total_neos / metadata.companies_with_executives are
# unchecked duplicates of section-1 recounts. (3) README.md's intro
# headline ("923 peer network nodes, 7,046 compensation benchmarking
# edges") sat stale since the 2026-10-05 batch-22 build (live 1,040 /
# 7,739) — section 10 guards the peer JSON, section 4 guards
# compensation copy, nobody walked this line.
# 2026-10-12 15:30 PT: the same class, incompletely covered. The 2026-10-11
# fix asserted only the nodes/edges suffix of the intro clause; the
# "518 companies" PREFIX of the very same sentence was never walked.
# Negative-tested: rewriting the intro to "519 companies" trips no guard
# (section 21's suffix substring still matches; the provenance-census
# guard's S2 trips only when the census literals themselves move, which a
# sloppy intro edit does not). A roster add that updates the census but
# misses the intro would ship a lying headline with every guard green.
# The assertion now covers the full clause: company count + nodes + edges.
# 2026-11-30 14:30 PT (646th review): the same class, STILL incompletely
# covered. Three metadata-level mirrors of metadata.aggregate_stats
# (mean_ceo_pay 329,481,099, median_ceo_pay 17,188,658, median_worker_pay
# 82,463) sat stale against the guard-verified aggregate_stats values
# (331,085,716 / 17,499,399 / 82,819) while section 17 passed, because
# section 17 recounts aggregate_stats only and section 21 never walked
# the eight metadata-level duplicates. The 645th synced them by hand;
# this extension asserts all eight mirrors equal aggregate_stats, so a
# future aggregate drift fails the commit instead of shipping stale
# metadata. Section 17 pins aggregate_stats to the live recount, so the
# parity check transitively pins the mirrors to live data too.
def check_top_level_duplicate_parity(companies, meta, failures):
    n = sum(len(c.get("executives", [])) for c in companies)
    dq = meta.get("data_quality", {})
    vt = dq.get("verified_total")
    if meta.get("verified_total") != vt:
        fail(f"duplicate parity 21: metadata.verified_total="
             f"{meta.get('verified_total')} != data_quality.verified_total="
             f"{vt} (recount-exact per section 3b) -- sync the top-level "
             f"mirror to the guard-verified value", failures)
    if meta.get("total_neos") != n:
        fail(f"duplicate parity 21: metadata.total_neos="
             f"{meta.get('total_neos')} != live exec-row recount {n} -- "
             f"sync or drop the duplicate", failures)
    n_cwe = sum(1 for c in companies if c.get("executives"))
    if meta.get("companies_with_executives") != n_cwe:
        fail(f"duplicate parity 21: metadata.companies_with_executives="
             f"{meta.get('companies_with_executives')} != recount {n_cwe} -- "
             f"sync or drop the duplicate", failures)
    # aggregate_stats mirrors: the eight scalars duplicated at metadata
    # level must equal their guard-verified aggregate_stats counterparts
    # (section 17 recounts aggregate_stats from live company records).
    agg = meta.get("aggregate_stats", {})
    for key in ("total_companies", "companies_with_pay_ratio",
                "median_ceo_pay", "mean_ceo_pay", "max_ceo_pay",
                "min_ceo_pay", "median_worker_pay", "median_pay_ratio"):
        if meta.get(key) != agg.get(key):
            fail(f"duplicate parity 21: metadata.{key}="
                 f"{meta.get(key)!r} != aggregate_stats.{key}="
                 f"{agg.get(key)!r} (recount-exact per section 17) -- "
                 f"sync the metadata-level mirror to aggregate_stats",
                 failures)
    # README intro peer-network headline must carry the live counts —
    # the FULL clause: roster company count, then nodes, then edges.
    with open(PEER_JSON_PATH, encoding="utf-8") as f:
        peer = json.load(f)
    nn = len(peer.get("nodes", []))
    ne = len(peer.get("edges", []))
    n_companies = len(companies)
    want = (f"{n_companies:,} companies, {nn:,} peer network nodes, "
            f"{ne:,} compensation benchmarking edges")
    path = os.path.join(HERE, "..", "README.md")
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        fail(f"duplicate parity 21: cannot read README.md: {e}", failures)
        return
    if want not in text:
        fail(f"duplicate parity 21: README intro peer-network headline drift "
             f"-- expected {want!r} (live peer-network.json recount); sync "
             f"README.md before committing", failures)


def main():
    failures = []
    with open(JSON_PATH, encoding="utf-8") as f:
        data = json.load(f)

    companies = data["companies"]
    n = sum(len(c.get("executives", [])) for c in companies)
    meta = data.get("metadata", {})

    # 1. headline counts
    if meta.get("total_neo_records") != n:
        fail(f"total_neo_records={meta.get('total_neo_records')} != recount {n}", failures)
    if meta.get("total_executives") != n:
        fail(f"total_executives={meta.get('total_executives')} != recount {n}", failures)

    # 2. title coverage
    title_gaps = sum(
        1 for c in companies for e in c.get("executives", []) if not e.get("title")
    )
    expect_tc = f"{n - title_gaps}/{n}"
    if meta.get("title_coverage") != expect_tc:
        fail(f"title_coverage={meta.get('title_coverage')!r} != {expect_tc!r}", failures)

    # 3. DQ-repair freshness convention (2026-09-20 06:00 run): the footer
    # "Last repair" reads metadata.last_dq_repair; every DQ batch script must
    # set both top-level last_updated and metadata.last_dq_repair to the run
    # date, so the footer can never lag a batch by a day again.
    ymd = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    dqr = meta.get("last_dq_repair")
    if not (isinstance(dqr, str) and ymd.match(dqr)):
        fail(f"metadata.last_dq_repair={dqr!r} not a ymd date", failures)
    else:
        top = data.get("last_updated")
        if isinstance(top, str) and ymd.match(top) and dqr > top:
            fail(
                f"metadata.last_dq_repair={dqr} is later than top-level "
                f"last_updated={top}",
                failures,
            )

    # 3b. audit buckets vs record-level _total_source (count by canonical key so
    # raw and normalized spellings of the same label bucket together)
    src_counts = Counter()
    unlabeled = 0
    for c in companies:
        for e in c.get("executives", []):
            src = e.get("_total_source")
            if src is None:
                unlabeled += 1
            else:
                src_counts[canon(src)] += 1
    if unlabeled:
        fail(f"{unlabeled} exec rows missing _total_source", failures)
    unknown = [s for s in src_counts if s not in set(LABEL_TO_KEY.values())]
    if unknown:
        fail(f"unknown _total_source labels not in LABEL_TO_KEY: {unknown}", failures)

    for block_name in ("data_quality", "data_quality_detailed"):
        block = meta.get(block_name)
        if not isinstance(block, dict):
            fail(f"metadata.{block_name} missing or not a dict", failures)
            continue
        for key in set(LABEL_TO_KEY.values()):
            if key in block and block[key] != src_counts.get(key, 0):
                fail(
                    f"{block_name}.{key}={block[key]} != recount {src_counts.get(key, 0)}",
                    failures,
                )
        # verified_total convention: verified + all DEF14A buckets
        want_vt = sum(src_counts.get(key, 0) for key in VERIFIED_KEYS)
        if block.get("verified_total") != want_vt:
            fail(
                f"{block_name}.verified_total={block.get('verified_total')} "
                f"!= {want_vt}",
                failures,
            )
        bucket_sum = sum(
            v for k, v in block.items() if isinstance(v, int) and k not in SUM_EXCLUDED
        )
        if bucket_sum != n:
            fail(f"{block_name} bucket sum={bucket_sum} != {n}", failures)

    # 4. static-copy truthfulness: README.md / index.html / js/app.js static
    #    fallbacks must carry the live headline numbers from data_quality
    dq = meta.get("data_quality", {})
    check_static_copy(
        n,
        dq.get("verified_total"),
        dq.get("rounding"),
        # recomputed key is dropped from data_quality when the bucket hits 0
        # (Sep 10 2026) — absence means 0, same convention as the dataq modal
        dq.get("recomputed", 0),
        dq.get("component_mismatch"),
        failures,
    )

    # 4b. dataq-modal truthfulness: the methodology modal's hand-typed
    #     taxonomy-decision count and audit date must match the live JSON
    check_dataq_modal_truthfulness(companies, meta, failures)

    # 4d. dataq-modal live-block fallbacks: the pay-ratio, transitions, and
    #     title-artifacts static fallbacks must carry the live recounts
    check_dataq_modal_live_blocks(companies, failures)

    # 4f. phantom-removed campaign counter: metadata integers consistent and
    #     the modal's static fallback carries the same numbers
    check_phantom_metadata(meta, failures)

    # 4g. repair-diffs.json: every entry's "after" values must equal the live
    #     dataset (a DQ batch that changes a diffed row must regenerate the
    #     file via goal hidden_files/repair-diffs/build_repair_diffs.py),
    #     every key must resolve to a live row, and the meta count must match.
    check_repair_diffs(companies, failures)

    # 4c. metadata.description self-consistency: the JSON's own headline copy
    check_json_description(n, meta, failures)

    # 4e. header company-count badge: the no-JS fallback in index.html must
    #     carry the live metadata.total_companies (drifted 512->514->518
    #     across three roster batches before this check existed)
    check_header_company_badge(companies, meta, failures)

    # 5. company-level aggregate recount: total_neo_compensation must equal
    #    the sum of exec totals for the company's primary fiscal_year, and
    #    neo_count must equal the number of exec records for that year.
    #    History: the 2026-09-12 10:00 DQ batch repaired exec rows
    #    (PNC Parsley 5,311,019 -> 8,881,019; LULU Frank 8,814,478 ->
    #    4,407,239) without refreshing these aggregates, leaving stale
    #    company totals on the live site until this section was added.
    for c in companies:
        fy = c.get("fiscal_year")
        if not fy:
            continue
        rows = [e for e in c.get("executives", []) if e.get("year") == fy]
        want_total = sum((e.get("total") or 0) for e in rows)
        stored_total = c.get("total_neo_compensation")
        if stored_total is not None and stored_total != want_total:
            fail(
                f"{c.get('ticker')}: total_neo_compensation={stored_total:,} != "
                f"sum of FY{fy} exec totals {want_total:,} — refresh the "
                f"company aggregate after any exec-row repair",
                failures,
            )
        stored_count = c.get("neo_count")
        if stored_count is not None and stored_count != len(rows):
            fail(
                f"{c.get('ticker')}: neo_count={stored_count} != "
                f"{len(rows)} exec records for FY{fy}",
                failures,
            )

    # 6. CEO name/total pairing: the displayed (ceo_name, total_compensation)
    #    pair must correspond to a real SCT row for the named person (any
    #    available year — CEO transitions legitimately pair the current CEO
    #    with their latest SCT total, e.g. TMUS/SWKS/CCI FY2025 rows).
    #    Last-name fuzzy match tolerates middle-initial variants
    #    ("David Gitlin" vs "David L. Gitlin", CARR).
    def _last(n):
        n = re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", (n or "").lower()).strip()
        parts = re.findall(r"[a-z]+", n)
        return parts[-1] if parts else ""

    for c in companies:
        cname = c.get("ceo_name")
        stored = c.get("total_compensation")
        if not cname or stored is None:
            continue
        cl = _last(cname)
        paired = [
            e for e in c.get("executives", [])
            if e.get("total") == stored
            and cl
            and (cl in _last(e.get("name")) or _last(e.get("name")) in cl)
        ]
        if not paired:
            fail(
                f"{c.get('ticker')}: no SCT row pairs ceo_name={cname!r} "
                f"with total_compensation={stored:,} — the displayed CEO pay "
                f"must be a real SCT row for the named person",
                failures,
            )

    # 6b. CEO title-awareness: the paired SCT row's title must not indicate a
    #     non-CEO role. History: 2026-09-13 06:00 PT batch found four anchors
    #     paired with the wrong person's SCT total that section 6 could not catch:
    #     NKE Matthew Friend ("Executive Vice President and Chief Financial
    #     Officer"), GE Russell Stokes ("SVP, Former CEO Engines & Services" - a
    #     segment title), HOLX Karleen Oberton ("Chief Financial Officer"), PSA
    #     Thomas S. Boyle ("Chief Operating Officer"). A C-suite title that is not
    #     CEO, or a "Former CEO <segment>" title, fails the commit. A paired title
    #     with no CEO token at all (e.g. "President", "Chairman" - legitimate at
    #     some companies) is printed as a warning for human review but does not
    #     fail, since the top job is not always titled CEO.
    NON_CEO_CX = re.compile(
        r"chief (financial|operating|legal|accounting|investment|commercial|people|"
        r"technology|marketing|administrative|strategy|risk|information|"
        r"human resources) officer",
        re.I,
    )
    SEGMENT_FORMER_CEO = re.compile(r"\bformer ceo [a-z]", re.I)
    CEO_TOKEN = re.compile(r"chief executive officer|\bceo\b", re.I)
    for c in companies:
        cname = c.get("ceo_name")
        stored = c.get("total_compensation")
        if not cname or stored is None:
            continue
        cl = _last(cname)
        paired = [
            e for e in c.get("executives", [])
            if e.get("total") == stored
            and cl
            and (cl in _last(e.get("name")) or _last(e.get("name")) in cl)
        ]
        for e in paired:
            t = e.get("title") or ""
            if NON_CEO_CX.search(t):
                fail(
                    f"{c.get('ticker')}: CEO-paired row {e.get('name')!r} "
                    f"({e.get('year')}) has non-CEO C-suite title {t!r} — the "
                    f"headline CEO pay must belong to the company CEO (6b)",
                    failures,
                )
            elif SEGMENT_FORMER_CEO.search(t):
                fail(
                    f"{c.get('ticker')}: CEO-paired row {e.get('name')!r} "
                    f"({e.get('year')}) has segment-qualified title {t!r} — "
                    f"\"Former CEO <segment>\" is not the company CEO (6b)",
                    failures,
                )
            elif not CEO_TOKEN.search(t):
                print(
                    f"  warning: {c.get('ticker')}: CEO-paired row "
                    f"{e.get('name')!r} ({e.get('year')}) title {t!r} carries no "
                    f"CEO token — human review advised (6b)"
                )
    # 7. NEO name/title hygiene: the 2026-09-13 02:00 PT batch repaired three
    #    parser-artifact classes (REGN " Board co-Chair" footnote suffix in
    #    names + ceo_name, REG " East/West Region" labels in names, and the
    #    title stray-comma class " and, " / "Vice, President" / "Senior,
    #    Vice"). None of these strings can occur in a genuine SCT name or
    #    title, so any recurrence is a parser regression - fail the commit.
    #    History: 2026-09-13 02:00 PT run added section 7 after repairing
    #    12 name rows + 1 ceo_name + 151 title rows across the full file.
    #    History: 2026-09-13 06:00 PT run extended section 7 with the trailing
    #    footnote-digit name class (MLM "Petro 7"), the residual "Executive
    #    Vice, " stray-comma class (22 rows), and the missing-space title joins
    #    ("FinancialOfficer", "andPresident", ...) after repairing 9 + 22 + 46 rows.
    #    History: 2026-09-13 10:00 PT run extended section 7 with the org-label
    #    name class (LHX "Missile Solutions" / "Mission Systems" / "Spectrum
    #    Dominance" were division labels parsed as NEO names; repaired to the
    #    real NEOs) plus a warning-class tripwire for All Other Compensation
    #    subtables masquerading as SCT rows (APH 2025/2023: salary collapsed to
    #    benefits-scale dollars while the same person's adjacent-year SCT total
    #    is >10x larger). The tripwire is a warning, not a failure: genuine
    #    stubs (EG Andrade 2025 partial-year) and genuine $0-comp years (TSLA
    #    Musk 2022-2024) share the salary/total shape but are confirmed in
    #    their filings, so a hard fail would reject truth.
    NAME_SUFFIX_ARTIFACTS = (" Board co-Chair", " East Region", " West Region")
    ORG_LABEL_ARTIFACTS = ("Missile Solutions", "Mission Systems",
                           "Spectrum Dominance")
    TITLE_COMMA_ARTIFACTS = (" and, ", "Vice, President", "Senior, Vice",
                             "Executive Vice, ", "Chief, Executive")
    # comma directly followed by an uppercase letter with no space: no genuine
    # SCT name/title is typeset this way. Catches 'Guldner,Former' (PNW) and
    # the ',Alphabet'/ ',Google' / ',Chief' joins.
    MISSING_SPACE_AFTER_COMMA = re.compile(r",[A-Z]")
    NAME_FOOTNOTE_DIGITS = re.compile(r" \d+(, \d+)*$")
    TITLE_MISSING_SPACE = (
        "FinancialOfficer", "ExecutiveOfficer", "VicePresident", "andPresident",
        "Presidentand", "CommercialOfficer", "Presidentof", "andAdministrative",
        "Officerand", "andCEO", "andTechnology", "andGeneral", "andBest",
        "ChiefRevenue", "ChiefInvestment", "MedicalEssentials", "BioPharmaSystems",
        "InterventionalSegment", "PresidentInternational", "andSupply",
        "ChainSolutions", "asof July",
    )
    # percentage bleed: a pct figure followed by a name fragment can never be
    # a genuine SCT title (ORLY 'Chief Executive Officer 100 % Brent G').
    TITLE_PERCENT_BLEED = re.compile(r"\d+\s*%\s+[A-Za-z]")
    # committee-code bleed: 'EC (Chair)'-style codes come from the
    # board-committee table, never an SCT title cell (PPL 2023-2025).
    TITLE_COMMITTEE_BLEED = re.compile(r"\b[A-Z]{2,5}\s*\(Chair\)")
    # division labels parsed as NEO names that cannot be resolved offline;
    # warning-only (7d). The LHX class above stays a hard fail. Both known
    # members (UHS 2023 'Behavioral Health', STLD 2023 'Flat Roll Steel')
    # were resolved 2026-09-15 14:00 PT via the browser path (Peterson/Graham
    # verified against SEC Form 4, Becker's, the STLD proxy NEO list, and the
    # company bios); the tuple is kept as the tripwire for future classes.
    ORG_LABEL_UNRESOLVED = ()
    # History: 2026-09-15 18:00 PT added NAME_ROLE_FRAGMENT after repairing
    # the 3 MTD rows ('Richard Wong Head of Asia and Pacific' -> 'Richard
    # Wong'). Role language merged into the name field can never be part of
    # a genuine SCT name - hard fail on any recurrence.
    NAME_ROLE_FRAGMENT = re.compile(
        r"\b(Head of|President of|CEO of|CFO of|COO of|CTO of|"
        r"and (CEO|CFO|COO|CTO|CHRO|CLO|GC|VP))\b")
    # History: 2026-09-15 18:00 PT added NAME_TITLE_GLUE after repairing
    # GNRC 2025 ('Raj Kanuru VP' -> 'Raj Kanuru'). A name field ending in a
    # title token ('Cooper Werner VP', 'Frank PelzerFormer VP',
    # 'Brad DelcoCFO', 'John KuhlowCFO, CAO') means the title was split
    # across the name/title cell boundary.
    # History: 2026-09-15 22:00 PT drained the 5 known FFIV/JBHT tuples
    # after DEF 14A SCT re-reads pinned the exact split points (VM egress
    # recovered). Names and titles rejoined as filed ('Cooper Werner',
    # 'John Maddison', 'Frank Pelzer', 'Brad Delco', 'John Kuhlow'); all
    # numeric fields asserted byte-identical. The allowlist is empty by
    # design: any name/title-glue match now fails the commit.
    NAME_TITLE_GLUE = re.compile(
        r"\b(VP|CFO|CEO|COO|CTO|CAO|CIO|CHRO|GC|CLO|Former)\s*$|"
        r",\s*(?!(II|III|IV|V|Jr\.?|Sr\.?)$)[A-Z]{2,4}$")
    KNOWN_NAME_TITLE_GLUE = set()
    for c in companies:
        cn = c.get("ceo_name") or ""
        # distinct person-name set for the 7c embedded-name bleed check
        company_person_names = {
            e.get("name") for e in c.get("executives", []) if e.get("name")
        }
        for suf in NAME_SUFFIX_ARTIFACTS:
            if cn.endswith(suf):
                fail(
                    f"{c.get('ticker')}: ceo_name={cn!r} carries parser "
                    f"artifact suffix {suf!r} (section 7)",
                    failures,
                )
        if NAME_FOOTNOTE_DIGITS.search(cn):
            fail(
                f"{c.get('ticker')}: ceo_name={cn!r} carries trailing SCT "
                f"footnote digit(s) (section 7)",
                failures,
            )
        if MISSING_SPACE_AFTER_COMMA.search(cn):
            fail(
                f"{c.get('ticker')}: ceo_name={cn!r} carries missing-space-"
                f"after-comma artifact (section 7)",
                failures,
            )
        if cn in ORG_LABEL_ARTIFACTS:
            fail(
                f"{c.get('ticker')}: ceo_name={cn!r} is a division/org label, "
                f"not a person (section 7)",
                failures,
            )
        for e in c.get("executives", []):
            nm = e.get("name") or ""
            for suf in NAME_SUFFIX_ARTIFACTS:
                if nm.endswith(suf):
                    fail(
                        f"{c.get('ticker')} {e.get('year')}: exec name={nm!r} "
                        f"carries parser artifact suffix {suf!r} (section 7)",
                        failures,
                    )
            if nm in ORG_LABEL_ARTIFACTS:
                fail(
                    f"{c.get('ticker')} {e.get('year')}: exec name={nm!r} is a "
                    f"division/org label, not a person (section 7)",
                    failures,
                )
            if NAME_FOOTNOTE_DIGITS.search(nm):
                fail(
                    f"{c.get('ticker')} {e.get('year')}: exec name={nm!r} "
                    f"carries trailing SCT footnote digit(s) (section 7)",
                    failures,
                )
            if NAME_ROLE_FRAGMENT.search(nm):
                fail(
                    f"{c.get('ticker')} {e.get('year')}: exec name={nm!r} "
                    f"carries a role fragment (section 7) - the 2026-09-15 "
                    f"18:00 PT batch repaired the MTD class offline; nothing "
                    f"genuine can match",
                    failures,
                )
            if NAME_TITLE_GLUE.search(nm):
                key = (c.get("ticker"), nm)
                tag = "known" if key in KNOWN_NAME_TITLE_GLUE else "NEW"
                print(f"  warning: name/title cell-boundary split ({tag}, "
                      f"7): {c.get('ticker')} {e.get('year')} name={nm!r} - "
                      f"see title_split_artifact_queue_20260915_1800.md")
                if key not in KNOWN_NAME_TITLE_GLUE:
                    fail(
                        f"new name/title-glue artifact: {c.get('ticker')} "
                        f"{nm!r} (section 7)",
                        failures,
                    )
            ti = e.get("title") or ""
            for pat in TITLE_COMMA_ARTIFACTS:
                if pat in ti:
                    fail(
                        f"{c.get('ticker')} {e.get('year')} "
                        f"{nm!r}: title={ti!r} carries stray-comma artifact "
                        f"{pat!r} (section 7)",
                        failures,
                    )
            for pat in TITLE_MISSING_SPACE:
                if pat in ti:
                    fail(
                        f"{c.get('ticker')} {e.get('year')} "
                        f"{nm!r}: title={ti!r} carries missing-space artifact "
                        f"{pat!r} (section 7)",
                        failures,
                    )
            if MISSING_SPACE_AFTER_COMMA.search(nm) or MISSING_SPACE_AFTER_COMMA.search(ti):
                fail(
                    f"{c.get('ticker')} {e.get('year')} "
                    f"{nm!r}: name/title carries missing-space-after-comma "
                    f"artifact: title={ti!r} (section 7)",
                    failures,
                )
            # unbalanced parens in a NAME can never be genuine SCT text -
            # the 2026-09-13 22:00 PT batch repaired the INVH dangling-paren
            # split class (16 rows: name="Dallas B. Tanner (",
            # "Charles D. Young (Former"). Fail the commit on recurrence.
            if nm.count("(") != nm.count(")"):
                fail(
                    f"{c.get('ticker')} {e.get('year')}: exec name={nm!r} "
                    f"has unbalanced parentheses - dangling-paren split "
                    f"artifact (section 7)",
                    failures,
                )
            # unbalanced parens in a TITLE are warning-only: TAP 2025
            # "CEO of our Company (currently" is a genuine truncation whose
            # full wording needs the filing to repair, so a hard fail would
            # block the commit on an unrepaired-but-known row.
            if ti.count("(") != ti.count(")"):
                print(
                    f"  warning: {c.get('ticker')} {e.get('year')} "
                    f"{nm!r}: title={ti!r} has unbalanced parentheses - "
                    f"truncation artifact, verify wording vs DEF 14A (7)"
                )
            # 7c. title-bleed artifacts (fail): the 2026-09-14 02:00 PT batch
            #     repaired three title-cell bleed classes. None can occur in a
            #     genuine SCT title cell, so any recurrence is a parser
            #     regression - fail the commit.
            #     (a) honorific suffix ': Mr' (UHS 10 rows, footnote artifact);
            #     (b) percentage + name-fragment bleed, e.g. 'Chief Executive
            #         Officer 100 % Brent G' (ORLY);
            #     (c) another NEO's name embedded in the title, e.g. BG 2025
            #         'Chief Executive Officer, and John Neppl, Chief
            #         Financial Officer' (GPC 2025 same class).
            if ti.endswith((": Mr", ": Ms", ": Mrs", ": Dr")):
                fail(
                    f"{c.get('ticker')} {e.get('year')} "
                    f"{nm!r}: title={ti!r} carries honorific-suffix bleed "
                    f"artifact (section 7c)",
                    failures,
                )
            if TITLE_PERCENT_BLEED.search(ti):
                fail(
                    f"{c.get('ticker')} {e.get('year')} "
                    f"{nm!r}: title={ti!r} carries percentage/name-fragment "
                    f"bleed artifact (section 7c)",
                    failures,
                )
            # committee-membership bleed: board-committee codes like
            # 'EC (Chair), PCC, SC (Chair)' (PPL Sorgi 2023-2025, repaired
            # 2026-09-14 02:00) come from the committee table, never an SCT
            # title cell.
            if TITLE_COMMITTEE_BLEED.search(ti):
                fail(
                    f"{c.get('ticker')} {e.get('year')} "
                    f"{nm!r}: title={ti!r} carries board-committee "
                    f"membership bleed artifact (section 7c)",
                    failures,
                )
            for other in company_person_names:
                if (not other or other == nm
                        or other in ORG_LABEL_ARTIFACTS
                        or other in ORG_LABEL_UNRESOLVED):
                    continue
                if re.search(r"(?<![A-Za-z.])" + re.escape(other)
                             + r"(?![A-Za-z.])", ti, re.I):
                    fail(
                        f"{c.get('ticker')} {e.get('year')} "
                        f"{nm!r}: title={ti!r} embeds another NEO's name "
                        f"{other!r} - title-bleed artifact (section 7c)",
                        failures,
                    )
                    break
        # 7d. unresolved org-label names (warning only): division labels
        #     parsed as NEO names whose real person cannot be recovered
        #     offline. 2026-09-15 14:00 PT: the queue is empty - UHS 2023
        #     'Behavioral Health' -> Matthew J. Peterson and STLD 2023
        #     'Flat Roll Steel' -> Christopher A. Graham, both verified via
        #     the browser path (no EDGAR re-read needed). The LHX class
        #     (repaired 2026-09-13 10:00) stays a hard fail in
        #     ORG_LABEL_ARTIFACTS.
        for e in c.get("executives", []):
            if (e.get("name") or "") in ORG_LABEL_UNRESOLVED:
                print(
                    f"  warning: {c.get('ticker')} {e.get('year')}: exec "
                    f"name={e.get('name')!r} is a division label, not a "
                    f"person - real NEO name needs DEF 14A re-read (7d)"
                )
        if cn.count("(") != cn.count(")"):
            fail(
                f"{c.get('ticker')}: ceo_name={cn!r} has unbalanced "
                f"parentheses (section 7)",
                failures,
            )

    # 7b. All-Other-Compensation-subtable tripwire (warning only): an SCT row
    #     whose salary and total are both stub-scale while the same person has
    #     another year at the same company with a >10x larger SCT total is the
    #     signature of the 2026-09-13 APH corruption (footnote subtable parsed
    #     as SCT rows). Genuine partial-year stubs (EG Andrade 2025) have no
    #     adjacent full year to trip the >10x clause, and genuine $0-comp
    #     years (TSLA Musk 2022-2024) are the expected residual hits — both
    #     confirmed in their filings, so this stays a warning, not a failure.
    person_totals = {}
    for c in companies:
        for e in c.get("executives", []):
            person_totals.setdefault((c.get("ticker"), e.get("name")), []).append(
                e.get("total") or 0
            )
    for c in companies:
        for e in c.get("executives", []):
            sal = e.get("salary") or 0
            tot = e.get("total") or 0
            if sal < 25000 and tot < 250000:
                others = [
                    t for t in person_totals[(c.get("ticker"), e.get("name"))]
                    if t > 10 * tot and t > 0
                ]
                if others:
                    print(
                        f"  warning: {c.get('ticker')} {e.get('year')} "
                        f"{e.get('name')!r}: stub-scale salary ${sal:,} / "
                        f"total ${tot:,} with a >10x larger SCT total "
                        f"(${max(others):,}) in another year — possible All "
                        f"Other Compensation subtable parsed as SCT row (7b)"
                    )

    # 8. Salary-drop column-shift tripwire (warning only): the 2026-09-13
    #    18:00 PT ABNB repair exposed a systematic parse error — the salary
    #    cell of an older-year SCT row is dropped, every component shifts one
    #    column left (bonus<-stock, stock<-options, options<-non-equity,
    #    non-equity<-all-other), the filing's printed total lands in
    #    all_other, and the stored total is recomputed at ~2x the filing
    #    total. Signature: salary == 0, bonus > 0, all_other > 0, and the
    #    doubling gap |total - 2*all_other| is salary-plausible (<10% of
    #    total). A 2026-09-13 scan found 161 rows / 41 tickers / ~$1.237B
    #    phantom compensation sharing the exact signature (CMI Rumsey 2024:
    #    stored $42.2M vs inferred filing total $21.9M = stored all_other;
    #    inferred salaries plausible for all 161, zero always-zero-salary
    #    persons). Warning-only, not a failure: each hit needs its DEF 14A
    #    SCT re-read before repair — the inferred values are arithmetic, not
    #    filing-verbatim. Full row list + inferred values + per-ticker
    #    inflation in the goal hidden_files review queue
    #    (column_shift_review_queue_20260913_1800.md). Company-level
    #    total_neo_compensation for affected tickers is inflated wherever
    #    the corrupted year is the anchor fiscal year; section 5 cannot see
    #    it because the aggregate faithfully sums the corrupted rows.
    #    2026-09-27 06:00 PT DG precedent (wide-gap sub-variant): the 10%
    #    band systematically MISSES the same corruption when the dropped
    #    salary is a larger fraction of the filing total (non-CEO NEOs).
    #    Under the shift model stored.total = 2*filing_total - salary, so
    #    |tot - 2*ao| IS the dropped salary exactly (DG Dilts 2024: 762,529
    #    = filing salary to the dollar). The generalized rule is
    #    1 < tot/ao < 2 with a salary-plausible ABSOLUTE gap
    #    ($100K-$2.5M): 48 rows / 16 tickers matched on 2026-09-27, DG's 11
    #    repaired filing-verbatim this run, the remaining 37 queued for
    #    filing-by-filing verification. Limitation: bonus > 0 is still
    #    required, so rows whose filing stock_awards is 0 (DG Vasos 2023:
    #    filing stock em-dash) escape both bands and need the filing
    #    re-read (caught here only because the whole DG company was corrupt).
    for c in companies:
        for e in c.get("executives", []):
            sal = e.get("salary") or 0
            bonus = e.get("bonus") or 0
            ao = e.get("all_other") or 0
            tot = e.get("total") or 0
            gap = abs(tot - 2 * ao) if (ao > 0 and tot > 0) else None
            classic = gap is not None and gap <= 0.10 * tot
            wide_gap = (
                gap is not None
                and 1 < tot / ao < 2
                and 100_000 < gap < 2_500_000
            )
            if (
                sal == 0
                and bonus > 0
                and ao > 0
                and tot > 0
                and (classic or wide_gap)
            ):
                print(
                    f"  warning: {c.get('ticker')} {e.get('year')} "
                    f"{e.get('name')!r}: salary $0 with bonus "
                    f"${bonus:,} and total ${tot:,} ~= 2x all_other "
                    f"${ao:,} (gap ${gap:,}) — salary-drop column-shift "
                    f"signature (8); verify vs DEF 14A SCT before repair"
                )

    # 9. Pension-drop tripwire (warning only): the 2026-09-13 22:00 PT
    #    batch found a second systematic parse-error class - the "Change in
    #    Pension Value and NQDC Earnings" column is dropped (0/None) while
    #    the stored total is the filing's printed total, so the total
    #    exceeds the captured components by exactly the pension value.
    #    Signature on full 7-component rows: gap = total - sum(components) >
    #    $1,000 with the EFFECTIVE pension (pension_nqdc or pension_change,
    #    see _eff_pension) in (0, None). Warning-only: the gap is
    #    arithmetic, the filing SCT must confirm the pension cell before
    #    repair.
    #    History: 2026-09-14 22:00 PT correction - the original 7-component
    #    rule preferred pension_nqdc alone and ignored pension_change, so it
    #    false-flagged 20 rows (SO 13, TFC 3, PPL 1, AME 3) whose pension
    #    lives in pension_change and had been repaired/re-verified
    #    2026-09-09/09-10 (all foot exactly; the $45,892,455 "missing
    #    pension" queue total was phantom). The pension-aware rule fires on
    #    ZERO rows; the old queue file is retired (kept for audit trail in
    #    the goal hidden_files). Genuine drops still trip: both pension keys
    #    0/None with gap > $1,000. 9b covers the residual footing anomalies
    #    on full rows (both directions, >$1,000, excluding adjudicated
    #    component_mismatch rows): none unadjudicated as of 2026-09-14
    #    22:00 PT.
    _COMP_KEYS = ("salary", "bonus", "stock_awards", "option_awards",
                  "non_equity_incentive", "pension_nqdc", "all_other")
    _NON_PEN_KEYS = ("salary", "bonus", "stock_awards", "option_awards",
                     "non_equity_incentive", "all_other")

    def _eff_pension(e):
        # Pension lives in either pension_nqdc or pension_change, never
        # both (see the section-4b recount note): Southern-style rows carry
        # 0 in pension_nqdc (the filing states no above-market NQDC
        # earnings) with the SCT column-(f) value in pension_change.
        pn, pc = e.get("pension_nqdc"), e.get("pension_change")
        if pn == 0 and (pc or 0) > 0:
            return pc
        return pn if pn is not None else pc

    for c in companies:
        for e in c.get("executives", []):
            if not all(k in e for k in _COMP_KEYS):
                continue
            if e.get("_total_source") == "component_mismatch":
                continue
            foot = sum(e.get(k) or 0 for k in _NON_PEN_KEYS) + (_eff_pension(e) or 0)
            gap = (e.get("total") or 0) - foot
            pen = _eff_pension(e)
            if gap > 1000 and pen in (0, None):
                print(
                    f"  warning: {c.get('ticker')} {e.get('year')} "
                    f"{e.get('name')!r}: total ${e.get('total'):,} exceeds "
                    f"components by ${gap:,} with pension "
                    f"{pen} - dropped pension-column signature (9); verify "
                    f"vs DEF 14A SCT before repair"
                )
            elif abs(gap) > 1000:
                print(
                    f"  warning: {c.get('ticker')} {e.get('year')} "
                    f"{e.get('name')!r}: total ${e.get('total'):,} does not "
                    f"foot to components (gap ${gap:,}) - anomaly for "
                    f"filing review (9b)"
                )

    # 10. Peer-network <-> company-list coverage (2026-09-14 07:30 PT run):
    #     first-ever cross-check of data/peer-network.json against the 500
    #     companies. Hard invariants (fail): metadata node_count/edge_count
    #     == actual counts; every edge source/target resolves to a node
    #     ticker; per-node in_degree/out_degree recount-exact. Warning-only
    #     hygiene: no self-loops, no duplicate (source,target,year,
    #     group_type) edges. Coverage: every company should have a network
    #     node. KNOWN_COVERAGE_GAPS are warning-tracked (no extractable DEF
    #     14A peer-group disclosure in the 2026-07-19 network build; both
    #     still render their company pages, the network search just finds
    #     no node — no crash). Any NEW missing company fails (regression).
    #     Nodes not matching any company must be in PEER_ONLY_NODES
    #     (non-S&P companies cited as benchmarking peers, all out_degree
    #     0); unknown non-company nodes fail. Index-membership drift
    #     (DDOG in S&P 500 since Jul 2025, absent from the 500-company
    #     list) is a queued company-list refresh, not a section-10
    #     failure — do not "fix" it by hand-editing either list.
    KNOWN_COVERAGE_GAPS = {"AOS", "CPRT"}
    # 2026-09-26 02:00 PT run: ARES (no extractable compensation peer-group
    # disclosure in its 2026-04-20 DEF 14A — CD&A cites only generic "comparative
    # analyses against peer companies" via Korn Ferry) and VMRK (no DEF 14A
    # filed yet; formed 2026-08-17) join the known peer-network coverage gaps.
    KNOWN_COVERAGE_GAPS |= {"ARES", "VMRK"}
    # 2026-09-24 18:00 PT run: MRVL promoted from peer-only to company node
    # (now in compensation.json); 6 new peer-only nodes from the MRVL/SNDK
    # CD&A peer-group reads: QRVO (ex-S&P 500, removed Dec 2024), COHR
    # (S&P 500 constituent since 2026-03-25 but absent from the 500-company
    # table — roster-reconciliation backlog, not this batch), AMKR, LOGI,
    # PSTG, ROKU (non-S&P benchmarking peers). All out_degree 0.
    # 2026-09-24 22:00 PT run: PARA (Paramount Global, ex-S&P 500 via the
    # Aug 2025 Skydance take-private; ticker reassigned by EDGAR to Banzai
    # International) joins the allowlist — its peer-network node is retained
    # because 10 incoming edges cite it as a benchmarking peer; deleting it
    # would orphan those edges.
    # 2026-09-24 22:00 PT run (backlog #10): DDOG promoted from peer-only to
    # company node (now enriched in compensation.json) — removed from the
    # allowlist. 20 new peer-only nodes from the APP/HOOD/DDOG CD&A
    # peer-group reads, tickers SEC-verified via company_tickers.json:
    # SHOP, TTD, AFRM, DUOL, ETSY, LYFT, CART, RKT, SOFI, ZG, TEAM, HUBS,
    # NET, MDB, VEEV, OKTA, DOCU, ZM, DT, ZS. (Block cited as "Block, Inc."
    # -> XYZ, which already existed as a node.) S&P-500 members among them
    # that are absent from the company table are roster-reconciliation
    # backlog #11, not this batch. All out_degree 0.
    # 2026-09-24 23:30 PT run (backlog #11 — current-constituent roster
    # coverage): COHR promoted from peer-only to company node (now enriched
    # in compensation.json) — removed from the allowlist. BK->BNY and
    # MMC->MRSH ticker remaps are company nodes under the new tickers, not
    # allowlist changes. 52 new peer-only nodes from the 8 CD&A peer-group
    # reads, tickers SEC-verified via company_tickers.json 2026-09-24
    # (BNY/MRSH titles confirm both remaps): AAON, ADTN, AEIS, AI, AMCX,
    # ARCB, CALX, CIEN, CLS, CRUS, CSL, DIOD, ENTG, EXTR, GXO, IPGP, KNX,
    # LBTYA, LFUS, LSTR, MKSI, MXL, NVT, NXST, NXT, OLED, ONTO, ORA, OSIS,
    # PLUG, R, REZI, RIVN, RMBS, RRX, RUN, RXO, SAIA, SBGI, SIRI, SMTC,
    # SNDR, SYNA, TFII, TLN, VIAV, VSAT, VYX, WOLF, XPO — plus COMM
    # (CommScope, delisted peer) and SMAR (Smartsheet, take-private Jan
    # 2025), retained per the PARA/QRVO ex-constituent precedent because
    # the CD&A peer groups cite them. LITE is a company node, not
    # peer-only. All out_degree 0.
    PEER_ONLY_NODES = {"PINS", "RBLX", "SNAP", "SNOW",
                       "SPOT", "QRVO", "AMKR", "LOGI",
                       "ROKU", "PARA", "SHOP", "TTD", "AFRM",
                       "DUOL", "ETSY", "LYFT", "CART", "RKT", "SOFI",
                       "ZG", "TEAM", "HUBS", "NET", "MDB", "VEEV",
                       "OKTA", "DOCU", "ZM", "DT", "ZS",
                       "AAON", "ADTN", "AEIS", "AI", "AMCX", "ARCB",
                       "CALX", "CIEN", "CLS", "COMM", "CRUS", "CSL",
                       "DIOD", "ENTG", "EXTR", "GXO", "IPGP", "KNX",
                       "LBTYA", "LFUS", "LSTR", "MKSI", "MXL", "NVT",
                       "NXST", "NXT", "OLED", "ONTO", "ORA", "OSIS",
                       "PLUG", "R", "REZI", "RIVN", "RMBS", "RRX",
                       "RUN", "RXO", "SAIA", "SBGI", "SIRI", "SMAR",
                       "SMTC", "SNDR", "SYNA", "TFII", "TLN", "VIAV",
                       "VSAT", "VYX", "WOLF", "XPO",
                       "AVTR", "BIO", "BMRN", "BOX", "BRKR", "DBX",
                       "ESTC", "EXAS", "GWRE", "JAZZ", "NTNX",
                       # 2026-09-26 02:00 PT run: XYZ promoted to company node
                       # (now enriched in compensation.json) — removed from the
                       # allowlist. 5 new peer-only nodes from the RDDT/Block/
                       # Fiserv CD&A peer-group reads, tickers SEC-verified via
                       # company_tickers.json 2026-09-26: TOST, TWLO, U, PPLI
                       # (People Incorporated, formerly IAC Inc., renamed
                       # 2026-06-04); DFS (Discover Financial Services, delisted
                       # via Capital One acquisition May 2025) retained per the
                       # PARA/QRVO/COMM/SMAR delisted-peer precedent because
                       # Fiserv's 2025 CD&A peer group cites it.
                       "TOST", "TWLO", "U", "PPLI", "DFS",
                       # 2026-09-30 10:30 PT run: peer-network refresh batch
                       # (DECK/GEN/LULU/LW/NTAP/PG/TPL/TTWO peer groups from
                       # latest DEF 14As; TPL via 2026-09-25 annual proxy
                       # Reference Group, LULU via DEFC14A 2026-05-18).
                       # MZTI verified = The Marzetti Company (NASDAQ) via
                       # Finnhub/MarketBeat listings 2026-09-30.
                       # FL/JWN/SKX/STR/ARIS/ENLC retained under last ticker
                       # per the PARA/QRVO/COMM/SMAR delisted-peer precedent
                       # because the disclosed CD&A groups cite them.
                       "ANF", "ARIS", "BRBR", "BSM", "CIVI", "COLM",
                       "CPRI", "CROX", "DKNG", "DKS", "DTM", "ENLC",
                       "FL", "FLO", "GAP", "HAIN", "INGR", "JWN",
                       "KLG", "KNTK", "KRP", "LEVI", "MAT", "MTDR",
                       "MZTI", "NOG", "OVV", "PLTK", "POST", "PR",
                       "PVH", "RH", "RRC", "SHOO", "SKX", "SM",
                       "STR", "THS", "TRU", "UAA", "URBN", "VFC",
                       "WES", "WMG", "WTTR",
                       # 2026-09-30 14:00 PT run: thin-edge repair batch
                       # (GE/MRNA/COF/MS/EBAY/EMR/WDC/DOV peer groups from
                       # latest DEF 14As; TSLA bogus edge deleted, isSource
                       # off). New peer-only nodes, tickers SEC-verified via
                       # company_tickers.json 2026-09-30: AAL (American
                       # Airlines), ALLY (Ally Financial), ALNY (Alnylam),
                       # FLS (Flowserve), NBIX (Neurocrine), ONC (BeOne
                       # Medicines, formerly BeiGene - Nasdaq ADR),
                       # SRPT (Sarepta), W (Wayfair), XRX (Xerox).
                       "AAL", "ALLY", "ALNY", "FLS", "NBIX", "ONC",
                       "SRPT", "W", "XRX",
                       # 2026-09-30 16:00 PT run: peer-network batch-2
                       # refresh (XYZ/DRI/CAG/GIS/MDT/PAYX/STX/FOX/FOXA/
                       # PH/KLAC/NWSA/ADP/LRCX/ORCL/TPR/AMCR/BR/EL peer
                       # groups from latest DEF 14As; CTAS dropped - no
                       # named comp peer group, isSource off). New
                       # peer-only nodes, tickers SEC-verified via
                       # company_tickers.json 2026-09-30 (VSXY per company
                       # 8-K 2026-06-02 ticker change; MOG-A per SEC
                       # listing for Moog; K retained per delisted-peer
                       # precedent - Mars acquisition Dec 2025).
                       "AA", "AAP", "AEO", "ARMK", "BBWI", "BURL",
                       "CCK", "COTY", "EEFT", "FLEX", "GFS", "GIB",
                       "GPK", "ITT", "MOG-A", "NWL", "QSR", "RELX",
                       "SAP", "SSNC", "TRI", "VSXY", "VSNT", "WEX",
                       "WU", "Z",
                       # 2026-09-30 22:00 PT run: peer-network batch-3
                       # fingerprint repair (17 garbage parses replaced:
                       # AKAM/LUV/MCHP/PPL/EXR/PGR/ALGN/ANET/AXON/AXP/
                       # CBRE/DVA/ELV/EQIX/IBM/LDOS/MGM; NRG/L/CLX/AMZN
                       # no named comp peer group, isSource off). New
                       # peer-only nodes, tickers SEC-verified via
                       # company_tickers.json 2026-09-30; AZPN/MASI/SEM
                       # retained under last ticker per the delisted-peer
                       # precedent (acquired/taken private, cited in CD&A).
                       "ACM", "ALK", "ALRM", "AZPN", "BAH", "CACI",
                       "CUBE", "EHC", "FLR", "HEI", "IOT", "JBLU",
                       "JLL", "KBR", "KD", "MASI", "OTEX", "PCOR",
                       "PCTY", "PENN", "SAIC", "SEM", "SUI", "TFX",
                       "THC", "XRAY",
                       # 2026-10-01 run: peer-network batch-4 GIS-fingerprint
                       # repair (15 garbage parses replaced: AAPL/META/MSFT/
                       # CVX/VZ/QCOM/MU/LIN/TRV/BLK/KEYS/INCY/APO/KO/MPC).
                       # New peer-only nodes, tickers SEC-verified via
                       # company_tickers.json 2026-10-01. ARES (Ares Mgmt,
                       # S&P 500 company) is NOT in this allowlist: it
                       # matches a company record, so section 10's
                       # company-match passes without it; its node is
                       # peer-only (out_degree 0, no extractable DEF 14A
                       # peer-group disclosure as a source).
                       "ARGX", "BAM", "BP", "BUD", "CG", "EXEL",
                       "GMAB", "LNC", "NTRA", "OWL", "PTCT", "SHEL",
                       "ST", "TPG", "UL", "UTHR",
                       # 2026-10-01 06:00 PT run: peer-network batch-5
                       # thin GIS/COF-fingerprint repair (12 garbage
                       # parses replaced: WAT/DG/PHM/SWKS/LEN/MRK/EIX/
                       # TYL/GPC/TRMB/ODFL/PCAR). New peer-only nodes,
                       # tickers SEC-verified via company_tickers.json +
                       # submissions JSON 2026-10-01. ENV (Envestnet),
                       # TMHC (Taylor Morrison), TPH (Tri Pointe Homes)
                       # all filed 15-12G deregistrations (2024-12-05 /
                       # 2026-08-04 / 2026-05-26) after being cited in
                       # the repaired CD&A peer groups; retained per the
                       # PARA/QRVO/COMM/SMAR/DFS delisted-peer precedent.
                       # AVT (Avnet) stored where GPC's filing prints
                       # "Avent, Inc." (filing typo, no such listed co).
                       "ACIW", "ADNT", "AGCO", "AIT", "AN", "ARW",
                       "AVT", "AZN", "BLKB", "BSY", "CP", "ENV",
                       "GSK", "HUBG", "KBH", "LEA", "MANH", "MHO",
                       "MSM", "MTH", "NVS", "OSK", "PAG", "PEGA",
                       "PFGC", "SNY", "TEX", "TMHC", "TOL", "TPH",
                       "UHAL", "USFD", "VNT", "WCC",
                       # 2026-10-01 07:45 PT run: peer-network batch-6
                       # thin GIS/COF-fingerprint repair (29 garbage
                       # parses replaced: ABT/AEE/AZO/CFG/COP/CTSH/EG/
                       # ESS/FAST/FE/GDDY/GL/HPQ/J/KMB/KR/MCK/MKTX/
                       # NDSN/NXPI/PODD/POOL/PPG/ROL/SLB/SO/TJX/VST/
                       # WSM). New peer-only nodes, tickers SEC-verified
                       # via company_tickers.json + submissions JSON
                       # 2026-10-01. B (Barnes Group, taken private by
                       # Apollo Jan 2025), CMA (Comerica, acquired by
                       # Fifth Third 2026), K (Kellanova, Mars
                       # acquisition) retained under last ticker per the
                       # PARA/QRVO/COMM/SMAR/DFS delisted-peer precedent
                       # because the disclosed CD&A groups cite them.
                       # UPDATE 2026-10-01 15:30 PT run (batch-8b):
                       # ticker-slot collision on B - NYSE:B has been
                       # live-held by Barrick Mining Corporation
                       # (formerly Barrick Gold Corporation) since
                       # 2025-05-09 (verified via web search), and NEM's
                       # 2026-03-26 DEF 14A cites "Barrick Gold
                       # Corporation (B)" filing-verbatim. Rule: the LIVE
                       # holder wins the ticker slot. Node B renamed to
                       # Barrick Mining Corporation (Materials); NDSN's
                       # inferred Barnes edge dropped (first ticker-slot
                       # adjudication; see batch-8b repair docstring).
                       # CTSH's "Fiserv" stored as FISV (current Nasdaq
                       # ticker; FI was the interim NYSE ticker, FISV
                       # restored 2025-11-11 - batch-4 "Fiserv is FISV"
                       # stands). AAL (Anglo American) / BAESY (BAE
                       # Systems) / SB (Schneider) / SGO / ENR skipped
                       # per the RHHBY OTC-only precedent.
                       "ABB", "ABM", "ACI", "ADT", "AFG", "AMH",
                       "AXS", "B", "BCC", "BCO", "BECN", "BGC",
                       "BHF", "BHP", "BV", "BWA", "CE", "CLH",
                       "CMA", "CNA", "CNM", "CNO", "CNS", "CR",
                       "CWAN", "CWST", "DCI", "DXC", "ELS", "ENB",
                       "EQH", "FBIN", "FCN", "FG", "FIX", "FTDR",
                       "FTI", "GGG", "GMED", "GMS", "GT", "GTLS",
                       "HBI", "HTGC", "ICUI", "ITGR", "JXN", "KSS",
                       "LECO", "M", "MKL", "MMSI", "MORN", "NCNO",
                       "NOV", "NVCR", "OC", "OGE", "ORI", "PDCO",
                       "PEAK", "POR", "PRI", "PSN", "QTWO", "RGA",
                       "RIO", "RNR", "SCI", "SEIC", "SITE", "SMG",
                       "STN", "SU", "THG", "TTEK", "TW", "UFPI",
                       "UGI", "UNF", "UNM", "VIRT", "VOYA", "VRTS",
                       "WCN", "WHR", "WIX", "WT", "WTS", "WWD",
                       # 2026-10-01 11:00 PT run: peer-network batch-7
                       # fingerprint-queue repair (18 heaviest offender
                       # sources replaced verbatim: EXC/KVUE/LLY/AEP/
                       # CVS/CCI/CHTR/DOW/GM/HON/HST/LKQ/PANW/RTX/
                       # STE/TGT/TT/UPS). New peer-only nodes, tickers
                       # SEC-verified via company_tickers.json + live
                       # SEC file/submissions 2026-10-01. ECHO = EchoStar
                       # CORP (SEC live ticker; CHTR filing's "EchoStar"
                       # SATS is stale). TGT's "The Gap, Inc. (GPS)"
                       # stored as GAP (SEC ticker; proxy label is a
                       # typo; GAP node already existed). CHTR's
                       # "Paramount Skydance Corp." stored as PSKY
                       # (current ticker; the old PARA node is Banzai
                       # International per SEC).
                       "BJ", "DAN", "ECHO", "H", "LUMN", "PK",
                       "PRGO", "VNO", "WSO",
                       # 2026-10-01 15:30 PT run: peer-network batch-8b
                       # fingerprint-queue repair (6 heaviest remaining
                       # 3-edge sources re-read verbatim: CMS/NEE/NEM/
                       # PFE/V/IQV). 2 new peer-only nodes: HE (Hawaiian
                       # Electric Industries Inc, Utilities - CMS's peer
                       # group) and ICLR (ICON plc, Health Care - IQVIA's
                       # peer group), tickers SEC-verified via
                       # company_tickers.json + live SEC file/
                       # submissions 2026-10-01.
                       "HE", "ICLR",
                       # 2026-10-01 17:00 PT run: peer-network batch-8c
                       # fingerprint-queue repair (6 next-heaviest
                       # 3-edge sources re-read verbatim: BG/CSX/TXN/
                       # NTRS/GLW/WAB). 4 new peer-only nodes, tickers
                       # SEC-verified via company_tickers.json 2026-10-01:
                       # CNH (CNH Industrial N.V., Industrials - BG peer),
                       # NTR (Nutrien Ltd., Materials - BG peer), CNI
                       # (Canadian National Railway, Industrials - CSX
                       # peer), TKR (Timken Company, Industrials - WAB
                       # peer). BNY ticker-slot note: BK->BNY effective
                       # 2026-05-21 (company press release, verified via
                       # web search this run) - the BNY node was already
                       # correct; no rename performed.
                       "CNH", "CNI", "NTR", "TKR",
                       # 2026-10-01 19:30 PT run: peer-network batch-8d
                       # fingerprint-queue repair (6 next-heaviest
                       # 3-edge sources re-read verbatim: KDP/CNP/YUM/
                       # TDG/MAS/IFF). 6 new peer-only nodes, tickers
                       # SEC-verified 2026-10-01: DEO (Diageo plc,
                       # Consumer Staples - KDP peer, NYSE ADR), RBC
                       # (RBC Bearings, Industrials - TDG peer), RPM
                       # (RPM International, Materials - MAS peer), LEG
                       # (Leggett & Platt, Consumer Discretionary - MAS
                       # peer), BHC (Bausch Health, Health Care - IFF
                       # peer), CTLT (Catalent, Health Care - IFF peer,
                       # delisted Dec 2024, no live slot holder).
                       "BHC", "CTLT", "DEO", "LEG", "RBC", "RPM",
                       # 2026-10-01 22:00 PT run: peer-network batch-8e
                       # fingerprint-queue repair (6 next-heaviest
                       # 3-edge sources re-read verbatim: LVS/DVN/FANG/
                       # FFIV/GEV/TRGP). 10 new peer-only nodes: YUMC
                       # (Yum China Holdings, Consumer Discretionary -
                       # LVS peer, NYSE); MRO (Marathon Oil, Energy - DVN
                       # peer, delisted Nov 2024 via COP acquisition,
                       # retained per delisted-peer precedent); LNG
                       # (Cheniere Energy, Energy - FANG/TRGP peer);
                       # CHKP (Check Point Software, IT - FFIV peer,
                       # Nasdaq); INFA (Informatica, IT - FFIV peer);
                       # PSTG (Pure Storage, IT - FFIV peer, CIK
                       # 0001474432, live NYSE); TDC (Teradata, IT -
                       # FFIV peer); ET (Energy Transfer LP, Energy -
                       # TRGP peer); EPD (Enterprise Products Partners,
                       # Energy - TRGP peer); PAA (Plains All American,
                       # Energy - TRGP peer, Nasdaq). PSTG/INFA absent
                       # from company_tickers.json 2026-10-01 (file
                       # quirk) but live-verified via EDGAR full-text
                       # search this run.
                       "CHKP", "EPD", "ET", "INFA", "LNG", "MRO",
                       "PAA", "PSTG", "TDC", "YUMC",
                       # 2026-10-02 02:00 PT run: peer-network batch-8f
                       # fingerprint-queue repair (3 heaviest 3-edge
                       # sources UNP/WYNN/ALLE + DE/CI/BF-A). 9 new
                       # peer-only nodes: BYD (Boyd Gaming, Consumer
                       # Discretionary - WYNN peer, NYSE); AYI (Acuity
                       # Brands, Industrials - ALLE peer, NYSE); AOS
                       # NOT listed here: A. O. Smith is an S&P 500
                       # tracked company (AOS) - now a full company node;
                       # BDC (Belden, IT - ALLE peer, NYSE); SPXC (SPX
                       # Technologies, Industrials - ALLE peer, NYSE);
                       # SAM (Boston Beer, Consumer Staples - BF-A peer,
                       # NYSE); EPC (Edgewell Personal Care, Consumer
                       # Staples - BF-A peer, NYSE); ENR (Energizer,
                       # Consumer Staples - BF-A peer, NYSE); HOG
                       # (Harley-Davidson, Consumer Discretionary -
                       # BF-A peer, NYSE); YETI (YETI Holdings, Consumer
                       # Discretionary - BF-A peer, NYSE).
                       "AYI", "BDC", "BYD", "ENR", "EPC", "HOG",
                       "SAM", "SPXC", "YETI",
                       # 2026-10-02 03:30 PT run: peer-network batch-8g
                       # fingerprint-queue repair (6 heaviest 2-edge
                       # sources CARR/ETN/ITW/LNT/MMM/CRL re-read
                       # verbatim; ETN isSource flipped off - only named
                       # group is the TSR group). 9 new peer-only nodes:
                       # AVA (Avista Corp, Utilities - LNT peer, NYSE,
                       # CIK 0000104918); IDA (IDACORP, Utilities - LNT
                       # peer, NYSE); BKH (Black Hills, Utilities - LNT
                       # peer, NYSE); MDU (MDU Resources, Utilities -
                       # LNT peer, NYSE); SWX (Southwest Gas Holdings,
                       # Utilities - LNT peer, NYSE); TXNM (TXNM Energy,
                       # Utilities - LNT peer, NYSE); FTRE (Fortrea
                       # Holdings, Health Care - CRL peer, Nasdaq);
                       # MYGN (Myriad Genetics, Health Care - CRL peer,
                       # Nasdaq); MEDP (Medpace Holdings, Health Care -
                       # CRL peer, Nasdaq). All 9 SEC company_tickers.json
                       # verified 2026-10-02.
                       "AVA", "BKH", "FTRE", "IDA", "MDU", "MEDP",
                       "MYGN", "SWX", "TXNM",
                       # 2026-10-02 06:00 PT run: peer-network batch-8h
                       # fingerprint-queue repair (6 heaviest 2-edge
                       # sources DTE/BKNG/NOC/SRE/BKR/CEG re-read
                       # verbatim). 5 new peer-only nodes: DINO (HF
                       # Sinclair Corp, Energy - CEG peer, NYSE, CIK
                       # 0000000636); IAC (IAC/InterActiveCorp,
                       # Communication Services - BKNG peer; renamed
                       # People Incorporated Jun 2026, ticker now PPLI
                       # - stored as IAC per delisted-peer precedent);
                       # MPLX (MPLX LP, Energy - SRE peer, NYSE, CIK
                       # 0000000293); TRIP (TripAdvisor Inc., Consumer
                       # Discretionary - BKNG peer, Nasdaq, CIK
                       # 0000002690); WRK (WestRock Company, Materials -
                       # CEG peer; Smurfit Westrock merger 2024,
                       # delisted - stored verbatim per delisted-peer
                       # precedent). DINO/MPLX/TRIP SEC
                       # company_tickers.json verified 2026-10-02; IAC
                       # rename verified via EDGAR submissions +
                       # primary press (PR Newswire 2026-06-04).
                       "DINO", "IAC", "MPLX", "TRIP", "WRK",
                       # 2026-10-02 11:30 PT run: peer-network batch-8k
                       # fingerprint-queue repair (6 heaviest remaining
                       # 2-edge sources PCG/PEG/PYPL/UNH/VTR/FISV re-read
                       # verbatim). 1 new peer-only node: MPT (Medical
                       # Properties Trust, Real Estate - VTR peer; NYSE
                       # ticker changed MPW->MPT effective 2026-02-02 per
                       # Business Wire 2026-01-20; the VTR DEF 14A
                       # (filed 2026-04-01) prints the stale (MPW) code -
                       # live holder MPT wins per ticker-slot discipline,
                       # same class as batch-8g VERX->VRTX).
                       # 2026-10-02 14:00 PT run: peer-network batch-8l
                       # fingerprint-queue repair (6 heaviest remaining
                       # 2-edge sources HUM/SBUX/BLDR/CB/CCL/FIS re-read
                       # verbatim). 1 new peer-only node: IAG
                       # (International Consolidated Airlines Group, S.A.,
                       # Industrials - CCL 2025 Peer Group member,
                       # LSE/Nasdaq-listed, no company row).
                       "MPT", "IAG",
                       # 2026-10-02 18:00 PT run: peer-network batch-8m
                       # fingerprint-queue repair (6 heaviest remaining
                       # 2-edge sources LHX/NKE/PEP/PLD/PWR/RVTY re-read
                       # verbatim). 7 new peer-only nodes: EVR (Evercore
                       # Inc., Financials), JEF (Jefferies Financial Group
                       # Inc., Financials), LAZ (Lazard, Inc., Financials)
                       # from PLD's 2025 Peer Group; EME (EMCOR Group,
                       # Inc., Industrials) and MTZ (MasTec, Inc.,
                       # Industrials) from PWR's 2025 peer group
                       # (filing-supplied NYSE tickers); QGEN (QIAGEN N.V.,
                       # Health Care, NYSE-listed) and QDEL (QuidelOrtho
                       # Corporation, Health Care, Nasdaq-listed) from
                       # RVTY's 2025 Peer Group. CG/ACM/FLR already
                       # existed as nodes; DANOY/NSRGY skipped OTC-only
                       # per the RHHBY/batch-8d precedent. 2026-10-02
                       # 22:00 PT batch-8n: NSIT (Insight Enterprises, Inc.,
                       # Information Technology) from ZBRA's 2025 comp peer
                       # group; HR (Healthcare Realty Trust Incorporated),
                       # OHI (Omega Healthcare Investors, Inc.) and WPC
                       # (W.P. Carey Inc.) - all Real Estate - from DOC's
                       # 2025 executive compensation peer group; AMRC
                       # (Ameresco, Inc.), ARRY (Array Technologies, Inc.)
                       # and ENS (EnerSys) - all Industrials - plus AGR
                       # (Avangrid, Inc., Utilities, delisted Dec 2024,
                       # stored verbatim per the delisted-peer precedent)
                       # from FSLR's 2025 peer group.
                       "EVR", "JEF", "LAZ", "EME", "MTZ", "QGEN", "QDEL",
                       "NSIT", "HR", "OHI", "WPC", "AMRC", "ARRY", "AGR",
                       "ENS",
                       # 2026-10-02 23:30 PT batch-8o: CRH (CRH plc,
                       # Materials, NYSE-listed) from SW's 2025
                       # Compensation Peer Group; ELAN (Elanco Animal
                       # Health Incorporated, Health Care, NYSE-listed)
                       # from IDXX's 2025 Compensation Peer Group.
                       # Same batch: FL (Foot Locker Inc) orphan node
                       # REMOVED (0 edges, not in S&P 500 roster; L
                       # investigated - no named comp peer group in its
                       # 2026-04-01 DEF 14A, honest orphan per ADM
                       # precedent, isSource False unchanged).
                       "CRH", "ELAN",
                       # 2026-10-03 02:00 PT batch-8p: EXP (Eagle Materials
                       # Inc.), NEU (NewMarket Corporation), ALSN (Allison
                       # Transmission Holdings, Inc.), FMC (FMC Corporation),
                       # CBT (Cabot Corporation), SUM (Summit Materials,
                       # Inc.) and WLK (Westlake Chemical Corporation) - all
                       # Materials - from VMC's 2025 peer group.
                       "EXP", "NEU", "ALSN", "FMC", "CBT", "SUM", "WLK",
                       # 2026-10-03 06:00 PT batch-8q: PHG (Koninklijke
                       # Philips N.V. ADR) and SMNEY (Siemens Healthineers AG
                       # ADR) - Health Care - from GEHC's 2025 Compensation
                       # Peer Group; MIDD (The Middleby Corporation) and VMI
                       # (Valmont Industries, Inc.) - Industrials - from
                       # PNR's Comparator Group; PPC (Pilgrim's Pride
                       # Corporation), SEB (Seaboard Corporation) and FDP
                       # (Fresh Del Monte Produce Inc.) - Consumer Staples -
                       # from HRL's Fiscal 2025 Compensation Peer Group.
                       # 2026-10-03 10:00 PT batch-8r: BCS (Barclays PLC ADR),
                       # DB (Deutsche Bank AG ADR) and UBS (UBS Group AG ADR)
                       # - Financials - from GS's "Our Peers" compensation
                       # benchmarking peer set (DEF 14A 2026-03-20).
                       # 2026-10-03 11:30 PT batch-8s: VMW (VMware, Inc.) -
                       # Information Technology - named in JNPR's FY24 Peer
                       # Group (DEF 14A 2025-04-16) despite the Nov 2023
                       # Broadcom acquisition; MUR (Murphy Oil Corporation) -
                       # Energy - from HES's 2024 Peer Group (DEF 14A
                       # 2025-04-04); AR (Antero Resources Corporation) -
                       # Energy - from CTRA's 2024 comp-decisions peer group
                       # (DEF 14A 2025-03-20).
                       # 2026-10-03 14:00 PT run: peer-network batch-8t orphan
                       # extraction (T/CAH/XOM/EXPD peer groups from latest
                       # DEF 14As; BX/DELL/APH verified-absent). ACH
                       # (Accendra Health Inc., formerly Owens & Minor -
                       # renamed 2026-09; ticker SEC-verified via
                       # company_tickers_exchange.json 2026-10-03) - Health
                       # Care - from CAH's FY2026 Comparator Group (DEF 14A
                       # 2026-09-21).
                       "PHG", "SMNEY", "MIDD", "VMI", "PPC", "SEB", "FDP",
                       "BCS", "DB", "UBS", "VMW", "MUR", "AR", "ACH",
                       # 2026-10-03 15:30 PT run: peer-network batch-8u orphan
                       # extraction (WST/MO/IPG/DAY peer groups from latest
                       # DEF 14As; KKR/AOS/BRK-B/IBKR/FRT/ARES/PSKY/ERIE
                       # verified-absent). 13 new peer-only nodes, tickers
                       # SEC-verified via company_tickers_exchange.json:
                       # ATR (AptarGroup, Health Care), HAE (Haemonetics,
                       # Health Care), IART (Integra LifeSciences, Health
                       # Care) from WST's 2025 Business Segment Group;
                       # ATVI (Activision Blizzard), PUBGY (Publicis Groupe
                       # ADR), LGF (Lions Gate), QRTEA (Qurate Retail),
                       # GCI (Gannett), NLSN (Nielsen), WPP (WPP plc ADR)
                       # from IPG's 2022 Comparator Group (last pre-Omnicom);
                       # BILL, RNG (RingCentral), FIVN (Five9) from DAY's
                       # Oct-2024 peer group (last pre-Thoma Bravo).
                       "ATR", "HAE", "IART", "ATVI", "PUBGY", "LGF",
                       "QRTEA", "GCI", "NLSN", "WPP", "BILL", "RNG",
                       "FIVN",
                       # 2026-10-03 18:00 PT run: peer-network batch-8v
                       # fingerprint repair (AFL/BMY/CDW/CMG/HAL/HIG peer
                       # groups from latest DEF 14As). 5 new peer-only
                       # nodes, tickers SEC-verified via
                       # company_tickers_exchange.json: CRBG (Corebridge
                       # Financial, Financials), MFC (Manulife Financial,
                       # Financials) from AFL's 2025 group; SNX (TD SYNNEX,
                       # Information Technology) from CDW's 2025 group;
                       # RIG (Transocean, Energy), WFRD (Weatherford,
                       # Energy) from HAL's 2025 Comparator Peer Group.
                       "CRBG", "MFC", "SNX", "RIG", "WFRD",
                       # 2026-10-03 19:30 PT run: peer-network batch-8w
                       # fingerprint repair (HLT/MAR/PNW/SJM/CPAY/DPZ/
                       # JBHT/SYF peer groups from latest DEF 14As, via
                       # live-browser transcription - SEC Archives 403'd
                       # curl this run). 9 new peer-only nodes, tickers
                       # SEC-verified via company_tickers_exchange.json:
                       # BFH (Bread Financial, Financials) from SYF's
                       # 2025 group; WH (Wyndham Hotels & Resorts,
                       # Consumer Discretionary) from HLT's + DPZ's 2025
                       # groups; BLMN (Bloomin' Brands), PZZA (Papa
                       # John's), TXRH (Texas Roadhouse), WEN (The
                       # Wendy's Company), WING (Wingstop), IHG
                       # (InterContinental Hotels Group), SPB (Spectrum
                       # Brands) — all Consumer Discretionary — from
                       # DPZ's 2025 group. PNW's filing cites "PNM
                       # Resources, Inc. (PNM)"; stored as TXNM (renamed
                       # Aug 2024, TXNM already a node) per batch-8b
                       # live-holder / batch-4 "Fiserv is FISV".
                       "BFH", "BLMN", "IHG", "PZZA", "SPB", "TXRH",
                       "WEN", "WH", "WING",
                       # 2026-10-03 22:00 PT run: peer-network batch-8x
                       # fingerprint repair (ALB/F/GRMN/MAA/NCLH/REG/SPG/
                       # TSCO peer groups from latest DEF 14As; SEC
                       # Archives curl unblocked this run, filing HTMLs
                       # persisted at download time). 18 new peer-only
                       # nodes, tickers SEC-verified via
                       # company_tickers_exchange.json: GOLF (Acushnet),
                       # BC (Brunswick), VC (Visteon), WGO (Winnebago),
                       # PII (Polaris) - Consumer Discretionary, from
                       # GRMN's 2025 comparator group; VAC (Marriott
                       # Vacations), TNL (Travel & Leisure), MTN (Vail
                       # Resorts) - Consumer Discretionary, from NCLH's
                       # 2025 group; SAVE (Spirit Airlines, DELISTED -
                       # Industrials) retained under last ticker per the
                       # PARA/QRVO/COMM/SMAR delisted-peer precedent;
                       # ADC (Agree Realty), BRX (Brixmor), KRC
                       # (Kilroy Realty), KRG (Kite Realty), NNN (NNN
                       # REIT), MAC (Macerich), CWK (Cushman &
                       # Wakefield), SKT (Tanger) - Real Estate, from
                       # REG's + SPG's 2025 groups; CASY (Casey's
                       # General Stores, Consumer Staples) from TSCO's
                       # 2025 group. SPG's filing prints "The GAP
                       # (NYSE:GPS)"; stored as GAP (live ticker, CIK
                       # 39911, company node) per batch-4 "Fiserv is
                       # FISV". CC (Chemours), HUN (Huntsman), OLN
                       # (Olin) - Materials, from ALB's 2025 group;
                       # STLA (Stellantis, Consumer Discretionary)
                       # from F's December 2025 group.
                       "ADC", "BC", "BRX", "CASY", "CC", "CWK", "GOLF",
                       "HUN", "KRC", "KRG", "MAC", "MTN", "NNN", "OLN",
                       "PII", "SAVE", "SKT", "STLA", "TNL", "VAC", "VC",
                       "WGO",
                       # 2026-10-03 23:30 PT run: peer-network batch-8y
                       # fingerprint repair (VICI/FCX/TMO/ADBE/HCA/WMT
                       # peer groups from latest DEF 14As; SEC Archives
                       # curl 403-blocked, live-browser transcription
                       # path). 1 new peer-only node, SEC-verified via
                       # company_tickers_exchange.json: GLPI (Gaming &
                       # Leisure Properties, Nasdaq, CIK 1575965) - Real
                       # Estate, from VICI's 2025 peer group.
                       "GLPI",
                       # 2026-10-04 02:00 PT run: peer-network batch-8z
                       # fingerprint repair (AME/ES/NUE/SMCI/AIG/LYB/RSG
                       # peer groups from latest DEF 14As; SEC Archives
                       # curl open). 3 new peer-only nodes: CLF
                       # (Cleveland-Cliffs Inc., NYSE, CIK 0000764065) and
                       # SANM (Sanmina Corporation, Nasdaq, CIK 0000897723)
                       # SEC-verified via company_tickers_exchange.json;
                       # X (United States Steel Corporation, delisted after
                       # the Nippon Steel acquisition, retained under last
                       # ticker per the PNR/SMAR/SAVE precedent).
                       "CLF", "SANM", "X",
                       # 2026-10-04 19:30 PT run: peer-network batch-17
                       # wholesale re-read (ROK + IP peer groups from their
                       # stored DEF 14A filings). 1 new peer-only node:
                       # BERY (Berry Global Group, Inc., Materials; acquired
                       # by Amcor Plc on April 30, 2025 per IP's DEF 14A
                       # footnote (2); retained under last ticker per the
                       # PNR/SMAR/SAVE/X delisted-peer precedent).
                       "BERY",
                       # 2026-10-04 23:30 PT run: peer-network batch-19
                       # fragmentary-source sweep tranche 1. 12 new peer-only
                       # nodes, all filing-named: AB (AllianceBernstein
                       # Holding L.P.), JHG (Janus Henderson Group plc) --
                       # Financials, from IVZ's compensation benchmarking peer
                       # group; LSCC (Lattice Semiconductor), POWI (Power
                       # Integrations), SLAB (Silicon Laboratories) --
                       # Information Technology, from MPWR's 2025 peer group;
                       # BEP (Brookfield Renewable Partners), CWEN (Clearway
                       # Energy), ENLT (Enlight Renewable Energy), IBDRY
                       # (Iberdrola ADR), DNNGY (Orsted ADR), ENIA (Enel
                       # Americas, delisted 2024, last ticker) -- Utilities,
                       # from AES's Clean Energy Peer Group; ALIZY (Allianz SE
                       # US ADR; filing prints Xetra "ALV", stored as ADR to
                       # avoid Autoliv NYSE:ALV collision) -- Financials,
                       # from MET's Compensation Comparator Group.
                       "AB", "JHG", "LSCC", "POWI", "SLAB",
                       "BEP", "CWEN", "ENLT", "IBDRY", "DNNGY", "ENIA",
                       "ALIZY",
                       # 2026-10-05 02:15 PT run: peer-network batch-20
                       # fragmentary-source sweep tranche 2. 5 new peer-only
                       # nodes, all filing-named: CGNX (Cognex Corporation) --
                       # Information Technology, from TER's 2025 peer group;
                       # CAR (Avis Budget Group, Inc.) -- Industrials, from
                       # WM's 2025 comparison group (chart image); GIII
                       # (G-III Apparel Group), GPS (The Gap, Inc.), FL (Foot
                       # Locker, Inc.) -- Consumer Discretionary, from RL's
                       # Fiscal 2026 peer group.
                       "CGNX", "CAR", "GIII", "GPS", "FL",
                       # 2026-10-05 03:55 PT run: peer-network batch-21
                       # fragmentary-source sweep tranche 3. 10 new peer-only
                       # nodes, all filing-named: SIGI (Selective Insurance
                       # Group), UFCS (United Fire Group) -- Financials, from
                       # CINF's 2025 peer group; IHRT (iHeartMedia) --
                       # Communication Services, TOY (Spin Master), MODG
                       # (Topgolf Callaway Brands) -- Consumer Discretionary,
                       # from HAS's 2025 peer group; ALGT (Allegiant Travel),
                       # ULCC (Frontier Group) -- Industrials, from LUV's
                       # LTIP Peer Group; ACHC (Acadia Healthcare), BKD
                       # (Brookdale Senior Living), CYH (Community Health
                       # Systems) -- Health Care, from UHS's Compensation
                       # Peer Group. 8/10 SEC-verified via
                       # company_tickers.json (SIGI/UFCS/IHRT/ALGT/ULCC/
                       # ACHC/BKD/CYH); TOY = Spin Master primary TSX
                       # listing (TSE:TOY, MarketBeat/TipRanks 2026-10);
                       # MODG = Topgolf Callaway Brands confirmed via
                       # EDGAR search index (CIK 0000837465).
                       "SIGI", "UFCS", "IHRT", "TOY", "MODG", "ALGT",
                       "ULCC", "ACHC", "BKD", "CYH",
                       # 2026-10-05 06:00 PT run: peer-network batch-22
                       # fragmentary-source sweep tranche 4. 6 new peer-only
                       # nodes, all filing-named: SEDG (SolarEdge
                       # Technologies) -- Information Technology, from ENPH's
                       # 2025 peer group; KW (Kennedy-Wilson Holdings) --
                       # Real Estate, from O's 2025 Peer Group; CMC
                       # (Commercial Metals), RS (Reliance) -- Materials, from
                       # STLD's 2025 compensation peer group; FHN (First
                       # Horizon), ZION (Zions Bancorporation) -- Financials,
                       # from HBAN's 2025 peer banks. 5/6 SEC-verified via
                       # company_tickers.json (SEDG/CMC/RS/FHN/ZION); KW =
                       # Kennedy-Wilson Holdings confirmed as EDGAR
                       # registrant CIK 0001408100.
                       "SEDG", "KW", "CMC", "RS", "FHN", "ZION"}
    with open(PEER_JSON_PATH, encoding="utf-8") as f:
        peer = json.load(f)
    pnodes = peer.get("nodes", [])
    pedges = peer.get("edges", [])
    pmeta = peer.get("metadata", {})
    if pmeta.get("node_count") != len(pnodes):
        fail(f"peer node_count={pmeta.get('node_count')} != {len(pnodes)}",
             failures)
    if pmeta.get("edge_count") != len(pedges):
        fail(f"peer edge_count={pmeta.get('edge_count')} != {len(pedges)}",
             failures)
    ptickers = set(n.get("ticker") for n in pnodes)
    if len(ptickers) != len(pnodes):
        fail("peer nodes contain duplicate tickers", failures)
    dangling = [e for e in pedges
                if e.get("source") not in ptickers
                or e.get("target") not in ptickers]
    if dangling:
        fail(f"{len(dangling)} peer edges reference missing nodes "
             f"(e.g. {dangling[0].get('source')}->{dangling[0].get('target')})",
             failures)
    indeg = Counter(e.get("target") for e in pedges)
    outdeg = Counter(e.get("source") for e in pedges)
    for pnode in pnodes:
        t = pnode.get("ticker")
        if pnode.get("in_degree") != indeg.get(t, 0):
            fail(f"peer node {t} in_degree={n.get('in_degree')} != recount "
                 f"{indeg.get(t, 0)}", failures)
        if pnode.get("out_degree") != outdeg.get(t, 0):
            fail(f"peer node {t} out_degree={n.get('out_degree')} != recount "
                 f"{outdeg.get(t, 0)}", failures)
    selfloops = [e for e in pedges if e.get("source") == e.get("target")]
    if selfloops:
        print(f"  warning: {len(selfloops)} peer self-loop edges "
              f"(e.g. {selfloops[0].get('source')}) - (10)")
    seen_edges = set()
    dup_edges = 0
    for e in pedges:
        k = (e.get("source"), e.get("target"), e.get("year"),
             e.get("group_type"))
        if k in seen_edges:
            dup_edges += 1
        seen_edges.add(k)
    if dup_edges:
        print(f"  warning: {dup_edges} duplicate peer edges "
              f"(same source/target/year/group_type) - (10)")
    ctickers = set(c.get("ticker") for c in companies)
    missing_nodes = sorted(ctickers - ptickers)
    for t in missing_nodes:
        if t in KNOWN_COVERAGE_GAPS:
            print(f"  warning: {t} is an S&P 500 company with no peer-network "
                  f"node (known coverage gap, 10); network search finds no "
                  f"node — do not fabricate edges without a DEF 14A peer "
                  f"group re-read")
        else:
            fail(f"company {t} has no peer-network node (new coverage gap, "
                 f"10)", failures)
    unknown_extra = sorted(ptickers - ctickers - PEER_ONLY_NODES)
    if unknown_extra:
        fail(f"peer nodes not matching any company and not in PEER_ONLY "
             f"allowlist: {unknown_extra} (10)", failures)

    # 11. CEO-anchor transition tripwire + pay-ratio methodology screen
    #     (2026-09-14 10:00 PT run, warning-only). company.ceo_name is
    #     AFL-CIO's CURRENT-CEO name while fiscal_year/total_compensation
    #     come from the anchor-year DEF 14A: at CEO transitions the anchor
    #     fields describe two different people. Match rule: strip
    #     punctuation, drop middle initials and suffixes (jr/sr/ii/iii/
    #     iv/v), then require same last name AND (same first name OR same
    #     first initial) — this absorbs the AMZN 'Andy Jassy' vs 'Andrew R.
    #     Jassy' nickname variant (totals byte-identical, no action).
    #     A company trips when NO anchor-year exec row matches ceo_name by
    #     that rule AND no anchor-year row's total equals
    #     company.total_compensation. KNOWN_ANCHOR_TRANSITIONS are the six
    #     adjudicated 2026-09-14 cases (TMUS, NKE, SWKS, CCI, PSA, MAA) plus
    #     CPB (2026-10-29, 272nd review: documented pending adjudication,
    #     not yet adjudicated) plus EL and JKHY (2026-10-29, 273rd review:
    #     documented pending adjudication, not yet adjudicated), with
    #     per-company questions in the goal
    #     hidden_files review queue
    #     (ceo_anchor_transition_queue_20260914_1000.md); any NEW trip is a
    #     regression signal for the next EDGAR-connected run. The
    #     pay-ratio half of section 11 is a summary-only screen: recompute
    #     total_compensation/median_worker_pay vs company.pay_ratio (3%
    #     tolerance). Deviations are a METHODOLOGY class, not a parse
    #     class — disclosed ratios use the pay-ratio table's CEO-pay figure
    #     (transition-year year-end CEO, annualized comp, pension-swing
    #     years), spot-verified CMG (disclosed ratio uses Boatwright's
    #     ~$19.1M, not Niccol's $37.5M SCT total) and MO (2026 DEF 14A:
    #     annualized $24.58M -> 147:1; stored ct $53.6M is the 2024 SCT
    #     total). 33 companies cluster at implied/reported ~1.9-2.0x, 10
    #     at ~0.4-0.6x. Do NOT "repair" by overwriting disclosed ratios;
    #     the UI renders pay_ratio as-disclosed (never recomputes), which
    #     is the correct behavior. Emits one summary warning, not one per
    #     company, so the actionable tripwires stay readable.
    def _anchor_key(name):
        parts = [p for p in re.sub(r"[^a-z ]", " ", (name or "").lower())
                 .split()
                 if p not in ("jr", "sr", "ii", "iii", "iv", "v")
                 and len(p) > 1]
        if not parts:
            return ("", "")
        return (parts[0], parts[-1])

    def _anchor_match(row_name, ceo_name):
        rf, rl = _anchor_key(row_name)
        cf, cl = _anchor_key(ceo_name)
        return bool(rl and rl == cl and rf and (rf == cf or rf[0] == cf[0]))

    KNOWN_ANCHOR_TRANSITIONS = {"TMUS", "NKE", "SWKS", "CCI", "PSA", "MAA",
                                # 2026-10-29 (272nd review): CPB joins the
                                # known-transition set. The FY2025-pinned
                                # anchor (Mark A. Clouse, former CEO since
                                # before FY2023; ct $11,056,404 = his FY2025
                                # SCT total) has no FY2026 SCT row — the 2026
                                # proxy's PEO is Beekhuizen. Anchor NOT moved
                                # in the enrichment batch (271st deferral
                                # principle); documented in
                                # ceo_anchor_transition_queue_20260914_1000.md
                                # for the anchor-promotion batch's
                                # adjudication (promote to Beekhuizen FY2026
                                # vs retain Clouse FY2025 pin).
                                "CPB",
                                # 2026-10-29 (273rd review): EL and JKHY join
                                # the known-transition set. EL's FY2025-pinned
                                # anchor (Fabrizio Freda, former CEO; ct
                                # $17,793,402 = his FY2025 SCT total) has no
                                # FY2026 SCT row - the 2026 proxy's PEO is
                                # Stéphane de La Faverie ($20,585,784), who
                                # already carried the CEO title in the 2025
                                # proxy (succession during FY2025). JKHY's
                                # FY2025-pinned anchor (David B. Foss, former
                                # CEO; ct $3,474,604 = his FY2025 SCT total)
                                # has no FY2026 SCT row - the 2026 proxy's PEO
                                # is Gregory R. Adelson ($8,413,970), who
                                # already carried the CEO title in the 2025
                                # proxy (succession during FY2025). Anchors NOT
                                # moved in the enrichment batch (271st deferral
                                # principle); documented in
                                # ceo_anchor_transition_queue_20260914_1000.md
                                # for the anchor-promotion batch's adjudication
                                # (promote to FY2026 PEO vs retain FY2025 pin).
                                "EL", "JKHY",
                                # 2026-10-29 (274th review): WDC joins the
                                # known-transition set. WDC's FY2025-pinned
                                # anchor (David V. Goeckeler, former CEO; ct
                                # $24,931,456 = his FY2025 SCT total) has no
                                # FY2026 SCT row - the 2026 proxy's PEO is
                                # Irving Tan ($17,168,701), already CEO-titled
                                # in the 2025 proxy (succession during FY2025).
                                # Anchor NOT moved in the enrichment batch
                                # (271st deferral principle); documented for
                                # the anchor-promotion batch's adjudication
                                # (promote to FY2026 PEO vs retain FY2025 pin).
                                "WDC"}
    anchor_trips = []
    for c in companies:
        ceo = c.get("ceo_name")
        fy = c.get("fiscal_year")
        ct = c.get("total_compensation")
        if not ceo or fy is None or ct is None:
            continue
        rows = [e for e in c.get("executives", [])
                if e.get("year") == fy]
        name_hit = any(_anchor_match(e.get("name"), ceo) for e in rows)
        total_hit = any(e.get("total") == ct for e in rows)
        if not name_hit and not total_hit:
            anchor_trips.append(c.get("ticker"))
    for t in sorted(anchor_trips):
        known = "known" if t in KNOWN_ANCHOR_TRANSITIONS else "NEW"
        print(f"  warning: {t} CEO-anchor transition ({known}, 11): "
              f"ceo_name has no anchor-year SCT row and "
              f"total_compensation matches no anchor-year row — see "
              f"ceo_anchor_transition_queue_20260914_1000.md; do not "
              f"repair offline")
    new_trips = sorted(set(anchor_trips) - KNOWN_ANCHOR_TRANSITIONS)
    if new_trips:
        fail(f"new CEO-anchor transitions not in the 2026-09-14 allowlist: "
             f"{new_trips} (11)", failures)

    pr_within = pr_2x = pr_half = pr_other = 0
    for c in companies:
        pr = c.get("pay_ratio")
        mw = c.get("median_worker_pay")
        ct = c.get("total_compensation")
        if pr in (None, 0) or mw in (None, 0) or ct is None:
            continue
        implied = ct / mw
        r = implied / pr
        if abs(r - 1) <= max(2 / pr, 0.03):
            pr_within += 1
        elif 1.9 <= r <= 2.1:
            pr_2x += 1
        elif 0.4 <= r <= 0.6:
            pr_half += 1
        else:
            pr_other += 1
    if pr_2x + pr_half + pr_other:
        print(f"  warning: pay-ratio methodology screen (11): "
              f"{pr_within}/{pr_within + pr_2x + pr_half + pr_other} screened foot within tolerance; {pr_2x} cluster "
              f"~2x, {pr_half} ~0.5x, {pr_other} other — methodology "
              f"class (transition-year CEO-pay figures, pension-swing "
              f"years; spot-verified CMG/MO), not a parse class; UI "
              f"renders disclosed ratios as-is (correct); do not overwrite")

    # 12. Cross-company same-year exec-name collision tripwire
    #     (2026-09-14 14:00 PT run). A normalized (name, fiscal year) tuple
    #     appearing as an NEO row at two different S&P 500 companies is
    #     either a genuine mid-year executive transition (both SCTs
    #     legitimately list the person), a same-name coincidence (two
    #     different people), or a parser misattribution to the wrong
    #     company. Screen found 13 collisions; each was triaged via the
    #     browser path against primary sources on 2026-09-14:
    #     LEGIT transitions (6): ashkenazi 2024 GOOGL/LLY (LLY->GOOGL CFO,
    #     GOOGL SCT title carries "as of July"), delorefice 2025 BDX/ULTA
    #     (BDX EVP&CFO -> ULTA CFO effective 2025-12-05, ULTA 8-K), knight
    #     2025 BAX/SOLV (BAX COO -> SOLV CCO effective 2025-11-10), woods
    #     2025 CFG/STT (Citizens Vice Chair&CFO -> STT CFO, joined late Aug
    #     2025), nudi 2025 GIS/MAS (GIS -> Masco President & CEO), sennesael
    #     2025 SWKS/WDC (SWKS -> WDC CFO; both SCTs carry "Former" at the
    #     old company). NAME COINCIDENCES (2, benign — rows live inside
    #     their own company, no cross-linking): hanson 2024/2025 CEG/SOLV
    #     (CEG's Bryan Hanson = 30yr nuclear veteran per Constellation's
    #     leadership page; SOLV's = ex-Zimmer Biomet medtech CEO), murphy
    #     2023-2025 KO/PGR (KO President & CFO vs PGR Claims President).
    #     SUSPICIOUS (1, queued for DEF 14A re-read, not repairable
    #     offline): burgoyne 2023/2024 LULU/WSM — the lululemon Burgoyne was
    #     LULU President Americas & Global Guest Innovation 2006-2025
    #     (joins Vail Resorts Jan 2026), so WSM's "EVP, Chief Talent
    #     Officer" rows cannot be the same person; WSM 2023 SCT parsed only
    #     4 rows (thin). RESOLVED 2026-09-29: the WSM-side rows were never
    #     Burgoyne's — a wrong-name misattribution, not a collision at
    #     all. WSM's 2024, 2025, and 2026 DEF 14As contain zero "Burgoyne"
    #     mentions; the stored WSM 2023/2024 "Celeste Burgoyne" rows are
    #     byte-identical (all 8 SCT components) to the filed Karalyn
    #     Yearout / EVP, Chief Talent Officer rows, and the stored WSM
    #     2023/2024 "Yasir Anwar" rows are byte-identical to the filed
    #     David King / EVP, General Counsel rows ("Anwar" appears nowhere
    #     in any WSM proxy either). Re-attributed 2026-09-29 with per-row
    #     _note annotations; numeric values unchanged; WSM 2025 titles
    #     repaired the same pass (King is "EVP and General Counsel", not
    #     "President, Williams Sonoma Brand"; Yearout is "EVP, Chief
    #     Talent Officer", not "EVP, General Counsel"). The 2026-09-26
    #     iteration-log "legit transition" claim was wrong — LULU's own
    #     2026 DEFC14A confirms Burgoyne at LULU through 2025-12-31, which
    #     rules out WSM 2023/2024. The two burgoyne tuples are removed
    #     from KNOWN_COLLISIONS (screen now finds 24, not 26).
    #     See exec_collision_queue_20260914_1400.md (also
    #     queues the CFG 2025 woods title mismatch: stored "EVP and Head
    #     of Commercial Banking" vs his actual Citizens Vice Chair & CFO
    #     role). Any collision NOT in KNOWN_COLLISIONS fails as a
    #     regression signal; the guard never merges or reassigns rows.
    def _coll_key(name):
        return re.sub(r"[^a-z ]", "", (name or "").lower()).strip()

    KNOWN_COLLISIONS = {
        ("anat ashkenazi", 2024, "GOOGL", "LLY"),
        ("bryan c hanson", 2024, "CEG", "SOLV"),
        ("bryan c hanson", 2025, "CEG", "SOLV"),
        ("christopher j delorefice", 2025, "BDX", "ULTA"),
        ("heather knight", 2025, "BAX", "SOLV"),
        ("john f woods", 2025, "CFG", "STT"),
        ("john murphy", 2023, "KO", "PGR"),
        ("john murphy", 2024, "KO", "PGR"),
        ("john murphy", 2025, "KO", "PGR"),
        ("jonathon j nudi", 2025, "GIS", "MAS"),
        ("kris sennesael", 2025, "SWKS", "WDC"),
        # 2026-09-24 18:00 PT: genuine spin-off transition — David Goeckeler
        # was WDC President & CEO through the Feb 21 2025 Sandisk separation,
        # then CEO of standalone Sandisk Corp; WDC FY2025 SCT carries him as
        # "Former Chief Executive Officer", SNDK FY2025 SCT as CEO. Same
        # person, do not merge rows.
        ("david v goeckeler", 2025, "SNDK", "WDC"),
        # 2026-09-24 23:30 PT (backlog #11): genuine dual-class — FOX
        # (Class B) and FOXA (Class A) are both S&P 500 constituents of the
        # same issuer (Fox Corp); their SCTs are byte-identical (Lachlan
        # Murdoch FY2025 $32,980,954 in both). Same people, do not merge
        # rows; each ticker keeps its own record for index completeness.
        ("adam ciongoli", 2024, "FOX", "FOXA"),
        ("adam ciongoli", 2025, "FOX", "FOXA"),
        ("john p nallen", 2023, "FOX", "FOXA"),
        ("john p nallen", 2024, "FOX", "FOXA"),
        ("john p nallen", 2025, "FOX", "FOXA"),
        ("lachlan k murdoch", 2023, "FOX", "FOXA"),
        ("lachlan k murdoch", 2024, "FOX", "FOXA"),
        ("lachlan k murdoch", 2025, "FOX", "FOXA"),
        ("steven tomsic", 2023, "FOX", "FOXA"),
        ("steven tomsic", 2024, "FOX", "FOXA"),
        ("steven tomsic", 2025, "FOX", "FOXA"),
        # 2026-10-29 19:30 PT (273rd review, FY2026-proxy batch 4): the
        # same dual-class issuer now has FY2026 SCT rows at both tickers
        # (byte-identical SCTs, same filing). Same people, do not merge.
        ("adam ciongoli", 2026, "FOX", "FOXA"),
        ("john p nallen", 2026, "FOX", "FOXA"),
        ("lachlan k murdoch", 2026, "FOX", "FOXA"),
        ("steven tomsic", 2026, "FOX", "FOXA"),
        # 2026-09-24 23:30 PT (backlog #11): genuine spin-off transition —
        # John A. Smith was President/CEO of FedEx Freight (an FDX NEO;
        # FDX FY2025 SCT $5,281,073) through the Jun 1 2026 spin-off, then
        # President & CEO of standalone FedEx Freight Holding Company
        # (FDXF FY2025 SCT $5,281,073, byte-identical). Same person, do not
        # merge rows.
        ("john a smith", 2025, "FDX", "FDXF"),
        # 2026-11-02 17:00 PT (319th review): genuine mid-year transition —
        # James Kehoe was WBA EVP & Global CFO (WBA FY2023 SCT $1,826,108,
        # part-year) until Aug 2023, then joined FIS as Corporate EVP &
        # CFO effective Aug 21, 2023 (FIS 2024 DEF 14A footnote (7); FIS
        # FY2023 SCT $12,852,097, part-year salary $355,469 + $1.7M bonus).
        # Same person, do not merge rows.
        ("james kehoe", 2023, "FIS", "WBA"),
    }
    _person_year = {}
    for c in companies:
        for e in c.get("executives", []):
            nm = _coll_key(e.get("name"))
            yr = e.get("year")
            if nm and yr:
                _person_year.setdefault((nm, yr), set()).add(c.get("ticker"))
    for (nm, yr), tickers in sorted(_person_year.items()):
        if len(tickers) < 2:
            continue
        key = (nm, yr) + tuple(sorted(tickers))
        tag = "known" if key in KNOWN_COLLISIONS else "NEW"
        print(f"  warning: cross-company exec-name collision ({tag}, 12): "
              f"{nm!r} year {yr} at {sorted(tickers)} — see "
              f"exec_collision_queue_20260914_1400.md; do not merge rows")
        if key not in KNOWN_COLLISIONS:
            fail(f"new exec-name collision not in the 2026-09-14 allowlist: "
                 f"{nm!r} {yr} {sorted(tickers)} (12)", failures)

    # 13. Title footnote-bleed / truncation tripwire (2026-09-14 18:00 PT).
    #     A full-file title scan found two artifact classes section 7 did
    #     not cover: (a) footnote markers bled into the title cell
    #     (bullets like "●" plus the next NEO's name fragment, or trailing
    #     "*" footnote markers), and (b) mid-phrase truncation ("... of A",
    #     "... of D", "... of V", "Chair of the Board During"). The
    #     trailing-*/** subclass was repaired mechanically on 2026-09-14
    #     (COR Executive Chairman, ROST CFO, SHW SVP-Finance & CFO; base
    #     titles verified against primary sources via the browser path,
    #     8 rows). The bullet-bleed subclass was repaired 2026-09-15 10:00 PT
    #     (DOC x10 rows across 4 titles, APA x3 rows; base titles verified
    #     via the browser path -- Healthpeak IR for DOC, SEC Form 4 for APA;
    #     the bleed chain Brinker<-Moses<-Mabry<-Bohn<-Porter proved
    #     title-cell contamination only, no name-column row shift).
    #     The truncation subclass was repaired 2026-09-15 12:00 PT (ALLE x3
    #     rows "President and CEO", DPZ x3 "Chief Executive Officer", VST x3
    #     "President and Chief Executive Officer", STLD x3 "Chairman and
    #     Chief Executive Officer"; exact SCT principal-position wording
    #     verified verbatim in the 2026 proxy/DEF 14A filings via the browser
    #     path, all 36 stored totals matched the filings).
    #     The rest need DEF 14A SCT re-reads (VM egress dead since
    #     2026-09-12 ~18:00 PT) and are queued in
    #     title_bleed_truncation_queue_20260914_1800.md: TAP ("CEO of our
    #     Company (currently" -- unbalanced paren, mid-phrase truncation;
    #     Goyal became President and CEO effective 2025-10-01 per Molson
    #     Coors IR, so the parenthetical tail is likely a transition-date
    #     qualifier, but no indexed primary source exposes it verbatim --
    #     do not guess), UHS ("Executive Vice President and President of
    #     our" -- also in the name-ambiguity queue as an org-label name
    #     row). Any title NOT in KNOWN_TITLE_ARTIFACTS failing this screen
    #     is a new artifact class regression and fails hard.
    _TITLE_MARKER = re.compile(r"[●†‡#§]|\*{1,2}$")
    _TITLE_FRAG = re.compile(
        r"(?i)\b(of|the|and|or|to|in|during|for|our|a|an|&)$")
    _TITLE_OF_LETTER = re.compile(r"\bof [A-Z]$")
    # dangling punctuation: the title cell was truncated mid-clause leaving
    # a trailing comma/semicolon/colon (LEN 'Former Vice President,',
    # COF '...President, ', MET '...GTO 2025 Total Compensation:').
    _TITLE_DANGLING = re.compile(r"[,;:]\s*$")
    # document-heading bleed: a section heading captured into the title
    # cell (MET 'EVP and Head of GTO 2025 Total Compensation:').
    _TITLE_HEADING_BLEED = re.compile(r"(?i)total compensation")
    # leading-'and' fragment: the title's first clause was merged into the
    # name cell ('Cooper Werner VP' / 'and Executive Chief Financial
    # Officer'), or dropped entirely (PNC 'and CFO', EXPE 'and Secretary',
    # LEN 'and President'). No genuine SCT title starts with 'and'.
    _TITLE_LEADING_AND = re.compile(r"(?i)^and\b")
    for c in companies:
        for e in c.get("executives", []):
            t = (e.get("title") or "").strip()
            if not t:
                continue
            if not (_TITLE_MARKER.search(t) or _TITLE_FRAG.search(t)
                    or _TITLE_OF_LETTER.search(t)
                    or t.count("(") != t.count(")")
                    or _TITLE_DANGLING.search(t)
                    or _TITLE_HEADING_BLEED.search(t)
                    or _TITLE_LEADING_AND.search(t)):
                continue
            key = (c.get("ticker"), t)
            tag = "known" if key in KNOWN_TITLE_ARTIFACTS else "NEW"
            print(f"  warning: title footnote-bleed/truncation ({tag}, 13): "
                  f"{c.get('ticker')} {e.get('name')} {e.get('year')} "
                  f"title={t!r} — see "
                  f"title_bleed_truncation_queue_20260914_1800.md; do not "
                  f"repair offline")
            if key not in KNOWN_TITLE_ARTIFACTS:
                fail(f"new title artifact not in the 2026-09-14 allowlist: "
                     f"{c.get('ticker')} {t!r} (13)", failures)

    # 14. Name-ambiguity resolution regression (2026-09-15 15:30 PT):
    #     deleted stale same-person name forms must not reappear, the AJG
    #     adjudicated-distinct pair must keep both rows, and new
    #     same-ticker same-year name-prefix pairs warn for triage.
    check_name_ambiguity(companies, failures)

    # 15. Title all-caps styling screen (2026-09-15 19:30 PT; queue drained
    #     2026-09-15 22:00 PT): all-caps titles must be in
    #     TITLE_ALLCAPS_ABBREV (filing-conventional abbreviations, locked);
    #     the 8-row AFL/MHK full-phrase queue was repaired via the EDGAR
    #     title-column re-read (filed Title Case, not all caps) and now
    #     asserts 0. New instances fail, recounts asserted exact.
    check_title_allcaps(companies, failures)

    # 16. PvP coverage metadata truthfulness (2026-09-21 07:30 PT).
    check_pvp_metadata(failures)

    # 17. aggregate_stats + sector_medians truthfulness (2026-09-29 15:30 PT).
    check_aggregate_stats(companies, meta, failures)

    # 18. peer-network section-desc copy truthfulness (2026-09-29 18:00 PT).
    check_network_section_desc(companies, failures)

    # 19. extractor-fingerprint cross-sector review queue (2026-10-01;
    #     2026-10-01 12:00 PT: pending/verified split; stale, drifted, and
    #     unmarked repaired-source edges are hard failures).
    check_fingerprint_queue(failures)

    # 20. available_years ordering + proxy_fiscal_year currency
    #     (2026-10-11 02:00 PT; guards the FY2025-promotion-era DQ classes).
    check_available_years_proxy_fy(companies, failures)

    # 21. top-level metadata duplicate parity + README peer-network
    #     headline parity (2026-10-11 22:00 PT).
    check_top_level_duplicate_parity(companies, meta, failures)

    if failures:
        print("METADATA CONSISTENCY CHECK FAILED:")
        for m in failures:
            print("  -", m)
        return 1
    print(f"OK: {n} exec rows, buckets recount-exact, metadata truthful.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
