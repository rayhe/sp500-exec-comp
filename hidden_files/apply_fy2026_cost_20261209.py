#!/usr/bin/env python3
"""2026-12-09 17:00 PT COST FY2026 enrichment (750th review).

Watch hit: scripts/watch_fy2026.py (run 2026-12-09 ~17:00 PT) shows
Costco's new DEF 14A filed 2026-12-09 (acc 0000909832-26-000176),
superseding the stored FY2025 proxy (2025-12-04). JBL/ACN still on
FY2025 proxies (2025-12-12); SKYD/FDXF still none; VMRK still the
2026-04-14 pre-merger proxy; MU/INTU unchanged (already ingested).
Source filing:
https://www.sec.gov/Archives/edgar/data/909832/000090983226000176/cost-20261209.htm
SCT columns: Salary, Bonus, Stock Awards, Non-Equity Incentive,
Change in Pension/NQDC, All Other, Total (no Option Awards column;
option_awards=0 per convention). Fiscal 2026 ended 2026-08-30.

Findings:
- FY2026 SCT covers 5 NEOs: Vachris, Millerchip, Caton Frates (new
  NEO, Senior EVP COO Warehouse Operations U.S. and Mexico, replacing
  Russ D. Miller), Riel, Polit. Frates carries FY2026 only; the other
  four carry 2025/2024 rows. All 8 overlap rows cross-checked
  filing-verbatim against stored, 0 deltas.
- +5 FY2026 rows: Vachris 14,915,361; Millerchip 6,899,295;
  Frates 5,340,335; Riel 5,502,529; Polit 6,890,639 (bonus includes
  $2.2M sign-on per SCT footnote 1). FY2026 NEO sum 39,548,159.
  PvP cross-check: PEO FY2026 SCT total 14,915,361 and non-PEO
  average 6,158,200 both match the proxy Item 402(v) table
  ((6,899,295+5,340,335+5,502,529+6,890,639)/4 = 6,158,199.5).
- Company-level: fiscal_year 2025->2026, CEO total
  13,932,597->14,915,361, median worker pay 47,092->53,084,
  pay ratio 262->281 (Item 402(u) disclosure in new proxy),
  filing 2025-12-04->2026-12-09, neo_count 6->5.
- Board: 9 nominees, 8 independent (88.9%): Decker, Jewell,
  Raimondo (joined Jan 2026), Wilderotter, Denman, James, Raikes,
  Stanton; Foulkes resigned 2026-11-07. Hamilton E. James is
  non-executive Chairman (since Aug 2017), so chair_independent
  false->true and lead_independent_director true->false (no lead
  director; executive sessions presided by the Chairman).
  Say-on-pay unchanged (87.97%, Jan 2026 meeting).
- PvP panel NOT updated in this batch (same convention as MU/INTU).

Totals: +5 rows (all FY2026), +$39,548,159 restored filing-verbatim.
"""
import json
import os
import shutil
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
JSON_PATH = os.path.join(REPO, "data", "compensation.json")
BACKUP = os.path.join(HERE, "compensation_backup_20261209_1700_pre_fy2026cost.json")

shutil.copy2(JSON_PATH, BACKUP)

with open(JSON_PATH, encoding="utf-8") as f:
    data = json.load(f)

companies = {c["ticker"]: c for c in data["companies"]}
cost = companies["COST"]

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


def comp(salary, bonus, stock, neip, pension, all_other, total):
    return {"salary": salary, "bonus": bonus, "stock_awards": stock,
            "option_awards": 0, "non_equity_incentive": neip,
            "pension_nqdc": pension, "all_other": all_other, "total": total}


TITLES_2026 = {
    "Ron M. Vachris": "Chief Executive Officer, President and Director",
    "Gary Millerchip": "Executive Vice President, Chief Financial Officer",
    "Caton Frates": "Senior Executive Vice President, COO - Warehouse Operations, U.S. and Mexico",
    "Pierre Riel": "Executive Vice President, COO - International Division",
    "Javier Polit": "Executive Vice President, Chief Information and Digital Officer",
}
F2026 = [
    ("Ron M. Vachris", 2026, comp(1233077, 0, 12636688, 944444, 41705, 59447, 14915361)),
    ("Ron M. Vachris", 2025, comp(1183270, 0, 12036800, 600000, 53896, 58631, 13932597)),
    ("Ron M. Vachris", 2024, comp(1078077, 0, 10592029, 434333, 69138, 56164, 12229741)),
    ("Gary Millerchip", 2026, comp(945000, 0, 5594856, 312178, 1682, 45579, 6899295)),
    ("Gary Millerchip", 2025, comp(915115, 16000, 5453713, 184000, 0, 201685, 6770513)),
    ("Gary Millerchip", 2024, comp(456923, 4008615, 9651671, 79693, 0, 82542, 14279444)),
    ("Caton Frates", 2026, comp(725489, 0, 4200312, 312178, 34414, 67942, 5340335)),
    ("Pierre Riel", 2026, comp(738558, 0, 4200312, 312178, 625, 250856, 5502529)),
    ("Pierre Riel", 2025, comp(713654, 16000, 4123770, 184000, 361, 249232, 5287017)),
    ("Pierre Riel", 2024, comp(680250, 16000, 4212982, 148000, 0, 331811, 5389043)),
    ("Javier Polit", 2026, comp(571000, 2200000, 3762404, 312178, 0, 45057, 6890639)),
    ("Javier Polit", 2025, comp(541116, 3016000, 3670902, 184000, 0, 96191, 7508209)),
    ("Javier Polit", 2024, comp(370000, 3112308, 6140740, 113846, 0, 75965, 9812859)),
]
new26 = crosscheck("COST", F2026)
assert STATS["deltas"] == 0, STATS
assert STATS["checked"] == 8, STATS
assert len(new26) == 5, new26
for name, year, c in new26:
    assert year == 2026
    cost["executives"].append(mkrow(name, TITLES_2026[name], year,
                                    c["salary"], c["bonus"], c["stock_awards"],
                                    0, c["non_equity_incentive"],
                                    c["pension_nqdc"], c["all_other"], c["total"]))
    STATS["new"] += 1

cost["fiscal_year"] = 2026
cost["proxy_fiscal_year"] = 2026
cost["total_compensation"] = 14915361
cost["median_worker_pay"] = 53084
cost["pay_ratio"] = 281
cost["filing_date"] = "2026-12-09"
cost["filing_url"] = ("https://www.sec.gov/Archives/edgar/data/909832/"
                      "000090983226000176/cost-20261209.htm")
cost["source"] = "SEC DEF 14A 2026 \u2014 FY2026 CEO"
cost["available_years"] = [2026, 2025, 2024, 2023]
cost["neo_count"] = 5
cost["total_neo_compensation"] = sum(e["total"] for e in cost["executives"]
                                     if e["year"] == 2026)
assert cost["total_neo_compensation"] == 39548159, cost["total_neo_compensation"]
assert len(cost["executives"]) == 21, len(cost["executives"])
cost["board_independence"] = {
    "total_directors": 9,
    "independent_directors": 8,
    "independence_pct": 88.9,
    "chair_independent": True,
    "lead_independent_director": False,
    "source": ("DEF 14A 2026-12-09: independent directors Decker, Jewell, "
               "Raimondo, Wilderotter, Denman, James, Raikes, Stanton (8 of 9); "
               "Hamilton E. James non-executive Chairman since Aug 2017; "
               "Foulkes resigned 2026-11-07"),
    "filing_url": cost["filing_url"],
    "confidence": "high",
}

# ---- metadata (same semantics as scripts/check_metadata_consistency.py) ----
n = sum(len(c["executives"]) for c in data["companies"])
meta = data["metadata"]
meta["description"] = ("518 companies, %d NEO records, 517 companies enriched" % n)
meta["total_neo_records"] = n
meta["total_executives"] = n
meta["total_neos"] = n
meta["last_updated"] = "2026-12-09"
meta["last_dq_repair"] = "2026-12-09"
data["last_updated"] = "2026-12-09"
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
print("Consumer Staples sector:", json.dumps(sm["Consumer Staples"]))

# ---- phantom campaign counter (guard check_phantom_delta_sync S3) ----
sys.path.insert(0, os.path.join(REPO, "hidden_files"))
import phantom_record
delta = phantom_record.record_batch(
    pre_path=BACKUP,
    data_path=JSON_PATH,
    stamp="2026-12-09 17:00 PT",
)
print("phantom delta: $%s" % f"{delta:,}")
with open(JSON_PATH, encoding="utf-8") as f:
    post = json.load(f)
print("phantom block:", json.dumps(post["metadata"]["phantom_removed"]))
