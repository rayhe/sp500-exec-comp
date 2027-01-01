#!/usr/bin/env python3
"""Regression guard: inner scrollers contain overscroll (no chaining).

1014th review (2026-12-31): no overscroll-behavior existed anywhere,
so scrolling an inner overflow container to its edge chained the
gesture to the page behind it (modal bodies and autocomplete lists
scrolled the dashboard once bottomed out; horizontal table swipes
chained into browser back/forward swipe at the table edge).
css/modern.css sets overscroll-behavior:contain on the vertical
scrollers and overscroll-behavior-x:contain on the horizontal table
wrappers; the page root stays untouched so pull-to-refresh keeps
working. The kbd modal also gained the body scroll lock the
methodology modal already had, each modal unlocking only if the
other is closed.

Checks (static):
  A1 vertical scrollers carry overscroll-behavior:contain.
  A2 horizontal wrappers carry overscroll-behavior-x:contain.
  A3 no overscroll-behavior:none (local bounce/glow stays) and no
     root/html/body overscroll rule (pull-to-refresh preserved).
  A4 app.js locks body overflow in showKbdModal and both modal
     close paths unlock only when the other modal is closed.

Usage:
  scripts/check_overscroll_contain.py [--static-only]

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
app = read("js/app.js")


def block_with(needle):
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", modern):
        if needle in m.group(2):
            return m.group(1)
    return ""


vert = block_with("overscroll-behavior:contain")
for sel in (".methodology-modal-body", ".kbd-modal",
            ".network-search-results", ".table-search-results",
            ".sbr-list-wrap"):
    if sel not in vert:
        failures.append("A1: vertical contain block missing %s" % sel)

horiz = block_with("overscroll-behavior-x:contain")
for sel in (".table-wrapper", ".neo-table-wrap", ".pvp-table-wrap",
            ".pvp-comp-wrap", ".role-table-wrap",
            ".sector-comp-heatmap-wrapper",
            ".role-sector-heatmap-wrapper", ".crosstab-wrapper",
            ".comparison-chart-container", ".community-metrics-panel",
            ".community-flow-panel", "#cross-sector-corr-chart",
            "#sector-corr-deepdive-panel", ".section-nav-inner"):
    if sel not in horiz:
        failures.append("A2: horizontal contain block missing %s" % sel)

if "overscroll-behavior:none" in modern.replace(" ", "") or \
        "overscroll-behavior-x:none" in modern.replace(" ", "") or \
        "overscroll-behavior-y:none" in modern.replace(" ", ""):
    failures.append("A3: overscroll-behavior:none kills local "
                    "bounce/glow; contain is the contract")
for m in re.finditer(r"([^{}]+)\{([^{}]*overscroll[^{}]*)\}", modern):
    sels = [s.strip() for s in m.group(1).split(",")]
    if any(s in (":root", "html", "body") for s in sels):
        failures.append("A3: root overscroll rule %r breaks "
                        "pull-to-refresh" % m.group(1).strip())

show = app.split("function showKbdModal()", 1)[-1].split("function ", 1)[0]
if "document.body.style.overflow = 'hidden'" not in show:
    failures.append("A4: showKbdModal does not lock body overflow")
hide = app.split("function hideKbdModal()", 1)[-1].split("function ", 1)[0]
if "methodology-modal-overlay" not in hide or \
        "document.body.style.overflow = ''" not in hide:
    failures.append("A4: hideKbdModal unlock is not guarded on the "
                    "methodology modal being closed")
close = app.split("function closeMethodologyModal()", 1)[-1] \
           .split("function ", 1)[0]
if "kbd-modal-overlay" not in close or \
        "document.body.style.overflow = ''" not in close:
    failures.append("A4: closeMethodologyModal unlock is not guarded "
                    "on the kbd modal being closed")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_overscroll_contain (A1-A4)")
