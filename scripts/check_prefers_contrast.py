#!/usr/bin/env python3
"""Regression guard: prefers-contrast queries use the valid `more` value.

1003rd review (2026-12-30): every high-contrast rule used
@media (prefers-contrast: high), which is not a valid value for the
feature (no-preference / less / more / custom), so the style.css
border/focus strengthening, the modern.css comp-bar and insight-hover
strengths, and the network.js canvas/minimap contrast branches were
dead code that never matched. All sites now query `more`, and
modern.css re-states strengthened warm-palette text/border variables
(its :root variables load after style.css and would otherwise
override style.css's high-contrast variable overrides).

Checks (static):
  S1 no `(prefers-contrast: high)` remains in css/ or js/.
  S2 `prefers-contrast: more` sites exist in style.css, modern.css
     and network.js (CSS blocks + canvas/minimap branches).
  S3 modern.css carries the strengthened-variable block for both
     themes.

Usage:
  scripts/check_prefers_contrast.py
  scripts/check_prefers_contrast.py --static-only

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


failures = []
files = {
    "css/style.css": read("css/style.css"),
    "css/modern.css": read("css/modern.css"),
    "js/network.js": read("js/network.js"),
    "js/app.js": read("js/app.js"),
    "js/charts.js": read("js/charts.js"),
}

for name, text in files.items():
    if "prefers-contrast: high" in text:
        failures.append("S1: %s still queries invalid prefers-contrast: high" % name)

for name in ("css/style.css", "css/modern.css", "js/network.js"):
    if "prefers-contrast: more" not in files[name]:
        failures.append("S2: %s has no prefers-contrast: more site" % name)

modern = files["css/modern.css"]
for needle in ("--text-muted:#c9c0ab", "--text-muted:#4c473c",
               "--border:rgba(239,235,226,.34)", "--border:rgba(27,26,23,.36)"):
    if needle not in modern:
        failures.append("S3: modern.css missing strengthened variable %s" % needle)

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS prefers-contrast: valid `more` value at all sites, "
      "strengthened warm variables in both themes")
