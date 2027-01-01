#!/usr/bin/env python3
"""Regression guard: tap flash follows the Proxy Ledger theme.

1015th review (2026-12-31): only five histogram bar groups declared
a tap highlight (transparent, style.css coarse-pointer blocks);
every other tappable surface flashed the OS default gray-blue
rectangle on tap. css/modern.css now sets a visible accent tint on
html (the property inherits, so it themes every tap, and --accent
re-resolves per theme). The bar groups keep transparent because
their class selectors outrank the html element selector and they
have their own :active feedback.

Checks (static):
  A1 modern.css html rule sets -webkit-tap-highlight-color to an
     accent color-mix tint (visible feedback, not transparent).
  A2 the tint is not transparent/none anywhere in modern.css.
  A3 style.css still carries the five transparent bar-group
     overrides (their :active feedback replaces the flash).

Usage:
  scripts/check_tap_highlight_theme.py [--static-only]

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
style = re.sub(r"/\*.*?\*/", "", read("css/style.css"), flags=re.S)

html_blocks = [m.group(2) for m in
               re.finditer(r"([^{}]+)\{([^{}]*)\}", modern)
               if m.group(1).strip() == "html"]
tap = [b for b in html_blocks if "-webkit-tap-highlight-color" in b]
if not tap:
    failures.append("A1: no html -webkit-tap-highlight-color in modern.css")
elif not any("color-mix" in b and "var(--accent)" in b for b in tap):
    failures.append("A1: html tap highlight is not an accent color-mix tint")

compact = modern.replace(" ", "")
if "-webkit-tap-highlight-color:transparent" in compact:
    failures.append("A2: modern.css makes the tap flash transparent; "
                    "visible accent tint is the contract")

n_transparent = style.replace(" ", "").count(
    "-webkit-tap-highlight-color:transparent")
if n_transparent != 5:
    failures.append("A3: expected 5 transparent bar-group overrides in "
                    "style.css, found %d" % n_transparent)

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_tap_highlight_theme (A1-A3)")
