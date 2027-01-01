#!/usr/bin/env python3
"""Regression guard: press (:active) feedback on the main controls.

1017th review (2027-01-01): the primary filter/navigation controls
had :hover and :focus-visible states but no :active state, so a
mouse press or touch-hold gave no confirmation until the click
completed. css/modern.css now scopes an accent-tint press state to
those control classes (not a generic button:active, which would
override the semantic press colors in style.css), excludes
disabled controls, and gives forced-colors a Highlight outline
since the tint is stripped there.

Checks (static):
  A1 modern.css has a press rule covering every listed control
     class with :active and an accent color-mix background.
  A2 button-like controls in that rule exclude :disabled (and
     .disabled where the class form is used).
  A3 no generic button:active / a:active rule in modern.css
     (semantic press colors in style.css stay authoritative).
  A4 a forced-colors block gives the press state a Highlight
     outline.

Usage:
  scripts/check_press_feedback.py [--static-only]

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

want = ["chip", "control-btn", "section-nav-link", "legend-item",
        "density-preset", "pagination-btn", "theme-toggle",
        "top10-mode-btn", "scatter-preset-btn", "neo-year-tab",
        "role-chip", "anomaly-chip", "af-cat-summary", "kbd-hint"]
press = None
for sel, body in rules:
    if ":active" in sel and "color-mix(in srgb,var(--accent)" in \
            body.replace(" ", "").replace("color-mix(insrgb",
                                          "color-mix(in srgb"):
        if all(("." + c) in sel for c in want):
            press = (sel, body)
            break
if press is None:
    failures.append("A1: no press rule covering %s with accent "
                    "color-mix background in modern.css" % want)
else:
    sel = press[0]
    for c in want:
        if c in ("section-nav-link", "legend-item", "af-cat-summary"):
            continue  # link/div/summary: no disabled state
        if not re.search(r"\.%s[^{,]*:not\(:disabled\)" % re.escape(c),
                         sel):
            failures.append("A2: .%s press selector lacks "
                            ":not(:disabled)" % c)

for sel, body in rules:
    sels = {s.strip() for s in sel.split(",")}
    if sels & {"button:active", "a:active",
               "button:not(:disabled):active"}:
        failures.append("A3: generic press rule %s in modern.css; "
                        "semantic press colors must stay "
                        "authoritative" % sorted(sels))

forced = [body for sel, body in rules
          if ":active" in sel and "Highlight" in body]
if not forced:
    failures.append("A4: no forced-colors Highlight outline for "
                    "the press state")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_press_feedback (A1-A4)")
