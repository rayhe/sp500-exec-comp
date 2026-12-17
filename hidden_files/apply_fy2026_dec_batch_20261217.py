#!/usr/bin/env python3
"""2026-12-17 FY2026 December DEF 14A enrichment batch (845th review).

Full-roster sweep (scripts/sweep_def14a_full_roster.py, 518 companies,
0 errors) found exactly 7 genuinely new DEF 14As not yet ingested,
all December 2026 filings for Sep/Oct fiscal year-ends, missed by the
morning FY2026-proxy watch: V (2026-12-09, acc 0001308179-26-000453),
APD (2026-12-10, 0001308179-26-000456), DHI (2026-12-11,
0000882184-26-000195), EMR (2026-12-11, 0000032604-26-000059),
HRL (2026-12-16, 0000048465-26-000079), TSN (2026-12-16,
0000100493-26-000089), BDX (2026-12-17, 0001628280-26-079990).
Remaining sweep flags are known non-flags (7 same-accession, TSLA
verified 433rd, VMRK no-stored-filing, BX/ERIE/SKYD/FDXF no DEF 14A).
ACN/SMCI still PRE 14A only; not ingested.

37 FY2026 NEO rows added, every record gated: components foot to the
filed total within $2 (31 exact; 6 carry the filing's own $1 gap
verbatim, labeled component_mismatch per SBUX/FDS/CSCO precedent:
HRL Ghingo/Batcheler, BDX Polen/Roque/Garrison/Muhsin), total
>=$200k, clean names, no normalized (name,year) duplicates.
2025/2024 overlap totals in each new SCT cross-checked against
stored rows, 0 deltas. Anchors promoted to FY2026 PEO with filed
Item 402(u) ratio/median: V McInerney $36,721,661 245:1 $150,075;
APD Menezes $15,940,424 179:1 $89,246 (anchor moves off former CEO
Ghasemi); DHI Romanowski $23,620,634 174:1 $136,015 (ratio disclosure
uses $23,656,866 incl. benefits); EMR Karsanbhai $34,023,886 616:1
$55,252 (disclosure $34,049,755 incl. $25,869 benefits); HRL
Ettinger $4,826,110 81:1 $59,391 (interim CEO for all of FY2026,
ratio computed on him; Ghingo became CEO 2026-10-26, after fiscal
year-end -- CPRT precedent, anchor = FY PEO); TSN King $18,761,768
422:1 $44,489; BDX Polen $20,680,495 440:1 $47,002.
Column notes: APD no Option column, DHI no Bonus/Option columns,
BDX SAR Awards stored as option_awards; absent columns 0.
"""
import json, os, re, shutil, statistics, sys
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(HERE)
JSON_PATH=os.path.join(REPO,"data","compensation.json")
BACKUP=os.path.join(HERE,"compensation_backup_20261217_pre_fy2026decbatch.json")
shutil.copy2(JSON_PATH,BACKUP)
data=json.load(open(JSON_PATH,encoding="utf-8"))
companies={c["ticker"]:c for c in data["companies"]}
ROWS={'V': [['Ryan McInerney', 'Chief Executive Officer', 2026, 1505782, 0, 21344435, 7374994, 6000000, 3540, 492910, 36721661], ['Chris Suh', 'Chief Financial Officer', 2026, 953673, 0, 8432680, 2750034, 3040000, 0, 41000, 15217387], ['Paul Fabara', 'Chief Risk and Client Services Officer', 2026, 903478, 0, 5157514, 1875002, 2520000, 0, 40800, 10496794], ['Rajat Taneja', 'President, Technology', 2026, 1305000, 0, 11784953, 3750005, 4160000, 1845, 36000, 21037803], ['Kelly Mahon Tullier', 'Vice Chair, Chief People and Corporate Affairs Officer', 2026, 953673, 0, 6744777, 2125033, 2660000, 1592, 51200, 12536275]], 'APD': [['Eduardo Menezes', 'Chief Executive Officer', 2026, 1357692, 0, 11519036, 0, 2973210, 54, 90432, 15940424], ['Melissa N. Schaeffer', 'Executive Vice President and Chief Financial Officer', 2026, 818269, 0, 3415325, 0, 948750, 488, 54237, 5237069], ['Kurt Lefevere', 'Group President, Americas', 2026, 546886, 0, 1241769, 0, 836575, 47778, 798154, 3471162], ['Matthew Lepore', 'Executive Vice President, General Counsel, Chief Compliance Officer and Secretary', 2026, 675000, 0, 1396891, 0, 776250, 0, 49429, 2897570], ['Francesco Maione', 'Group President, EMEA and Asia', 2026, 700000, 0, 1655955, 0, 1127000, 166, 150892, 3634013]], 'DHI': [['David V. Auld', 'Executive Chairman', 2026, 700000, 0, 14018206, 0, 1953193, 208422, 80800, 16960621], ['Paul J. Romanowski', 'President and Chief Executive Officer', 2026, 700000, 0, 19804293, 0, 2929791, 105750, 80800, 23620634], ['Michael J. Murray', 'Executive Vice President and Chief Operating Officer', 2026, 500000, 0, 16704855, 0, 2441410, 88347, 60800, 19795412], ['Bill W. Wheat', 'Executive Vice President and Chief Financial Officer', 2026, 500000, 0, 12441942, 0, 1953193, 123218, 60800, 15079153]], 'EMR': [['S. L. Karsanbhai', 'President and Chief Executive Officer', 2026, 1604291, 0, 17473179, 10277400, 3720960, 0, 948056, 34023886], ['M. J. Baughman', 'Executive Vice President, Chief Financial Officer and Chief Accounting Officer', 2026, 909234, 0, 4368225, 0, 1216000, 14000, 371418, 6878877], ['R. R. Krishnan', 'Executive Vice President and Chief Operating Officer', 2026, 1016762, 0, 8736589, 10277400, 1600000, 0, 445639, 22076390], ['M. Tang', 'Senior Vice President, Secretary and Chief Legal Officer', 2026, 755057, 0, 2293311, 0, 844800, 11000, 276379, 4180547], ['S. Mitra', 'Group President', 2026, 871074, 0, 1911089, 0, 736320, 0, 365129, 3883612]], 'HRL': [['Jeffrey M. Ettinger', 'Former Interim Chief Executive Officer and Board Member', 2026, 1200000, 0, 0, 1575043, 1970000, 0, 81067, 4826110], ['Ash Bhumbla', 'Executive Vice President and Chief Financial Officer', 2026, 78077, 700000, 1200010, 0, 102262, 26904, 59185, 2166438], ['Paul R. Kuehneman', 'Vice President and Chief Accounting Officer and Interim Chief Financial Officer', 2026, 604531, 100000, 300006, 125147, 339637, 0, 43144, 1512465], ['John F. Ghingo', 'President and Chief Executive Officer and Board Member', 2026, 956962, 0, 800013, 799980, 1569637, 71439, 252070, 4450102], ['Colleen R. Batcheler', 'Senior Vice President, External Affairs, General Counsel and Corporate Secretary', 2026, 679438, 0, 500011, 499854, 704043, 49147, 95800, 2528292], ['William W. Bonifant', 'Group Vice President and Chief Supply Chain Officer', 2026, 353846, 300000, 387514, 387451, 255848, 25892, 154155, 1864706]], 'TSN': [['John H. Tyson', 'Chairman of the Board', 2026, 1857769, 40000000, 6000000, 0, 10857001, 0, 8526081, 67240851], ['Donnie King', 'President and Chief Executive Officer', 2026, 1662000, 0, 12514801, 0, 3924030, 0, 660937, 18761768], ['Curt Calaway', 'Chief Financial Officer', 2026, 828346, 0, 3985605, 0, 929234, 0, 280644, 6023829], ['Adam Deckinger', 'Chief Legal & Administrative Officer', 2026, 862000, 0, 2922777, 0, 966790, 0, 224702, 4976269], ['Wes Morris', 'Chief Operating Officer', 2026, 691500, 700000, 5007333, 0, 668226, 0, 139990, 7207049], ['Devin Cole', 'Former Chief Operating Officer', 2026, 1032116, 0, 6442686, 0, 0, 0, 10815037, 18289839]], 'BDX': [['Thomas E. Polen', 'Chairman, Chief Executive Officer and President', 2026, 1405700, 0, 7841921, 7831972, 3104840, 71606, 424455, 20680495], ['Vitor Roque', 'Executive Vice President and Chief Financial Officer', 2026, 585729, 300000, 965031, 0, 617691, 8183, 129338, 2605971], ['Michael C. Feld', 'Executive Vice President and Chief Revenue Officer', 2026, 818125, 0, 3258695, 0, 972946, 0, 100585, 5150351], ['Michael D. Garrison', 'Former Executive Vice President and President, Medical Essentials and BioPharma Systems Segments', 2026, 792438, 0, 2793301, 0, 737104, 0, 102855, 4425697], ['Bilal Muhsin', 'Executive Vice President and President, Connected Care Segment', 2026, 800000, 750000, 5591737, 0, 1140000, 0, 30404, 8312142], ['Christopher J. DelOrefice', 'Former Executive Vice President and Chief Financial Officer', 2026, 141667, 0, 0, 0, 0, 0, 97296, 238963]]}
META={
 "V":("Ryan McInerney",36721661,245,150075,"2026-12-09","https://www.sec.gov/Archives/edgar/data/1403161/000130817926000453/v-20261209.htm"),
 "APD":("Eduardo Menezes",15940424,179,89246,"2026-12-10","https://www.sec.gov/Archives/edgar/data/2969/000130817926000456/apd-20261209.htm"),
 "DHI":("Paul J. Romanowski",23620634,174,136015,"2026-12-11","https://www.sec.gov/Archives/edgar/data/882184/000088218426000195/dhi-20261211.htm"),
 "EMR":("S. L. Karsanbhai",34023886,616,55252,"2026-12-11","https://www.sec.gov/Archives/edgar/data/32604/000003260426000059/emr-20261211.htm"),
 "HRL":("Jeffrey M. Ettinger",4826110,81,59391,"2026-12-16","https://www.sec.gov/Archives/edgar/data/48465/000004846526000079/hrl-20261215.htm"),
 "TSN":("Donnie King",18761768,422,44489,"2026-12-16","https://www.sec.gov/Archives/edgar/data/100493/000010049326000089/tsn-20261216.htm"),
 "BDX":("Thomas E. Polen",20680495,440,47002,"2026-12-17","https://www.sec.gov/Archives/edgar/data/10795/000162828026079990/bdx-20261217.htm"),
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
    c["source"]="SEC DEF 14A 2026 \u2014 FY2026 CEO"
    c["available_years"]=sorted({e["year"] for e in c["executives"]},reverse=True)
    c["neo_count"]=len(rows)
    c["total_neo_compensation"]=sum(r[-1] for r in rows)
    assert any(e["name"]==ceo and e["year"]==2026 and e["total"]==tot for e in c["executives"]),t
assert added==37,added
meta=data["metadata"]
n=sum(len(c["executives"]) for c in data["companies"])
meta["description"]="518 companies, %d NEO records, 517 companies enriched"%n
meta["total_neo_records"]=n; meta["total_executives"]=n; meta["total_neos"]=n
meta["last_updated"]="2026-12-17"; meta["last_dq_repair"]="2026-12-17"; data["last_updated"]="2026-12-17"
meta["title_coverage"]="%d/%d"%(n,n)
meta["notes"].append("845th review 2026-12-17: December FY2026 DEF 14A batch ingested (V/APD/DHI/EMR/HRL/TSN/BDX, filed 2026-12-09..17; full-roster sweep 518 companies 0 errors, these were the only genuinely new proxies; ACN/SMCI still PRE 14A). +37 FY2026 NEO rows gated (foot within $2, >=$200k, dedup clean); 6 rows keep the filing's own $1 arithmetic gap verbatim as component_mismatch (HRL Ghingo/Batcheler, BDX Polen/Roque/Garrison/Muhsin). Anchors promoted to FY2026 PEO with filed pay ratios (APD anchor Ghasemi->Menezes; HRL anchor = interim CEO Ettinger, FY2026 PEO per CPRT precedent, Ghingo took over after fiscal year-end).")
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
