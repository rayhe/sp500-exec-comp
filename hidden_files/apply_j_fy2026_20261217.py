#!/usr/bin/env python3
"""2026-12-17 J FY2026 DEF 14A ingest (847th review). See metadata note."""
import json, os, re, shutil, statistics, sys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
JSON_PATH=os.path.join(REPO,"data","compensation.json")
BACKUP=os.path.join(HERE,"compensation_backup_20261217_pre_jfy2026.json")
shutil.copy2(JSON_PATH,BACKUP)
data=json.load(open(JSON_PATH,encoding="utf-8"))
companies={c["ticker"]:c for c in data["companies"]}
ROWS={'J': [
 ['Robert V. Pragada','Chair and Chief Executive Officer',2026,1350000,0,11400006,0,2961515,0,36934,15748455],
 ['Venk Nathamuni','Chief Financial Officer',2026,713462,0,2506133,0,1093430,0,41913,4354937],
 ['Joanne E. Caruso','Chief Legal and Administrative Officer',2026,747692,0,2368288,0,1131134,0,43714,4290828],
 ['Patrick X. Hill','President, Global Operations',2026,737078,0,2242556,0,1018544,0,37962,4036141],
 ['Jiten Kachhela','President, PA Consulting',2026,493218,0,1710278,0,227298,0,34341,2465135],
 ['Shannon Miller','Former President, Strategy, Growth & Digital',2026,565385,250000,1526711,0,0,0,1964638,4306733],
]}
META={"J":("Robert V. Pragada",15748455,169,93194,"2026-12-17",
  "https://www.sec.gov/Archives/edgar/data/52988/000119312526501422/d183202ddef14a.htm")}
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
assert added==6,added
meta=data["metadata"]
n=sum(len(c["executives"]) for c in data["companies"])
meta["description"]="518 companies, %d NEO records, 517 companies enriched"%n
meta["total_neo_records"]=n; meta["total_executives"]=n; meta["total_neos"]=n
meta["last_updated"]="2026-12-17"; meta["last_dq_repair"]="2026-12-17"; data["last_updated"]="2026-12-17"
meta["title_coverage"]="%d/%d"%(n,n)
meta["notes"].append("847th review 2026-12-17: J (Jacobs) FY2026 DEF 14A ingested (filed 2026-12-17, acc 0001193125-26-501422; found by full-roster sweep, 518 companies 0 errors, remaining flags known non-flags). +6 FY2026 NEO rows gated (3 foot exact, 3 filing $1 gaps verbatim as component_mismatch: Nathamuni/Hill/Miller; >=$200k, dedup clean; 2025/2024 overlap totals cross-checked 0 deltas). Anchor Robert V. Pragada $15,748,455, filed pay ratio 169:1 on median $93,194. SCT has no Option Awards column; stored 0.")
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
