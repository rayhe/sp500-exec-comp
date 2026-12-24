#!/usr/bin/env python3
"""Regression guard: the 10 queued component_mismatch rows stay filing-verbatim.

The 2026-10-28 10:00 PT run (256th review) closed the queued candidate
from the 255th run: the ten FRT/MOS/NEE/RF/XYZ component_mismatch rows
were re-read against their primary 2026 DEF 14A SCTs (not relabeled on
stored arithmetic alone). Every row is filing-verbatim and every gap is
filing-side, so the component_mismatch labels were RETAINED:
  FRT Wood 2025 / Guglielmone 2024+2023 / Becker 2024: $1 gaps
    (e.g. Wood 1,000,000 + 7,554,434 + 1,350,000 + 24,712 = 9,929,146
     vs printed total 9,929,147, d33770ddef14a.htm).
  NEE Crews 2023: $1 gap (4,418,557 vs 4,418,556, tm261592-1_def14a.htm).
  XYZ Grassadonia 2025 / Weber 2025: $1 gaps (sq-20260423.htm).
  MOS Swager 2024: filing printed total 2,588,145 omits all-other
    229,482; components sum to 2,817,627 (mos-20260415.htm).
  RF Turner 2023: SCT columns sum to 9,222,778 vs printed 9,217,718
    (gap 5,060); Keenan 2023: 2,702,752 vs 2,701,572 (gap 1,180)
    (rf-20260323.htm; stored all-other values follow the SCT
    footnote breakdowns, per the records' own notes).
The same run re-checked VMRK on EDGAR (CIK 906107): still no
post-merger Vivmark DEF 14A; latest DEF 14A remains the 2026-04-14
pre-merger EQR proxy, acc. 0001193125-26-155007.

Checks (all static):
  S1 all 10 rows carry a _reverify_20261028 note.
  S2 VMRK _index_note carries the 2026-10-28 recheck stamp.
  S3 dataset counts unchanged: 518 companies, 7,123 NEO rows,
     component_mismatch 35, verified_total 7088.
     (Baseline moved 2026-10-29, 270th review: MSFT FY2026 proxy batch
      added 5 verified NEO rows; 7079->7084, 7047->7052. Baseline moved
      2026-10-29, 271st review: CSCO + ORCL FY2026 proxy batch added
      12 verified NEO rows (4 CSCO + 8 ORCL) and 1 component_mismatch
      row (CSCO Subaiya 2026, $1 filing-side gap kept verbatim);
      7084->7097, 7052->7064, mismatch 32->33. Baseline moved
      2026-10-29, 272nd review: AZO/FDS/CPRT/CLX/CPB FY2026 proxy batch
      added 25 verified NEO rows + 1 component_mismatch row (FDS
      Viswanathan 2026, $1 filing-side gap kept verbatim) and relabeled
      CLX Bellet 2025 verified->component_mismatch ($1 filer-side gap in
      the 2025 proxy, confirmed by the 2026 proxy's restatement);
      7097->7123, 7064->7088, mismatch 33->35.)

Usage:
  scripts/check_mismatch_reverify_20261028.py
  scripts/check_mismatch_reverify_20261028.py --static-only

Exit: 0 = all checks pass; 1 = a check failed.

Honors the pre-commit auto-discovery CONTRACT: named scripts/check_<thing>.py
and contains the literal "--static-only" in sys.argv.
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(REPO, "data", "compensation.json")

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL") + ": " + name + ((" - " + detail) if detail else ""))


def static_checks():
    d = json.load(open(DATA, encoding="utf-8"))
    by_ticker = {c["ticker"]: c for c in d["companies"]}

    wanted = [
        ("MOS", "Karen A. Swager", 2024),
        ("RF", "John M. Turner, Jr", 2023),
        ("RF", "David R. Keenan", 2023),
        ("FRT", "Donald C. Wood", 2025),
        ("FRT", "Daniel Guglielmone", 2024),
        ("FRT", "Daniel Guglielmone", 2023),
        ("FRT", "Dawn M. Becker", 2024),
        ("NEE", "Terrell Kirk Crews II", 2023),
        ("XYZ", "Brian Grassadonia", 2025),
        ("XYZ", "Arnaud Weber", 2025),
    ]
    missing = []
    for tick, name, year in wanted:
        recs = [e for e in by_ticker[tick].get("executives", [])
                if e.get("name") == name and e.get("year") == year]
        if len(recs) != 1 or "_reverify_20261028" not in recs[0]:
            missing.append("%s %s %d" % (tick, name, year))
    check("S1 all 10 queued rows carry _reverify_20261028",
          not missing, "" if not missing else "missing: " + ", ".join(missing))

    vmrk = by_ticker["VMRK"]
    s2 = "Re-checked 2026-10-28" in vmrk.get("_index_note", "")
    check("S2 VMRK _index_note carries the 2026-10-28 recheck stamp",
          s2, "" if s2 else "VMRK recheck stamp missing")

    total = sum(len(c.get("executives", [])) for c in d["companies"])
    mismatch = sum(1 for c in d["companies"] for e in c.get("executives", [])
                   if e.get("_total_source") == "component_mismatch")
    # S3 baseline moved 2026-10-29 (270th review): MSFT FY2026 proxy batch
    # added 5 verified NEO rows -> 7079->7084 rows, verified_total 7047->7052.
    # S3 baseline moved 2026-10-29 (271st review): CSCO + ORCL FY2026 proxy
    # batch added 12 verified + 1 mismatch rows -> 7084->7097 rows,
    # verified_total 7052->7064, mismatch 32->33.
    # S3 baseline moved 2026-10-29 (272nd review): AZO/FDS/CPRT/CLX/CPB
    # FY2026 proxy batch added 25 verified + 1 mismatch rows, and CLX
    # Bellet 2025 relabeled verified->mismatch -> 7097->7123 rows,
    # verified_total 7064->7088, mismatch 33->35.
    # S3 baseline moved 2026-10-29 (273rd review): EL/NWSA/FOX/FOXA/JKHY
    # FY2026 proxy batch added 24 verified rows (incl. NWSA Allen 2024
    # gap-fill from the 2026-proxy SCT) -> 7123->7147 rows,
    # verified_total 7088->7112, mismatch unchanged at 35.
    # S3 baseline moved 2026-10-29 (274th review): KLAC/LRCX/STX/WDC/MDT
    # FY2026 proxy batch added 27 verified rows (25 FY2026 SCT + LRCX
    # Vahedi 2025/2024 gap-fill from the 2026-proxy SCT) and 3 new
    # component_mismatch rows (MDT Martha/Pieton/Wall FY2026 $1 gaps)
    # -> 7147->7174 rows, verified_total 7112->7136, mismatch 35->38.
    # S3 baseline moved 2026-10-29 (275th review): RMD/SYY/SNDK/LITE/COHR
    # FY2026 proxy batch added 23 verified rows and 4 new
    # component_mismatch rows (SNDK Goeckeler/Shek, LITE Kim/Retort
    # FY2026 $1 filing-side gaps) -> 7174->7201 rows,
    # verified_total 7136->7159, mismatch 38->42.
    # S3 baseline moved 2026-10-30 (276th review): PANW/ADP/AMCR/PAYX
    # FY2026 proxy batch added 22 verified rows (21 FY2026 SCT rows +
    # PAYX Ante 2025 gap-fill from the 2026-proxy SCT); TSLA 2026-10-19
    # DEF 14A overlap cross-check, 0 deltas -> 7201->7223 rows,
    # verified_total 7159->7181, mismatch unchanged at 42.
    # S3 baseline moved 2026-10-30 (277th review): BR/CAG/CAH/CTAS/DRI
    # FY2026 proxy batch added 30 verified rows (28 FY2026 SCT rows +
    # CAG McGough 2025/2024 + DRI Burrowes/Martin 2024 + DRI Broad
    # 2025/2024 gap-fills from the 2026-proxy SCTs) and 2 new
    # component_mismatch rows (DRI Cardenas 2026 + DRI Broad 2025 $1
    # filing-side gaps); 7 stored column-shift parse errors repaired
    # filing-verbatim (CAG O'Mara 2025, CAH 2025 x5, CAH Mayer 2024);
    # 2 CAG Connolly restatements documented not overwritten ->
    # 7223->7255 rows, verified_total 7181->7211, mismatch 42->44.
    # S3 baseline moved 2026-10-30 (278th review): GIS/FDX/PG/PH/TPR
    # FY2026 proxy batch added 37 verified rows (28 FY2026 SCT rows +
    # GIS Thissen 2025/2024 + PG 2021-22 x5 gap-fills from the 2026/2024
    # proxies); 12 stored column-shift parse errors repaired
    # filing-verbatim (FDX Dietrich/Krishnasamy 2024, PH 2024 x4,
    # PG 2023/2022 x6); PG fiscal-year relabel 2025->2026, 2024->2025
    # (end-year convention) -> 7255->7286 rows,
    # verified_total 7211->7242, mismatch unchanged at 44.
    # S3 baseline moved 2026-10-30 (283rd review): TECH/EA FY2026 + K FY2024
    # 10-K/A batch added 16 verified rows (6 TECH + 5 EA + 5 K FY2026/FY2024
    # SCT rows) and relabeled 1 row verified->component_mismatch (TECH
    # Kelderman 2025, $1 filer-side slip, re-read digit-by-digit from the
    # raw 10-K/A HTML) -> 7286->7302 rows, verified_total 7242->7257,
    # mismatch 44->45.
    # S3 baseline moved 2026-11-01 (305th review): missing-NEO restoration
    # batch added 3 verified anchor-year rows (VZ Sampath + Malady 2025,
    # KVUE Ruh 2025, all filing-verbatim from the 2026 DEF 14A SCTs)
    # -> 7302->7305 rows, verified_total 7257->7260, mismatch unchanged
    # at 45.
    # S3 baseline moved 2026-11-01 (307th review): CLX Bellet 2025
    # restatement resolution - the 2026 DEF 14A SCT restates the FY2025
    # total to $2,622,296 (the component sum); row repaired
    # filing-verbatim and relabeled component_mismatch->verified ->
    # rows unchanged at 7305, verified_total 7260->7261, mismatch 45->44.
    # S3 baseline moved 2026-11-01 (310th review): GLW variant-D repair
    # added 2 verified anchor-company NEO rows (A. Hal Nelson III
    # 2025/2024, filing-verbatim from the 2026 DEF 14A SCT; the 2024 row
    # carries the filing's own $1 gap, stored verbatim per taxonomy) ->
    # 7305->7307 rows, verified_total 7261->7263, mismatch unchanged
    # at 44.
    # S3 baseline moved 2026-11-02 (316th review): VRTX Tatsis 2024
    # missing-row restoration added 1 verified row (filing-verbatim from
    # the 2026 DEF 14A SCT) -> 7307->7308 rows, verified_total 7263->7264,
    # mismatch unchanged at 44.
    # S3 baseline moved 2026-11-02 (320th review): ARE Diamond 2024
# missing-NEO restoration (filing-verbatim from the 2026 DEF 14A
# SCT) -> 7317->7318 rows, verified_total 7273->7274, mismatch
# unchanged at 44.
# S3 baseline moved 2026-11-02 (317th review): FDX missing-NEO
    # restoration added 8 verified rows (Allen x2, Carter x3, Lenz x3,
    # filing-verbatim from the 2024 DEF 14A SCT) -> 7308->7316 rows,
    # verified_total 7264->7272, mismatch unchanged at 44.
    # S3 baseline moved 2026-11-24 (582nd review): Micron FY2026 SCT
    # (2026 DEF 14A) added 5 verified FY2026 rows (Mehrotra
    # $39,723,944; Murphy; Bhatia; DeBoer; Sadana - FY2026 NEO sum
    # $95,066,015) plus 2 restored FY2023 rows (Sadana, Murphy - the
    # 2023 row previously carried Sadana's name on Mehrotra's SCT
    # figures, re-attributed filing-verbatim) -> 7318->7325 rows,
    # verified_total 7274->7281, mismatch unchanged at 44.
    # S3 baseline moved 2026-11-26 (595th review): Intuit FY2026 SCT
    # (2026 DEF 14A, filed 2026-11-25) added 5 verified FY2026 rows
    # (Goodarzi $36,784,881; Aujla; Hanebrink; Hilliard; Hotz - FY2026
    # NEO sum $89,428,891; 4 overlap rows filing-verbatim, 0 deltas)
    # -> 7325->7330 rows, verified_total 7281->7286, mismatch
    # unchanged at 44.
    # S3 baseline moved 2026-12-09 (750th review): Costco FY2026 SCT
    # (2026 DEF 14A, filed 2026-12-09) added 5 verified FY2026 rows
    # (Vachris $14,915,361; Millerchip; Frates; Riel; Polit - FY2026
    # NEO sum $39,548,159; 8 overlap rows filing-verbatim, 0 deltas)
    # -> 7330->7335 rows, verified_total 7286->7291, mismatch
    # unchanged at 44.
    # S3 baseline moved 2026-12-10 (761st review): Jabil FY2026 SCT
    # (2026 DEF 14A, filed 2026-12-10) added 5 verified FY2026 rows
    # (Dastoor $18,793,429; Hebard; Borges; Crowley; Priestley -
    # FY2026 NEO sum $44,785,748; 7 overlap rows filing-verbatim,
    # 0 deltas) -> 7335->7340 rows, verified_total 7291->7296,
    # mismatch unchanged at 44.
    # S3 baseline moved 2026-12-17 (848th review): December FY2026
    # batches landed without moving this pin - 845th review V/APD/DHI/
    # EMR/HRL/TSN/BDX +37 rows (mismatch 44->50, verified 7296->7327),
    # 846th review ACN +5 verified rows, 847th review J +6 rows
    # (mismatch 50->53, verified 7332->7335) -> 7340->7388 rows,
    # verified_total 7296->7335, mismatch 44->53.
    # S3 baseline moved 2026-12-23 (916th review): 914th review
    # ATO/BEN/ROK FY2026 DEF 14A ingest landed without moving this
    # pin - +16 NEO rows (15 foot-exact verified, BEN Murphy $1
    # filing-side rounding as component_mismatch) -> 7388->7404
    # rows, verified_total 7335->7350, mismatch 53->54.
    # S3 baseline moved 2026-12-23 (920th review): 917th review SMCI
    # FY2026 DEF 14A ingest (filed 2026-12-23, acc
    # 0001375365-26-000029) landed without moving this pin - +5 NEO
    # rows, all foot-exact verified -> 7404->7409 rows,
    # verified_total 7350->7355, mismatch unchanged at 54.
    s3 = (len(d["companies"]) == 518 and total == 7409 and mismatch == 54
          and d["metadata"]["data_quality"]["verified_total"] == 7355)
    check("S3 counts unchanged (518 / 7409 / mismatch 54 / verified 7355)",
          s3, "" if s3 else "counts drifted: %d companies, %d rows, %d mismatch"
          % (len(d["companies"]), total, mismatch))


def main():
    static_only = "--static-only" in sys.argv
    static_checks()
    bad = [n for n, ok, _ in results if not ok]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
