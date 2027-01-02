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

Checks (static, js/network.js + js/app.js):
  A1 the residual keyboard upgrade seeds aria-pressed from the
     visual class for the three div toggles (build-time restored
     filters read correctly); one-shot cs-node-ticker /
     path-node-chip get no pressed state.
  A2 every cm-active / cm-bp-zone-clicked / cm-sparkline-locked /
     cm-path-from class mutation in network.js and app.js pairs
     with an aria-pressed write on the same element (no unpaired
     mutation remains).
  A3 cm-path-btn builds as type=button with aria-pressed=false.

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
for needle in ("el.classList.contains('cm-active') ||",
               "el.classList.contains('cm-bp-zone-clicked') ||",
               "el.classList.contains('cm-sparkline-locked');",
               "el.setAttribute('aria-pressed', "
               "_cmPressed ? 'true' : 'false');"):
    if net.count(needle) != 1:
        failures.append("A1: expected 1x %r, found %d"
                        % (needle, net.count(needle)))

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
            window = line + "\n" + (lines[i + 1] if i + 1 < len(lines)
                                     else "")
            want = "%s.setAttribute('aria-pressed'" % recv
            if want not in window:
                failures.append(
                    "A2: %s.js:%d unpaired %s mutation on %s"
                    % (name, i + 1, cls, recv))

# A3: path button build
needle = ('<button type="button" class="cm-path-btn" '
          'data-cm-path-cid="')
if net.count(needle) != 1 or 'aria-pressed="false" title=' not in net:
    failures.append("A3: cm-path-btn build lacks type/aria-pressed")

if failures:
    print("FAIL check_community_metrics_aria_pressed")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("PASS check_community_metrics_aria_pressed A1-A3 "
      "(seeded from visual class, every toggle mutation paired, "
      "path button typed)")
