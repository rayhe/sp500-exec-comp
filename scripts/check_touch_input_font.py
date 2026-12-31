#!/usr/bin/env python3
"""Regression guard: touch text-entry controls keep a 16px floor.

1009th review (2026-12-31): every text input and select was sized
0.72-0.85rem (11.5-13.6px). Below 16px, iOS Safari auto-zooms on
focus and does not zoom back on blur, leaving the dashboard shifted
after one search tap. css/modern.css raises text-entry controls to
16px under (pointer:coarse) only.

Checks (static):
  A1 modern.css has the (pointer:coarse) block with font-size:16px.
  A2 the block names every current text-entry control class
     (search-box, network-search-box, path-finder-search-box inputs,
     af-select, scatter-metric-select, cross-sector-pair-select).
  A3 the block covers generic input types, select and textarea.
  A4 range/checkbox controls are not in the block (no zoom trigger,
     keep their scoped sizing).
  A5 index.html viewport does not disable zoom (no maximum-scale /
     user-scalable=no workaround).

Usage:
  scripts/check_touch_input_font.py

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


failures = []
modern = read("css/modern.css")
index = read("index.html")

m = re.search(r"@media \(pointer:coarse\)\{(.*?)\n\}", modern, re.S)
block = m.group(1) if m else ""
if not block or "font-size:16px" not in block:
    failures.append("A1: modern.css missing (pointer:coarse) 16px block")

for sel in (".search-box input", ".network-search-box input",
            ".path-finder-search-box input", ".af-select",
            ".scatter-metric-select", ".cross-sector-pair-select"):
    if sel not in block:
        failures.append("A2: coarse block missing selector %s" % sel)

for sel in ('input[type="text"]', 'input[type="search"]', "select",
            "textarea"):
    if sel not in block:
        failures.append("A3: coarse block missing generic %s" % sel)

for sel in ('input[type="range"]', 'input[type="checkbox"]'):
    if sel in block:
        failures.append("A4: coarse block should not restyle %s" % sel)

if "maximum-scale" in index or "user-scalable=no" in index:
    failures.append("A5: viewport disables zoom (accessibility regression)")

if failures:
    for failure in failures:
        print("FAIL", failure)
    sys.exit(1)

print("PASS check_touch_input_font (A1-A5)")
