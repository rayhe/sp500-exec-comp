#!/usr/bin/env python3
"""Regression guard: forced-colors (Windows High Contrast) support.

1000th review (2026-12-30): the page had no forced-colors rules, so the
UA stripped tinted active/selected fills and box-shadow focus rings,
and data-encoding surfaces lost their value-carrying colors.
css/modern.css now carries an @media (forced-colors: active) block:
system Highlight/HighlightText for active/selected states, a solid
Highlight focus outline, CanvasText badge borders, and
forced-color-adjust:none only on data-encoding surfaces (canvas,
comp-bars, heatmap cells, gradients).

Checks (static):
  S1 the forced-colors media block exists in css/modern.css.
  S2 active/selected states use Highlight background + HighlightText.
  S3 :focus-visible gets a solid Highlight outline.
  S4 data-encoding surfaces opt out via forced-color-adjust:none,
     and no blanket `*` opt-out exists.

Usage:
  scripts/check_forced_colors.py
  scripts/check_forced_colors.py --static-only

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = open(os.path.join(ROOT, "css", "modern.css")).read()

failures = []

m = re.search(r"@media \(forced-colors: active\)\{(.*)\}\s*$", CSS, re.S)
if not m:
    failures.append("S1: no @media (forced-colors: active) block at end of modern.css")
    block = ""
else:
    block = m.group(1)

if "background:Highlight" not in block or "color:HighlightText" not in block:
    failures.append("S2: active states missing Highlight/HighlightText pairing")
for sel in (".chip.active", ".control-btn.active", "tbody tr.selected"):
    if sel not in block:
        failures.append("S2: %s not covered in forced-colors block" % sel)

if ":focus-visible{outline:2px solid Highlight" not in block:
    failures.append("S3: focus-visible Highlight outline missing")

if "forced-color-adjust:none" not in block:
    failures.append("S4: data-encoding opt-out missing")
for sel in ("canvas", ".comp-bar", ".corr-cell"):
    if sel not in block:
        failures.append("S4: %s not in forced-color-adjust opt-out" % sel)
if re.search(r"(^|\})\s*\*\s*\{[^}]*forced-color-adjust", block):
    failures.append("S4: blanket * forced-color-adjust opt-out defeats the mode")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS forced-colors block: Highlight active states, focus outline, "
      "data-surface opt-out, no blanket opt-out")
