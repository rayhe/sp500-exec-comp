#!/usr/bin/env python3
"""Regression guard: controls do not select text / long-press callout.

1016th review (2027-01-01): only a handful of sortable headers
declared user-select:none (style.css); generic buttons, chips, nav
links, legend items and toggle labels selected their label text on
double-click/double-tap and raised the iOS long-press callout.
css/modern.css now scopes user-select:none (plus the -webkit-
prefix and -webkit-touch-callout:none) to controls only, leaving
table cells, prose, figures and text inputs selectable.

Checks (static):
  A1 modern.css has a rule covering button/.chip/.section-nav-link/
     .legend-item/.density-preset/summary/label with user-select:none.
  A2 the same rule carries -webkit-user-select:none and
     -webkit-touch-callout:none (Safari/iOS).
  A3 no blanket rule: modern.css never sets user-select:none on
     body/html/*/td/p (data and prose stay copyable).

Usage:
  scripts/check_control_no_select.py [--static-only]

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
modern = re.sub(r"/\*.*?\*/", "", read("css/modern.css"), flags=re.S)
rules = [(m.group(1).strip(), m.group(2))
         for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", modern)]

want = {"button", ".chip", ".section-nav-link", ".legend-item",
        ".density-preset", "summary", "label"}
control = None
for sel, body in rules:
    sels = {s.strip() for s in sel.split(",")}
    if want <= sels and "user-select:none" in body.replace(" ", ""):
        control = body
        break
if control is None:
    failures.append("A1: no control-scoped user-select:none rule "
                    "covering %s in modern.css" % sorted(want))
else:
    compact = control.replace(" ", "")
    if "-webkit-user-select:none" not in compact:
        failures.append("A2: control rule lacks -webkit-user-select:none")
    if "-webkit-touch-callout:none" not in compact:
        failures.append("A2: control rule lacks -webkit-touch-callout:none")

for sel, body in rules:
    if "user-select:none" in body.replace(" ", ""):
        sels = {s.strip() for s in sel.split(",")}
        bad = sels & {"body", "html", "*", "td", "p"}
        if bad:
            failures.append("A3: blanket user-select:none on %s; data "
                            "and prose must stay copyable" % sorted(bad))

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_control_no_select (A1-A3)")
