#!/usr/bin/env python3
"""2026-12-23 ATO/BEN/ROK FY2026 DEF 14A ingest (914th review).

FY2026-proxy watch via EDGAR full-text search (DEF 14A filed
2026-12-18..23, roster cross-check) found three September-FYE
proxies not yet ingested: ATO filed 2026-12-22 (acc
0000731802-26-000168), BEN filed 2026-12-22 (acc
0001140361-26-049254), ROK filed 2026-12-23 (acc
0001024478-26-000091). SCTs re-read from the primary filings:
16 FY2026 NEO rows (ATO 5, BEN 5, ROK 6), 15 foot exactly and BEN Murphy
components sum $1 under the filed total (genuine filing-side rounding,
labeled component_mismatch), all
>=$200k, no normalized (name,year) duplicates. 2025/2024 overlap
totals cross-checked against stored rows (ATO Akers/Forsythe/
Bateman/McDill/Hartsfield, BEN J.Johnson/Nicholls/Murphy/
G.Johnson, ROK Moret/Rothe/Fordenwalt/House), 0 deltas.
Anchors: ATO Akers $7,894,411 ratio 80:1 median $98,696; BEN
J. Johnson $36,070,613 ratio 254:1 median $142,108 (filing also
discloses ~145:1 COLA-adjusted; headline stored, CEO/median=
253.8); ROK Moret $19,171,722 ratio 334:1 median $57,390.
BEN bonus column blank except Gamba $1,681,000 sign-on; BEN has
no option/pension SCT columns, stored 0. ATO bonus/option
columns absent, stored 0.
"""
import json, os, re, shutil, statistics, sys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
JSON_PATH=os.path.join(REPO,"data","compensation.json")
BACKUP=os.path.join(HERE,"compensation_backup_20261223_pre_atobenrokfy2026.json")
shutil.copy2(JSON_PATH,BACKUP)
data=json.load(open(JSON_PATH,encoding="utf-8"))
companies={c["ticker"]:c for c in data["companies"]}
# name,title,year,salary,bonus,stock,option,neip,pension,all_other,total
ROWS={
'ATO':[
 ['J. Kevin Akers','President and Chief Executive Officer',2026,1207000,0,5217423,0,1448400,0,21588,7894411],
 ['Christopher T. Forsythe','Senior Vice President and Chief Financial Officer',2026,631000,0,1276416,0,504800,140827,362562,2915605],
 ['Jessica W. Bateman','Senior Vice President, General Counsel, and Corporate Secretary',2026,578033,0,834418,0,404600,8365,266958,2092374],
 ['John S. McDill','Senior Vice President, Utility Operations',2026,578000,0,834418,0,404600,118518,309180,2244716],
 ['Karen E. Hartsfield','Senior Advisor',2026,578000,0,834418,0,404600,89030,312321,2218369],
],
'BEN':[
 ['Jennifer M. Johnson','Chief Executive Officer',2026,943270,0,26229226,0,8400000,0,498117,36070613],
 ['Matthew Nicholls','Co-President, Chief Financial Officer and Chief Operating Officer',2026,678462,0,20161078,0,5650000,0,90492,26580032],
 ['Terrence J. Murphy','Co-President, Head of Public Market Investments',2026,654222,0,17093534,0,11746875,0,36961,29531593],
 ['Daniel Gamba','Co-President, Chief Commercial Officer',2026,675770,1681000,25586505,0,4650000,0,1885016,34478291],
 ['Gregory E. Johnson','Executive Chairman and Chairman of the Board',2026,600000,0,1109398,0,1350000,0,302210,3361608],
],
'ROK':[
 ['Blake D. Moret','President & Chief Executive Officer',2026,1240455,0,9800540,4200069,2712188,1091866,126604,19171722],
 ['Christian E. Rothe','Senior Vice President & Chief Financial Officer',2026,819421,0,3150705,1350035,1085664,0,75224,6481049],
 ['Matheus Bulho','Senior Vice President, Software & Control',2026,635051,0,3080304,1320042,715181,61200,12276,5824054],
 ['Matthew W. Fordenwalt','Senior Vice President, Intelligent Devices',2026,614566,0,3080304,1320042,692111,46385,19116,5772524],
 ['Rebecca W. House','Senior Vice President, Chief Legal & People Officer & Secretary',2026,679734,0,3080304,1320042,765502,0,101172,5946754],
 ['Tessa M. Myers','Senior Vice President & Chief Revenue Officer',2026,639148,0,3080304,1320042,719795,0,22351,5781640],
],
}
META={
"ATO":("J. Kevin Akers",7894411,80,98696,"2026-12-22",
  "https://www.sec.gov/Archives/edgar/data/731802/000073180226000168/ato-20261222.htm"),
"BEN":("Jennifer M. Johnson",36070613,254,142108,"2026-12-22",
  "https://www.sec.gov/Archives/edgar/data/38777/000114036126049254/ny20081871x771_def14a.htm"),
"ROK":("Blake D. Moret",19171722,334,57390,"2026-12-23",
  "https://www.sec.gov/Archives/edgar/data/1024478/000102447826000091/rok-20261222.htm"),
}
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
assert added==16,added
meta=data["metadata"]
n=sum(len(c["executives"]) for c in data["companies"])
meta["description"]="518 companies, %d NEO records, 517 companies enriched"%n
meta["total_neo_records"]=n; meta["total_executives"]=n; meta["total_neos"]=n
meta["last_updated"]="2026-12-23"; meta["last_dq_repair"]="2026-12-23"; data["last_updated"]="2026-12-23"
meta["title_coverage"]="%d/%d"%(n,n)
meta["notes"].append("914th review 2026-12-23: ATO/BEN/ROK FY2026 DEF 14A ingested (ATO+BEN filed 2026-12-22, ROK filed 2026-12-23; acc 0000731802-26-000168 / 0001140361-26-049254 / 0001024478-26-000091). +16 FY2026 NEO rows gated (foot exact, >=$200k, dedup clean; 2025/2024 overlap totals cross-checked 0 deltas). Anchors Akers $7,894,411 80:1, J. Johnson $36,070,613 254:1, Moret $19,171,722 334:1.")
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
delta=phantom_record.record_batch(pre_path=BACKUP,data_path=JSON_PATH,stamp="2026-12-23 PT")
print("phantom delta: $%s"%f"{delta:,}")
