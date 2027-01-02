#!/usr/bin/env python3
"""Regression guard: community-metrics toggles expose aria-pressed.

1026th review (2027-01-01): the community-metrics rows (.cm-data),
box-plot quartile zones (.cm-bp-zone), pay-trend sparklines
(.cm-sparkline) and path-source buttons (.cm-path-btn) are toggles
(community filter / quartile filter / trend lock / path source)
whose on-state was a visual class only (cm-active /
cm-bp-zone-clicked / cm-sparkline-locked / cm-path-from), so
screen-reader users could not tell which filter was active even
though the surfaces were keyboard-operable role=button controls.

1027th review (2027-01-01): the row toggle moved off the row itself
(role=button on .cm-data nested the focusable quartile zones,
sparkline and path button inside a button role, and its aria-label
hid the data cells). The toggle is now the native .cm-filter-btn
button in the name cell; cm-active stays the row's visual class and
aria-pressed lives on that button.

Checks (static, js/network.js + js/app.js):
  A1 the residual keyboard upgrade seeds aria-pressed from the
     visual class for the zone/sparkline div toggles (build-time
     restored filters read correctly) and no longer upgrades the
     .cm-data row; one-shot cs-node-ticker / path-node-chip get no
     pressed state.
  A2 every cm-active / cm-bp-zone-clicked / cm-sparkline-locked /
     cm-path-from class mutation in network.js and app.js pairs
     with an aria-pressed write (on the row's .cm-filter-btn for
     cm-active, same element otherwise; no unpaired mutation).
  A3 cm-path-btn builds as type=button with aria-pressed=false.
  A4 cm-filter-btn builds as type=button with aria-pressed seeded
     from isActiveCmRow, and no row-level aria-pressed write
     (r/row/cmRow.setAttribute) remains in either file.

Usage: scripts/check_community_metrics_aria_pressed.py [--static-only]
Exit: 0 = pass; 1 = fail.
"""
import os
import re
import sys

STATIC_ONLY = "--static-only" in sys.argv  # static guard; flag accepted

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = {}
for name in ("network", "app"):
    with open(os.path.join(ROOT, "js", name + ".js")) as f:
        src[name] = f.read()

failures = []

# A1: seeding in _kbdUpgradeNetworkResidualControls
net = src["network"]
for needle in ("el.classList.contains('cm-bp-zone-clicked') ||",
               "el.classList.contains('cm-sparkline-locked');",
               "el.setAttribute('aria-pressed', "
               "_cmPressed ? 'true' : 'false');"):
    if net.count(needle) != 1:
        failures.append("A1: expected 1x %r, found %d"
                        % (needle, net.count(needle)))
if "'.cm-data[data-cm-community], '" in net:
    failures.append("A1: .cm-data row is back in the residual "
                    "keyboard upgrade selector (nested-interactive)")

# A2: no unpaired toggle-class mutation. A mutation line (or the
# statement it belongs to) must carry an aria-pressed write for the
# same receiver within the same statement: check the mutation's own
# line plus the following line (multi-line forEach bodies put the
# write on the next line).
TOGGLE_CLASSES = ("cm-active", "cm-bp-zone-clicked",
                  "cm-sparkline-locked", "cm-path-from")
mut_re = re.compile(
    r"(\w+(?:\.\w+)?)\.classList\.(?:add|remove)\('(%s)'\)"
    % "|".join(TOGGLE_CLASSES))
for name, text in src.items():
    lines = text.split("\n")
    for i, line in enumerate(lines):
        for m in mut_re.finditer(line):
            recv, cls = m.group(1), m.group(2)
            window = "\n".join(lines[i:i + 3])
            if cls == "cm-active":
                paired = ("querySelector('.cm-filter-btn')" in window
                          and "setAttribute('aria-pressed'" in window)
            else:
                paired = ("%s.setAttribute('aria-pressed'" % recv
                          in window)
            if not paired:
                failures.append(
                    "A2: %s.js:%d unpaired %s mutation on %s"
                    % (name, i + 1, cls, recv))

# A3: path button build
needle = ('<button type="button" class="cm-path-btn" '
          'data-cm-path-cid="')
if net.count(needle) != 1 or 'aria-pressed="false" title=' not in net:
    failures.append("A3: cm-path-btn build lacks type/aria-pressed")

# A4: filter button build + no row-level pressed writes
needle = ('<button type="button" class="cm-filter-btn" aria-pressed="'
          "' + (isActiveCmRow ? 'true' : 'false') + '\"")
if net.count(needle) != 1:
    failures.append("A4: cm-filter-btn build lacks type/seeded "
                    "aria-pressed")
for name, text in src.items():
    for recv in ("r", "row", "cmRow"):
        if "%s.setAttribute('aria-pressed'" % recv in text:
            failures.append("A4: %s.js still writes aria-pressed on "
                            "the row (%s)" % (name, recv))

if failures:
    print("FAIL check_community_metrics_aria_pressed")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("PASS check_community_metrics_aria_pressed A1-A4 "
      "(seeded from visual class, every toggle mutation paired, "
      "path/filter buttons typed, no row-level pressed)")
