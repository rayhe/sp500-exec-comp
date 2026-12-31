#!/usr/bin/env python3
"""Regression guard: automatic text inflation stays pinned at 100%.

1010th review (2026-12-31): no text-size-adjust was declared
anywhere, so iOS Safari's default (auto) inflates small text in
landscape, reflowing the dense tables/cards and invalidating the
measured sticky-header offsets, then shrinks it back in portrait.
css/modern.css pins html to 100% (prefixed + standard). Pinch zoom
stays enabled; only automatic inflation is stopped.

Checks (static):
  A1 modern.css declares -webkit-text-size-adjust:100% (iOS form).
  A2 modern.css declares standard text-size-adjust:100%.
  A3 both declarations sit on an html rule.
  A4 no stylesheet uses text-size-adjust:none (can block desktop
     zoom scaling) or auto (re-enables inflation).
  A5 index.html viewport does not disable zoom (no maximum-scale /
     user-scalable=no), so user scaling remains available.

Usage:
  scripts/check_text_size_adjust.py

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
style = read("css/style.css")
index = read("index.html")

if "-webkit-text-size-adjust:100%" not in modern:
    failures.append("A1: modern.css missing -webkit-text-size-adjust:100%")

# Standard property, not merely the tail of the prefixed one.
if not re.search(r"(?<!-webkit-)text-size-adjust:100%", modern):
    failures.append("A2: modern.css missing standard text-size-adjust:100%")

m = re.search(r"html\{([^}]*)\}", modern[modern.rfind("1010th review"):])
rule = m.group(1) if m else ""
if "-webkit-text-size-adjust:100%" not in rule or \
        not re.search(r"(?<!-webkit-)text-size-adjust:100%", rule):
    failures.append("A3: 100% declarations are not together on an html rule")

for name, css in (("modern.css", modern), ("style.css", style)):
    if re.search(r"text-size-adjust\s*:\s*(none|auto)", css):
        failures.append("A4: %s uses text-size-adjust none/auto" % name)

if "maximum-scale" in index or "user-scalable=no" in index:
    failures.append("A5: viewport disables zoom (accessibility regression)")

if failures:
    for failure in failures:
        print("FAIL", failure)
    sys.exit(1)

print("PASS check_text_size_adjust (A1-A5)")
