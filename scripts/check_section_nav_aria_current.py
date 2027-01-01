#!/usr/bin/env python3
"""Regression guard: section-nav current link exposes aria-current.

1018th review (2027-01-01): the section nav marked the section being
read with a visual .active class only (accent underline), toggled
from three places in js/app.js (deep-link restore, nav click, scroll
tracking) plus the initial active link in index.html. No
aria-current existed anywhere, so screen-reader users tabbing the
nav got no indication of which section they were in. Every .active
mutation site now syncs aria-current="location" (set on the current
link, removed from the rest), and the initial HTML carries it too.

Checks (static):
  A1 index.html: exactly one section-nav-link has .active, it has
     aria-current="location", and no other nav link has aria-current.
  A2 js/app.js: every section-nav .active mutation site also syncs
     aria-current (setAttribute 'location' + removeAttribute nearby);
     at least the three known sites.
  A3 js/app.js: no aria-current value other than 'location' is set
     on nav links (single consistent token).

Usage:
  scripts/check_section_nav_aria_current.py [--static-only]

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
html = read("index.html")
app = read("js/app.js")

links = re.findall(r'<a class="section-nav-link([^"]*)"[^>]*>', html)
if not links:
    failures.append("A1: no section-nav-link anchors in index.html")
active = [c for c in links if "active" in c.split()]
if len(active) != 1:
    failures.append("A1: expected exactly 1 initially active nav "
                    "link, found %d" % len(active))
anchors = re.findall(r'<a class="section-nav-link[^>]*>', html)
with_current = [a for a in anchors if "aria-current" in a]
if len(with_current) != 1:
    failures.append("A1: expected exactly 1 nav link with "
                    "aria-current in index.html, found %d"
                    % len(with_current))
elif 'aria-current="location"' not in with_current[0] or \
        " active" not in with_current[0]:
    failures.append("A1: aria-current must be \"location\" on the "
                    "initially active link: %s" % with_current[0])

# Each .active mutation on nav links must sync aria-current nearby.
# Mutation sites: classList toggle/add/remove lines whose surrounding
# block mentions section-nav-link, dataset.section, or bestSection.
lines = app.splitlines()
sites = 0
for i, line in enumerate(lines):
    if "classList" not in line or "'active'" not in line:
        continue
    window = "\n".join(lines[max(0, i - 8):i + 11])
    if not any(k in window for k in
               ("section-nav-link", "dataset.section", "bestSection",
                "Navigated to")):
        continue
    sites += 1
    if "aria-current" not in window:
        failures.append("A2: nav .active mutation at js/app.js:%d "
                        "does not sync aria-current" % (i + 1))
if sites < 3:
    failures.append("A2: expected >=3 nav .active mutation sites, "
                    "found %d (guard may be stale)" % sites)

sets = re.findall(r"setAttribute\('aria-current',\s*'([^']+)'\)", app)
if not sets or any(v != "location" for v in sets):
    failures.append("A3: aria-current set values must all be "
                    "'location', found %s" % sets)
if app.count("removeAttribute('aria-current')") < 3:
    failures.append("A3: expected >=3 removeAttribute('aria-current') "
                    "sites, found %d"
                    % app.count("removeAttribute('aria-current')"))

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_section_nav_aria_current "
      "(A1 initial link, A2 %d mutation sites synced, "
      "A3 location token x%d)" % (sites, len(sets)))
