#!/usr/bin/env python3
"""2026-12-23 SMCI FY2026 DEF 14A ingest (917th review).

EDGAR full-text DEF 14A roster cross-check (filed 2026-12-22..23)
found SMCI filed 2026-12-23 (acc 0001375365-26-000029), after the
916th review's check. SCT re-read from the primary filing: 5 FY2026
NEO rows, all foot exactly, no normalized (name,year) duplicates.
Liang total is $1 (salary $1, no equity; PvP table confirms PEO SCT
total $1) so the >=$200k gate applies to the other 4 rows only,
matching the stored Liang 2025 $442 / 2023 $1 rows. Anchor Liang $1,
filed pay ratio 0.12:1 on median $162,929 (CEO comp for ratio
purposes $19,255 incl. health/welfare benefits not in SCT).
2025/2024 overlap: components match stored rows except the new SCT
has no All Other column (stored 2025 all_other $441 / 2024 $250 from
the prior proxy, totals differ by exactly that) and Weigand 2025
NEIP $55,637 vs stored $55,638 ($1); stored rows kept as originally
filed. SCT has no pension/all-other columns, stored 0. New NEOs
Xiao/Malyala 2025/2024 rows not backfilled (FY2026 ingest only,
914th precedent).
"""
import json, os, re, shutil, statistics, sys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
JSON_PATH=os.path.join(REPO,"data","compensation.json")
BACKUP=os.path.join(HERE,"compensation_backup_20261223_pre_smcify2026.json")
shutil.copy2(JSON_PATH,BACKUP)
data=json.load(open(JSON_PATH,encoding="utf-8"))
companies={c["ticker"]:c for c in data["companies"]}
# name,title,year,salary,bonus,stock,option,neip,pension,all_other,total
ROWS={
'SMCI':[
 ['Charles Liang','President, Chief Executive Officer and Chairman of the Board',2026,1,0,0,0,0,0,0,1],
 ['David Weigand','Senior Vice President, Former Chief Financial Officer',2026,580976,126853,1418679,763602,239057,0,0,3129167],
 ['Jin Xiao (Tom Xiao)','Senior Corporate Vice President of Engineering',2026,481631,19747,275040,0,109452,0,0,885870],
 ['Vikranth Malyala','Senior Vice President, Chief Business Officer',2026,531571,89355,881195,0,294145,0,0,1796266],
 ['Don Clegg','Former Senior Vice President, Worldwide Sales',2026,452607,22654,447818,310209,0,0,0,1233288],
],
}
META={
"SMCI":("Charles Liang",1,0.12,162929,"2026-12-23",
  "https://www.sec.gov/Archives/edgar/data/1375365/000137536526000029/smci-20261223.htm"),
}
def norm(s): return re.sub(r'[^a-z]','',s.lower())
added=0
for t,rows in ROWS.items():
    c=companies[t]
    existing={(norm(e["name"]),e["year"]) for e in c["executives"]}
    for name,title,year,sal,bon,stk,opt,neip,pen,oth,tot in rows:
        assert year==2026 and (tot>=200000 or name=="Charles Liang") and name.strip()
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
meta["last_updated"]="2026-12-23"; meta["last_dq_repair"]="2026-12-23"; data["last_updated"]="2026-12-23"
meta["title_coverage"]="%d/%d"%(n,n)
meta["notes"].append("917th review 2026-12-23: SMCI FY2026 DEF 14A ingested (filed 2026-12-23, acc 0001375365-26-000029, found by EDGAR full-text roster cross-check after the 916th review). +5 FY2026 NEO rows, all foot exact, dedup clean (Liang $1 salary-only total, PvP-confirmed; other 4 >=$200k). Anchor Liang $1, filed pay ratio 0.12:1, median $162,929. 2025/2024 overlap components match stored rows except new SCT drops the All Other column (stored $441/$250 kept as originally filed).")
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
meta["min_ceo_pay"]=meta["aggregate_stats"]["min_ceo_pay"]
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
delta=phantom_record.record_batch(pre_path=BACKUP,data_path=JSON_PATH,stamp="2026-12-23 PT")
print("phantom delta: $%s"%f"{delta:,}")
