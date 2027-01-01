#!/usr/bin/env python3
"""Regression guard: chart sector-chip groups expose aria-pressed.

1021st review (2027-01-01): after the 1019th/1020th reviews gave the
filter chips and static chart toggles aria-pressed, the seven
dynamically built sector-chip groups in js/charts.js (pay anomaly,
tenure growth, tenure-gov crosstab, GER, volatility-tenure,
volatility-gov, SoP-volatility) still marked selection with a visual
.active fill only. The SoP-volatility group also had no refresh
helper at all, so its .active went stale after the first click.

Checks (static):
  A1 every allChip/chip className assignment for anomaly-chip /
     anomaly-sector-chip (16 sites: 7 builds x2 + vol-tenure update
     x2) is immediately followed by an aria-pressed mirror line.
  A2 the four _refresh*Chips helpers set aria-pressed from isActive.
  A3 vol-gov manual handlers re-sync aria-pressed group-wide (2).
  A4 _refreshSopVolChips exists, toggles .active + aria-pressed, and
     is called from both SoP-vol click handlers.

Usage: scripts/check_sector_chip_aria_pressed.py [--static-only]
Exit: 0 = pass; 1 = fail.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "js/charts.js")) as f:
    charts = f.read()

failures = []

# A1
sites = re.findall(
    r"^([ ]*)((?:allChip|chip))\.className = 'anomaly(?:-sector)?-chip'.*\n"
    r"\1\2\.setAttribute\('aria-pressed', \2\.classList\.contains\('active'\)",
    charts, re.M)
if len(sites) != 16:
    failures.append("A1: expected 16 build/update aria-pressed mirrors, "
                    "found %d" % len(sites))
total = len(re.findall(r"(?:allChip|chip)\.className = 'anomaly(?:-sector)?-chip'",
                       charts))
if total != 16:
    failures.append("A1: expected 16 chip className sites, found %d" % total)

# A2
n = charts.count("chip.setAttribute('aria-pressed', isActive ? 'true' : 'false')")
if n != 5:  # 4 refresh helpers + SoP helper
    failures.append("A2: expected 5 isActive aria-pressed sites, found %d" % n)
for fn in ("_refreshAnomalyChips", "_refreshTenureGrowthChips",
           "_refreshCrosstabChips", "_refreshGerChips"):
    body = charts.split("function %s()" % fn, 1)[-1].split("\nfunction ", 1)[0]
    if "aria-pressed" not in body:
        failures.append("A2: %s lacks aria-pressed" % fn)

# A3
n = charts.count("querySelectorAll('.anomaly-sector-chip').forEach(function(ch) "
                 "{ ch.setAttribute('aria-pressed'")
if n != 2:
    failures.append("A3: expected 2 vol-gov group syncs, found %d" % n)

# A4
if "function _refreshSopVolChips()" not in charts:
    failures.append("A4: _refreshSopVolChips missing")
if charts.count("_refreshSopVolChips();") != 2:
    failures.append("A4: expected 2 _refreshSopVolChips() calls, found %d"
                    % charts.count("_refreshSopVolChips();"))

if failures:
    print("FAIL check_sector_chip_aria_pressed")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("PASS check_sector_chip_aria_pressed A1-A4 "
      "(16 build/update mirrors, 5 refresh helpers, 2 vol-gov syncs)")
