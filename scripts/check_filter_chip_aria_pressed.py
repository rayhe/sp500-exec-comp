#!/usr/bin/env python3
"""Regression guard: sector/role filter chips expose aria-pressed.

1019th review (2027-01-01): the sector chips (#sector-chips) and
role chips (.role-chip) marked the selected filter with a visual
.active fill only. No aria-pressed existed on either group, so
screen-reader users tabbing the filters got no indication of which
sector/role was selected (the PvP toggle and compare buttons
already exposed aria-pressed; these two primary filter groups did
not). Sector state centralizes in updateSectorChipStates, which
now sets aria-pressed per chip; role .active is mutated from the
click handler, deep-link restore, and six reset paths, each of
which now calls syncRoleChipPressed() after toggling classes.
Initial build states carry aria-pressed too, and the full-reset
document-wide '.chip' sweeps (app.js x2, charts.js x1) re-sync via
updateSectorChipStates. Combined-filter indicator chips are
deliberately excluded: they are remove buttons, not toggles.

Checks (static):
  A1 js/app.js: updateSectorChipStates sets aria-pressed from
     .active, scoped to non-indicator sector chips.
  A2 js/app.js: build sites set initial aria-pressed (All=true,
     sector=false, role mirrors its active class).
  A3 js/app.js: every .role-chip .active mutation site syncs via
     syncRoleChipPressed() nearby; at least the 8 known sites.
  A4 js/app.js + js/charts.js: every document-wide '.chip' sweep
     re-syncs sector aria-pressed via updateSectorChipStates
     nearby.

Usage:
  scripts/check_filter_chip_aria_pressed.py [--static-only]

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_ONLY = "--static-only" in sys.argv  # static guard; flag accepted


def read(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


failures = []
app = read("js/app.js")
charts = read("js/charts.js")

# A1: central sector sync
m = re.search(r"function updateSectorChipStates.*?\n\}", app, re.S)
if not m:
    failures.append("A1: updateSectorChipStates not found")
else:
    body = m.group(0)
    if "#sector-chips .chip:not(.combined-filter-chip)" not in body:
        failures.append("A1: sector sync must stay scoped to "
                        "non-indicator chips")
    if "setAttribute('aria-pressed'" not in body or \
            "classList.contains('active')" not in body:
        failures.append("A1: updateSectorChipStates must set "
                        "aria-pressed from .active")

# A2: initial build states
for needle, label in (
        ("allChip.setAttribute('aria-pressed', 'true')", "All chip"),
        ("chip.setAttribute('aria-pressed', 'false')", "sector chip"),
        ("chip.setAttribute('aria-pressed', chip.className", "role chip")):
    if needle not in app:
        failures.append("A2: initial aria-pressed missing for %s"
                        % label)

# A3: every role-chip mutation site syncs
lines = app.splitlines()
sites = 0
for i, line in enumerate(lines):
    if "'.role-chip'" not in line or "querySelectorAll" not in line:
        continue
    if "syncRoleChipPressed" in line:
        continue
    window = "\n".join(lines[i:i + 9])
    if "classList" not in window:
        continue
    if "setAttribute('aria-pressed'" in window:
        continue  # the syncRoleChipPressed definition itself
    sites += 1
    if "syncRoleChipPressed()" not in window:
        failures.append("A3: role-chip .active mutation at "
                        "js/app.js:%d does not sync aria-pressed"
                        % (i + 1))
if sites < 8:
    failures.append("A3: expected >=8 role-chip mutation sites, "
                    "found %d (guard may be stale)" % sites)
if "function syncRoleChipPressed()" not in app:
    failures.append("A3: syncRoleChipPressed definition missing")

# A4: document-wide '.chip' sweeps re-sync sector pressed
sweeps = 0
for name, src in (("js/app.js", app), ("js/charts.js", charts)):
    slines = src.splitlines()
    for i, line in enumerate(slines):
        if "querySelectorAll('.chip')" not in line:
            continue
        sweeps += 1
        window = "\n".join(slines[i:i + 10])
        if "updateSectorChipStates(" not in window:
            failures.append("A4: '.chip' sweep at %s:%d does not "
                            "re-sync sector aria-pressed"
                            % (name, i + 1))
if sweeps < 3:
    failures.append("A4: expected >=3 '.chip' sweeps, found %d "
                    "(guard may be stale)" % sweeps)

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_filter_chip_aria_pressed "
      "(A1 sector sync, A2 initial states, A3 %d role sites, "
      "A4 %d chip sweeps)" % (sites, sweeps))
