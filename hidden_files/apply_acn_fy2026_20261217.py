#!/usr/bin/env python3
"""2026-12-17 ACN FY2026 DEF 14A ingest (846th review).

ACN DEF 14A filed 2026-12-17 (acc 0001308179-26-000464,
acn-20261215.htm), the filing the FY2026-proxy watch had flagged as
imminent since the 2026-12-07 PRE 14A. SCT re-read from the primary
filing: 5 FY2026 NEO rows, all foot exactly, all >=$200k, no
normalized (name,year) duplicates. 2025/2024 overlap totals in the
new SCT cross-checked against stored rows, 0 deltas (Sweet
2025/2024, Park 2025, Sharma 2025/2024, Walsh 2025/2024, Macchi
2025). Anchor promoted to FY2026 PEO Julie Sweet $33,154,895 with
filed Item 402(u) headline ratio 495:1 on the cost-of-living
adjusted median $67,015 (filing also discloses unadjusted median
$23,535 / 1,409:1; headline COLA pair stored, CEO/median=494.7).
Bonus/option/pension columns are dashes in the SCT; stored 0.
"""
import json, os, re, shutil, statistics, sys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
JSON_PATH=os.path.join(REPO,"data","compensation.json")
BACKUP=os.path.join(HERE,"compensation_backup_20261217_pre_acnfy2026.json")
shutil.copy2(JSON_PATH,BACKUP)
data=json.load(open(JSON_PATH,encoding="utf-8"))
companies={c["ticker"]:c for c in data["companies"]}
ROWS={'ACN': [
 ['Julie Sweet','Chair and Chief Executive Officer',2026,1550000,0,24543656,0,6500000,0,561239,33154895],
 ['Angie Park','Chief Financial Officer',2026,1050000,0,6470919,0,2800000,0,23376,10344295],
 ['Manish Sharma','Chief Strategy and Reinvention Services Officer and Chief Executive Officer—Americas',2026,1100000,0,8056327,0,2800000,0,285736,12242063],
 ['John Walsh','Former Chief Executive Officer—Americas',2026,1102115,0,8160611,0,2800000,0,24150,12086876],
 ['Mauro Macchi','Chief Executive Officer—EMEA',2026,1201070,0,6763615,0,2797359,0,261299,11023343],
]}
META={"ACN":("Julie Sweet",33154895,495,67015,"2026-12-17",
  "https://www.sec.gov/Archives/edgar/data/1467373/000130817926000464/acn-20261215.htm")}
def norm(s): return re.sub(r'[^a-z]','',s.lower())
added=0
for t,rows in ROWS.items():
    c=companies[t]
    existing={(norm(e["name"]),e["year"]) for e in c["executives"]}
    for name,title,year,sal,bon,stk,opt,neip,pen,oth,tot in rows:
        assert year==2026 and tot>=200000 and name.strip()
        assert (norm(name),year) not in existing,(t,name)
        diff=(sal+bon+stk+opt+neip+pen+oth)-tot
        assert abs(diff)<=2,(t,name,diff)
        c["executives"].append({"name":name,"title":title,"year":year,"salary":sal,"bonus":bon,
          "stock_awards":stk,"option_awards":opt,"non_equity_incentive":neip,"pension_nqdc":pen,
          "all_other":oth,"total":tot,
          "_total_source":"verified" if diff==0 else "component_mismatch"})
        added+=1
    ceo,tot,ratio,median,fdate,furl=META[t]
    c["ceo_name"]=ceo; c["total_compensation"]=tot; c["fiscal_year"]=2026; c["proxy_fiscal_year"]=2026
    c["pay_ratio"]=ratio; c["median_worker_pay"]=median; c["filing_date"]=fdate; c["filing_url"]=furl
    c["source"]="SEC DEF 14A 2026 — FY2026 CEO"
    c["available_years"]=sorted({e["year"] for e in c["executives"]},reverse=True)
    c["neo_count"]=len(rows)
    c["total_neo_compensation"]=sum(r[-1] for r in rows)
    assert any(e["name"]==ceo and e["year"]==2026 and e["total"]==tot for e in c["executives"]),t
assert added==5,added
meta=data["metadata"]
n=sum(len(c["executives"]) for c in data["companies"])
meta["description"]="518 companies, %d NEO records, 517 companies enriched"%n
meta["total_neo_records"]=n; meta["total_executives"]=n; meta["total_neos"]=n
meta["last_updated"]="2026-12-17"; meta["last_dq_repair"]="2026-12-17"; data["last_updated"]="2026-12-17"
meta["title_coverage"]="%d/%d"%(n,n)
meta["notes"].append("846th review 2026-12-17: ACN FY2026 DEF 14A ingested (filed 2026-12-17, acc 0001308179-26-000464; PRE 14A had been pending since 2026-12-07). +5 FY2026 NEO rows gated (foot exact, >=$200k, dedup clean; 2025/2024 overlap totals cross-checked 0 deltas). Anchor Julie Sweet $33,154,895 with filed headline pay ratio 495:1 on cost-of-living adjusted median $67,015 (unadjusted $23,535 / 1,409:1 also disclosed in the filing).")
cnt={}
for c in data["companies"]:
    for e in c["executives"]: cnt[e.get("_total_source")]=cnt.get(e.get("_total_source"),0)+1
verified_total=sum(v for k,v in cnt.items() if k=="verified" or str(k).startswith("def14a_verified_"))
for block_key in ("data_quality","data_quality_detailed"):
    block=meta[block_key]; ordered={k:cnt[k] for k in sorted(cnt) if k not in ("verified_total","last_audit")}
    ordered.setdefault("rounding",0); ordered["verified_total"]=verified_total
    ordered["last_audit"]=block.get("last_audit","2026-09-28"); block.clear(); block.update(ordered)
meta["verified_total"]=verified_total
comp_list=data["companies"]
ceo_pays=[c["total_compensation"] for c in comp_list if c.get("total_compensation",0)>0]
worker_pays=[c["median_worker_pay"] for c in comp_list if c.get("median_worker_pay") and c["median_worker_pay"]>0]
ratios=[c["pay_ratio"] for c in comp_list if c.get("pay_ratio") is not None and c["pay_ratio"]>0]
meta["aggregate_stats"]={"total_companies":len(comp_list),"companies_with_pay_ratio":len(ratios),
 "median_ceo_pay":int(statistics.median(ceo_pays)),"mean_ceo_pay":int(statistics.mean(ceo_pays)),
 "max_ceo_pay":max(ceo_pays),"min_ceo_pay":min(ceo_pays),
 "median_worker_pay":int(statistics.median(worker_pays)),"median_pay_ratio":int(statistics.median(ratios))}
def _anchor_row_for(c):
    ceo,fy,tot=c.get("ceo_name",""),c.get("fiscal_year"),c.get("total_compensation",0)
    if not tot: return None
    rows=[e for e in c.get("executives",[]) if e.get("name")==ceo and e.get("year")==fy]
    if not rows: rows=[e for e in c.get("executives",[]) if e.get("total")==tot]
    return rows[0] if rows else None
def _is_verified_source(src): return bool(src) and (src.startswith("verified") or src.startswith("def14a_verified"))
meta["mean_ceo_pay"]=meta["aggregate_stats"]["mean_ceo_pay"]
meta["median_ceo_pay"]=meta["aggregate_stats"]["median_ceo_pay"]
meta["median_worker_pay"]=meta["aggregate_stats"]["median_worker_pay"]
meta["median_pay_ratio"]=meta["aggregate_stats"]["median_pay_ratio"]
sector_pays={}; sector_cov={}
for c in comp_list:
    if c.get("total_compensation",0)>0: sector_pays.setdefault(c.get("sector","Unknown"),[]).append(c["total_compensation"])
    a=_anchor_row_for(c)
    if a is None: continue
    r=sector_cov.setdefault(c.get("sector","Unknown"),{"ver":0,"doc":0,"undoc":0})
    src=a.get("_total_source") or ""
    if _is_verified_source(src): r["ver"]+=1
    elif a.get("_note"): r["doc"]+=1
    else: r["undoc"]+=1
meta["sector_medians"]={s:{"median_ceo_pay":int(statistics.median(p)),"count":len(p),"min":min(p),"max":max(p),
 "verified_anchors":sector_cov.get(s,{}).get("ver",0),"documented_anchors":sector_cov.get(s,{}).get("doc",0),
 "undocumented_anchors":sector_cov.get(s,{}).get("undoc",0),
 "verified_pct":round(100.0*sector_cov.get(s,{}).get("ver",0)/len(p),1)} for s,p in sector_pays.items()}
with open(JSON_PATH,"w",encoding="utf-8") as f:
    f.write(json.dumps(data,indent=1,ensure_ascii=False)); f.write("\n")
print("added",added,"total records",n,"verified_total",verified_total)
print("aggregate",json.dumps(meta["aggregate_stats"]))
sys.path.insert(0,os.path.join(REPO,"hidden_files"))
import phantom_record
delta=phantom_record.record_batch(pre_path=BACKUP,data_path=JSON_PATH,stamp="2026-12-17 PT")
print("phantom delta: $%s"%f"{delta:,}")
