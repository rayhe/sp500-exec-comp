#!/usr/bin/env python3
"""Regression guard: JS canvas/SVG theme colors follow Proxy Ledger.

1008th review (2026-12-31): the Dec 28 redesign moved CSS to the warm
ledger palette, but JS-drawn chart/network text still hardcoded the
pre-redesign cool pair #e4e4e7 (dark) / #1a1a2e (light) in 59 places
across app.js, charts.js and network.js, and the muted/secondary
helpers returned cool greys (#6b7280 both themes, #a1a1aa/#4b5563).
Dark muted text sat at 3.84:1 on the ledger background; the ledger
--text-muted token is 6.01:1.

Checks (static):
  J1 no #e4e4e7 / #1a1a2e remains in any js/*.js file.
  J2 getThemeTextColor/Muted/Secondary in app.js return exactly the
     css/modern.css --text-primary/--text-muted/--text-secondary
     values for dark and light (parsed from the stylesheet, so a
     future palette change fails here until JS follows).
  J3 the ledger text tokens themselves are present in modern.css.

Usage:
  scripts/check_js_theme_colors.py

Exit: 0 = all checks pass; 1 = a check failed.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


failures = []

for path in sorted(glob.glob(os.path.join(ROOT, "js", "*.js"))):
    with open(path) as f:
        src = f.read().lower()
    for stale in ("#e4e4e7", "#1a1a2e"):
        if stale in src:
            failures.append(
                "J1: %s still contains stale pre-redesign %s"
                % (os.path.basename(path), stale))

modern = read("css/modern.css")
app = read("js/app.js")

# Split modern.css into the dark :root block and the light block.
light_at = modern.find('[data-theme="light"]')
dark_css = modern[:light_at] if light_at != -1 else modern
light_css = modern[light_at:] if light_at != -1 else ""


def token(css, name):
    m = re.search(re.escape(name) + r":\s*(#[0-9a-fA-F]{6})", css)
    return m.group(1).lower() if m else None


helpers = [
    ("getThemeTextColor", "--text-primary"),
    ("getThemeMutedColor", "--text-muted"),
    ("getThemeSecondaryColor", "--text-secondary"),
]
for fn, var in helpers:
    dark_val = token(dark_css, var)
    light_val = token(light_css, var)
    if not dark_val or not light_val:
        failures.append("J3: %s missing from modern.css dark/light" % var)
        continue
    expected = "return isDarkTheme() ? '%s' : '%s';" % (dark_val, light_val)
    body = re.search(r"function %s\(\) \{\s*([^}]+)\}" % fn, app)
    if not body:
        failures.append("J2: app.js missing %s()" % fn)
    elif expected not in body.group(1):
        failures.append(
            "J2: %s() does not mirror %s (%s / %s)"
            % (fn, var, dark_val, light_val))

if failures:
    for failure in failures:
        print("FAIL", failure)
    sys.exit(1)

print("PASS check_js_theme_colors (J1-J3)")
