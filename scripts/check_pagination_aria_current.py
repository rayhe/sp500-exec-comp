#!/usr/bin/env python3
"""Regression guard: table pagination exposes current-page semantics.

1025th review (2027-01-01): pagination was a plain div of bare-number
buttons; the current page was marked by the visual .active fill only,
so screen-reader users heard "1, 2, 3..." with no landmark and no
indication of which page they were on, and the ellipsis was read out
as punctuation.

Checks (static, js/app.js pagination build in renderTable):
  A1 container is a <nav> with class pagination and
     aria-label "Table pages" (exactly one such build site).
  A2 page buttons carry aria-label "Page N" and the current page
     gets aria-current="page" (exactly one set site each).
  A3 prev/next carry aria-labels "Previous page" / "Next page" and
     all three button kinds set type="button".
  A4 ellipsis span is aria-hidden="true".

Usage: scripts/check_pagination_aria_current.py [--static-only]
Exit: 0 = pass; 1 = fail.
"""
import os
import sys

STATIC_ONLY = "--static-only" in sys.argv  # static guard; flag accepted

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "js/app.js")) as f:
    app = f.read()

failures = []

# A1
for needle in ("document.createElement('nav')",
               "paginationDiv.setAttribute('aria-label', 'Table pages');"):
    if app.count(needle) != 1:
        failures.append("A1: expected 1x %r, found %d"
                        % (needle, app.count(needle)))
if "createElement('div');\n        paginationDiv.className" in app:
    failures.append("A1: pagination container reverted to plain div")

# A2
for needle in ("pageBtn.setAttribute('aria-label', 'Page ' + p);",
               "if (p === currentPage) "
               "pageBtn.setAttribute('aria-current', 'page');"):
    if app.count(needle) != 1:
        failures.append("A2: expected 1x %r, found %d"
                        % (needle, app.count(needle)))

# A3
for needle in ("prevBtn.setAttribute('aria-label', 'Previous page');",
               "nextBtn.setAttribute('aria-label', 'Next page');",
               "prevBtn.type = 'button';",
               "pageBtn.type = 'button';",
               "nextBtn.type = 'button';"):
    if app.count(needle) != 1:
        failures.append("A3: expected 1x %r, found %d"
                        % (needle, app.count(needle)))

# A4
if app.count("ellipsis.setAttribute('aria-hidden', 'true');") != 1:
    failures.append("A4: ellipsis aria-hidden site missing/duplicated")

if failures:
    print("FAIL check_pagination_aria_current")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("PASS check_pagination_aria_current A1-A4 "
      "(nav landmark, Page N labels + aria-current, prev/next labels, "
      "ellipsis hidden)")
