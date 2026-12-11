#!/usr/bin/env python3
"""2026-12-10 14:30 PT JBL FY2026 enrichment (761st review).

Watch hit: scripts/watch_fy2026.py (run 2026-12-10 ~14:29 PT) shows
Jabil's new DEF 14A filed 2026-12-10 (acc 0001628280-26-078411),
superseding the stored FY2025 proxy (2025-12-12). ACN still on its
FY2025 proxy (2025-12-12); SKYD/FDXF still none; VMRK still the
2026-04-14 pre-merger proxy; COST/MU/INTU unchanged (already
ingested).
Source filing:
https://www.sec.gov/Archives/edgar/data/898293/000162828026078411/jbl-20261209.htm
SCT columns: Salary, Stock Awards, Non-Equity Incentive, All Other,
Total (no Bonus / Option Awards / pension columns; those fields 0
per convention). Fiscal 2026 ended 2026-08-31.

Findings:
- FY2026 SCT covers 5 NEOs: Dastoor, Hebard, Borges, Matthew
  Crowley (new NEO, EVP Global Business Units, replacing Executive
  Chairman Mondello), Priestley (now EVP, Chief Operations
  Officer). Crowley carries FY2026 only; Priestley 2026/2025; the
  other three 2026/2025/2024. All 7 overlap rows cross-checked
  filing-verbatim against stored, 0 deltas.
- +5 FY2026 rows: Dastoor 18,793,429; Hebard 5,104,685; Borges
  4,951,377; Crowley 8,473,466; Priestley 7,462,791. FY2026 NEO
  sum 44,785,748. PvP cross-check: PEO FY2026 SCT total
  18,793,429 and non-PEO average 6,498,080 both match the proxy
  Item 402(v) table ((5,104,685+4,951,377+8,473,466+7,462,791)/4
  = 6,498,079.75).
- Company-level: fiscal_year 2025->2026, CEO total
  16,092,334->18,793,429, median worker pay 10,191->14,276,
  pay ratio 515->1,316 (Item 402(u) disclosure in new proxy;
  18,793,429/14,276 = 1,316.4), filing 2025-12-12->2026-12-10,
  neo_count stays 5.
- Board: 9 nominees, 8 independent (88.9%): Ansari,
  Chandrasekaran, Edman, Holland, Plant, Raymund, Skillern,
  Tyagarajan; Dastoor the only non-independent. Steven A.
  Raymund (formerly Lead Independent Director) assumed Chairman
  Jan 2026, so chair_independent stays true and
  lead_independent_director true->false (Chairman presides over
  executive sessions). Mondello no longer a nominee.
  Say-on-pay unchanged (97.18%, Jan 2026 meeting).
- PvP panel NOT updated in this batch (same convention as
  MU/INTU/COST).

Totals: +5 rows (all FY2026), +$44,785,748 restored filing-verbatim.
"""
import json
import os
import shutil
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
JSON_PATH = os.path.join(REPO, "data", "compensation.json")
BACKUP = os.path.join(HERE, "compensation_backup_20261210_1430_pre_fy2026jbl.json")

shutil.copy2(JSON_PATH, BACKUP)

with open(JSON_PATH, encoding="utf-8") as f:
    data = json.load(f)

companies = {c["ticker"]: c for c in data["companies"]}
jbl = companies["JBL"]

STATS = {"new": 0, "repaired": 0, "checked": 0, "deltas": 0}

FIELDS = ["salary", "bonus", "stock_awards", "option_awards",
          "non_equity_incentive", "pension_nqdc", "all_other", "total"]


def mkrow(name, title, year, salary, bonus, stock, option, neip, pension,
          all_other, total):
    assert salary + bonus + stock + option + neip + pension + all_other == total, \
        (name, year, salary, bonus, stock, option, neip, pension, all_other, total)
    return {"name": name, "title": title, "year": year, "salary": salary,
            "bonus": bonus, "stock_awards": stock, "option_awards": option,
            "non_equity_incentive": neip, "pension_nqdc": pension,
            "all_other": all_other, "total": total, "_total_source": "verified"}


def crosscheck(ticker, filing_rows):
    c = companies[ticker]
    stored = {(e["name"], e["year"]): e for e in c["executives"]}
    new = []
    for name, year, comp in filing_rows:
        key = (name, year)
        if key in stored:
            STATS["checked"] += 1
            s = stored[key]
            for f in FIELDS:
                sv = s.get(f)
                if sv != comp[f] and not (sv is None and comp[f] == 0):
                    print("DELTA", ticker, name, year, f, "stored", sv,
                          "filing", comp[f])
                    STATS["deltas"] += 1
        else:
            new.append((name, year, comp))
    return new


def comp(salary, stock, neip, all_other, total):
    return {"salary": salary, "bonus": 0, "stock_awards": stock,
            "option_awards": 0, "non_equity_incentive": neip,
            "pension_nqdc": 0, "all_other": all_other, "total": total}


TITLES_2026 = {
    "Michael Dastoor": "Chief Executive Officer",
    "Greg Hebard": "Chief Financial Officer",
    "Steven D. Borges": "Executive Vice President, Global Business Units",
    "Matthew Crowley": "Executive Vice President, Global Business Units",
    "Andrew Priestley": "Executive Vice President, Chief Operations Officer",
}
F2026 = [
    ("Michael Dastoor", 2026, comp(1253973, 13022140, 4388904, 128412, 18793429)),
    ("Michael Dastoor", 2025, comp(1176849, 11268116, 3521722, 125647, 16092334)),
    ("Michael Dastoor", 2024, comp(877692, 2519385, 1769524, 82681, 5249282)),
    ("Greg Hebard", 2026, comp(726353, 2601697, 1743248, 33387, 5104685)),
    ("Greg Hebard", 2025, comp(687686, 2481014, 1411132, 28285, 4608117)),
    ("Greg Hebard", 2024, comp(480673, 423656, 585649, 27250, 1517228)),
    ("Steven D. Borges", 2026, comp(766681, 2280752, 1840035, 63909, 4951377)),
    ("Steven D. Borges", 2025, comp(733532, 4253258, 1505208, 54593, 6546591)),
    ("Steven D. Borges", 2024, comp(720000, 2166671, 975600, 76961, 3939232)),
    ("Matthew Crowley", 2026, comp(754748, 5898093, 1811395, 9230, 8473466)),
    ("Andrew Priestley", 2026, comp(742228, 4898373, 1781348, 40842, 7462791)),
    ("Andrew Priestley", 2025, comp(692780, 1690640, 1421585, 29550, 3834555)),
]
new26 = crosscheck("JBL", F2026)
assert STATS["deltas"] == 0, STATS
assert STATS["checked"] == 7, STATS
assert len(new26) == 5, new26
for name, year, c in new26:
    assert year == 2026
    jbl["executives"].append(mkrow(name, TITLES_2026[name], year,
                                   c["salary"], c["bonus"], c["stock_awards"],
                                   0, c["non_equity_incentive"],
                                   c["pension_nqdc"], c["all_other"], c["total"]))
    STATS["new"] += 1

jbl["fiscal_year"] = 2026
jbl["proxy_fiscal_year"] = 2026
jbl["total_compensation"] = 18793429
jbl["median_worker_pay"] = 14276
jbl["pay_ratio"] = 1316
jbl["filing_date"] = "2026-12-10"
jbl["filing_url"] = ("https://www.sec.gov/Archives/edgar/data/898293/"
                     "000162828026078411/jbl-20261209.htm")
jbl["source"] = "SEC DEF 14A 2026 \u2014 FY2026 CEO"
jbl["available_years"] = [2026, 2025, 2024, 2023]
jbl["neo_count"] = 5
jbl["total_neo_compensation"] = sum(e["total"] for e in jbl["executives"]
                                    if e["year"] == 2026)
assert jbl["total_neo_compensation"] == 44785748, jbl["total_neo_compensation"]
assert len(jbl["executives"]) == 17, len(jbl["executives"])
jbl["board_independence"] = {
    "total_directors": 9,
    "independent_directors": 8,
    "independence_pct": 88.9,
    "chair_independent": True,
    "lead_independent_director": False,
    "source": ("DEF 14A 2026-12-10: independent directors Ansari, "
               "Chandrasekaran, Edman, Holland, Plant, Raymund, "
               "Skillern, Tyagarajan (8 of 9); Steven A. Raymund "
               "independent Chairman since Jan 2026 (formerly Lead "
               "Independent Director, no separate lead); Mondello "
               "no longer a nominee"),
    "filing_url": jbl["filing_url"],
    "confidence": "high",
}


# ---- metadata (same semantics as scripts/check_metadata_consistency.py) ----
n = sum(len(c["executives"]) for c in data["companies"])
meta = data["metadata"]
meta["description"] = ("518 companies, %d NEO records, 517 companies enriched" % n)
meta["total_neo_records"] = n
meta["total_executives"] = n
meta["total_neos"] = n
meta["last_updated"] = "2026-12-10"
meta["last_dq_repair"] = "2026-12-10"
data["last_updated"] = "2026-12-10"
# all 5 new rows carry titles, so title gaps stay 0
meta["title_coverage"] = "%d/%d" % (n, n)

cnt = {}
for c in data["companies"]:
    for e in c["executives"]:
        lab = e.get("_total_source")
        cnt[lab] = cnt.get(lab, 0) + 1
verified_total = sum(v for k, v in cnt.items()
                     if k == "verified" or str(k).startswith("def14a_verified_"))
for block_key in ("data_quality", "data_quality_detailed"):
    block = meta[block_key]
    ordered = {}
    for k in sorted(cnt.keys()):
        if k not in ("verified_total", "last_audit"):
            ordered[k] = cnt[k]
    if "rounding" not in ordered:
        ordered["rounding"] = 0
    ordered["verified_total"] = verified_total
    ordered["last_audit"] = block.get("last_audit", "2026-09-28")
    block.clear()
    block.update(ordered)
meta["verified_total"] = verified_total

# aggregate_stats + sector_medians, guard section 17 semantics
comp_list = data["companies"]
ceo_pays = [c["total_compensation"] for c in comp_list
            if c.get("total_compensation", 0) > 0]
worker_pays = [c["median_worker_pay"] for c in comp_list
               if c.get("median_worker_pay") and c["median_worker_pay"] > 0]
ratios = [c["pay_ratio"] for c in comp_list
          if c.get("pay_ratio") is not None and c["pay_ratio"] > 0]
meta["aggregate_stats"] = {
    "total_companies": len(comp_list),
    "companies_with_pay_ratio": len(ratios),
    "median_ceo_pay": int(statistics.median(ceo_pays)),
    "mean_ceo_pay": int(statistics.mean(ceo_pays)),
    "max_ceo_pay": max(ceo_pays),
    "min_ceo_pay": min(ceo_pays),
    "median_worker_pay": int(statistics.median(worker_pays)) if worker_pays else 0,
    "median_pay_ratio": int(statistics.median(ratios)) if ratios else 0,
}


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
    return bool(src) and (src.startswith("verified")
                          or src.startswith("def14a_verified"))


meta["mean_ceo_pay"] = meta["aggregate_stats"]["mean_ceo_pay"]
meta["median_ceo_pay"] = meta["aggregate_stats"]["median_ceo_pay"]

sector_pays = {}
for c in comp_list:
    if c.get("total_compensation", 0) > 0:
        sector_pays.setdefault(c.get("sector", "Unknown"), []).append(
            c["total_compensation"])
sector_cov = {}
for c in comp_list:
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
sm = {}
for s, p in sector_pays.items():
    cov = sector_cov.get(s, {"ver": 0, "doc": 0, "undoc": 0})
    sm[s] = {
        "median_ceo_pay": int(statistics.median(p)),
        "count": len(p),
        "min": min(p),
        "max": max(p),
        "verified_anchors": cov["ver"],
        "documented_anchors": cov["doc"],
        "undocumented_anchors": cov["undoc"],
        "verified_pct": round(100.0 * cov["ver"] / len(p), 1),
    }
meta["sector_medians"] = sm

with open(JSON_PATH, "w", encoding="utf-8") as f:
    f.write(json.dumps(data, indent=1, ensure_ascii=False))
    f.write("\n")

print("STATS:", STATS)
print("total NEO records:", n, "| verified_total:", verified_total)
print("aggregate_stats:", json.dumps(meta["aggregate_stats"]))
print("Information Technology sector:", json.dumps(sm["Information Technology"]))

# ---- phantom campaign counter (guard check_phantom_delta_sync S3) ----
sys.path.insert(0, os.path.join(REPO, "hidden_files"))
import phantom_record
delta = phantom_record.record_batch(
    pre_path=BACKUP,
    data_path=JSON_PATH,
    stamp="2026-12-10 14:30 PT",
)
print("phantom delta: $%s" % f"{delta:,}")
with open(JSON_PATH, encoding="utf-8") as f:
    post = json.load(f)
print("phantom block:", json.dumps(post["metadata"]["phantom_removed"]))
