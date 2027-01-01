#!/usr/bin/env python3
"""Regression guard: chart/network toggle groups expose aria-pressed.

1020th review (2027-01-01): after the 1019th review gave the
sector/role filter chips aria-pressed, the remaining static toggle
groups still marked selection with a visual .active fill only:
scatter axis presets (16), Top 10 mode (6), trend overlay series
(4), role-sector heatmap mode (2), and the PvP ring toggle (1).
Screen-reader users could not tell which preset/mode/series was on.
Every .active mutation in these groups now mirrors into
aria-pressed, and initial HTML states carry it.

Checks (static):
  A1 index.html: every button in the five groups carries
     aria-pressed, true exactly where class has active, with the
     expected group sizes (16/6/4/2/1).
  A2 js/charts.js: _syncPresetActiveState sets aria-pressed from
     the preset match.
  A3 js/charts.js: Top 10 click clears aria-pressed on the group
     and sets it on the chosen mode; trend overlay click re-syncs
     aria-pressed from .active for the whole group.
  A4 js/app.js: setRoleSectorMode sets aria-pressed on both mode
     buttons.
  A5 js/network.js: _setPvpRings and the ring-toggle init set
     aria-pressed from the enabled state.

Usage:
  scripts/check_chart_toggle_aria_pressed.py [--static-only]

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
html = read("index.html")
charts = read("js/charts.js")
app = read("js/app.js")
network = read("js/network.js")

# A1: initial HTML states, group sizes, pressed mirrors active
groups = {"scatter-preset-btn": 16, "top10-mode-btn": 6,
          "trend-overlay-btn": 4, "rs-mode-btn": 2,
          "pvp-ring-toggle": 1}
for cls, expected in groups.items():
    btns = re.findall(r'<button class="([^"]*\b%s\b[^"]*)"([^>]*)>'
                      % cls, html)
    if len(btns) != expected:
        failures.append("A1: %s expected %d buttons, found %d"
                        % (cls, expected, len(btns)))
    for classes, rest in btns:
        m = re.search(r'aria-pressed="(true|false)"', rest)
        if not m:
            failures.append("A1: %s button (%s) lacks aria-pressed"
                            % (cls, classes))
        elif (m.group(1) == "true") != ("active" in classes.split()):
            failures.append("A1: %s button (%s) aria-pressed=%s "
                            "does not mirror .active"
                            % (cls, classes, m.group(1)))

# A2: scatter preset sync
m = re.search(r"function _syncPresetActiveState\(\).*?\n\}", charts, re.S)
if not m or "setAttribute('aria-pressed', match" not in m.group(0):
    failures.append("A2: _syncPresetActiveState must set "
                    "aria-pressed from the preset match")

# A3: top10 + trend overlay mutations
if "b.setAttribute('aria-pressed', 'false')" not in charts or \
        "btn.setAttribute('aria-pressed', 'true')" not in charts:
    failures.append("A3: Top 10 mode click must clear/set "
                    "aria-pressed across the group")
m = re.search(r"function setupTrendOverlayToggle\(\).*?\n\}", charts, re.S)
if not m or "querySelectorAll('.trend-overlay-btn')" not in m.group(0) \
        or "b.classList.contains('active')" not in m.group(0) \
        or "setAttribute('aria-pressed'" not in m.group(0):
    failures.append("A3: trend overlay click must re-sync "
                    "aria-pressed from .active for the group")

# A4: role-sector mode
m = re.search(r"window\.setRoleSectorMode = function.*?\n    \};",
              app, re.S)
if not m or m.group(0).count("setAttribute('aria-pressed'") < 2:
    failures.append("A4: setRoleSectorMode must set aria-pressed "
                    "on both mode buttons")

# A5: PvP ring toggle
if "toggle.setAttribute('aria-pressed', _pvpRingsEnabled" not in network:
    failures.append("A5: _setPvpRings must set aria-pressed from "
                    "the enabled state")
if "toggle.setAttribute('aria-pressed', 'true')" not in network:
    failures.append("A5: PvP ring init must set aria-pressed=true")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_chart_toggle_aria_pressed "
      "(A1 29 buttons in 5 groups, A2 scatter sync, "
      "A3 top10+trend, A4 role-sector, A5 pvp ring)")
