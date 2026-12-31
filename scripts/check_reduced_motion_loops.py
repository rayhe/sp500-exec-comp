#!/usr/bin/env python3
"""Regression guard: remaining rAF/interval loops + CSS delays honor
prefers-reduced-motion.

1004th review (2026-12-31): audit of every requestAnimationFrame /
setInterval site and every CSS keyframe animation left after the
1001st (D3 durations) and 1002nd (force simulation) reviews.
Findings fixed:
  - The path-finder overlay requested a continuous rAF redraw loop
    even though nothing it draws is time-varying (static glow rings,
    step badges, gradient edges, arrowheads): an identical full
    canvas frame redrew forever while a path was active, for every
    user. Loop removed; tick/drag/hover/zoom already redraw.
  - The minimap extent timer redrew every 500ms for 8s during
    simulation warmup; under reduced motion the layout is pre-settled
    so the extent cannot change. Now one update + draw, no interval.
  - The global reduced-motion CSS flattened durations but not
    delays, so staggered entrances (inline transitionDelay on NEO
    pay-gap bars) still released one by one. transition-delay and
    animation-delay are now zeroed with !important.
Remaining loops are non-motion polling (diff-toggle wait, nav settle,
hero sentence) or already gated (metric count-up, search pulse,
long-press ring); CSS keyframes are flattened by the global block.

Checks (static):
  S1 no _animFrame continuous-redraw loop remains in network.js.
  S2 minimap extent interval is inside the NOT-reduced-motion branch,
     with a single update+draw under reduced motion.
  S3 reduced-motion CSS zeroes transition-delay and animation-delay.
  S4 rAF inventory: network.js keeps only the gated long-press (2)
     and search-pulse (2) sites; app.js count-up stays gated.

Usage:
  scripts/check_reduced_motion_loops.py

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NET = open(os.path.join(ROOT, "js", "network.js")).read()
APP = open(os.path.join(ROOT, "js", "app.js")).read()
CSS = open(os.path.join(ROOT, "css", "style.css")).read()

failures = []

# S1 path overlay loop gone
if "_animFrame" in NET:
    failures.append("S1: _animFrame continuous redraw loop still in network.js")

# S2 minimap extent gating
if not re.search(
    r"if \(typeof prefersReducedMotion === 'function' && prefersReducedMotion\(\)\) \{\s*"
    r"updateMiniMapExtent\(\);\s*drawMiniMap\(\);\s*\} else \{\s*"
    r"var mmExtentTimer = setInterval",
    NET,
):
    failures.append("S2: minimap extent interval not gated on reduced motion")

# S3 CSS delays zeroed inside the reduced-motion block
m = re.search(
    r"@media \(prefers-reduced-motion: reduce\) \{\s*"
    r"/\* Disable all CSS transitions \*/\s*"
    r"\*, \*::before, \*::after \{([^}]*)\}",
    CSS,
)
if not m:
    failures.append("S3: reduced-motion global block not found")
else:
    for decl in ("transition-delay: 0ms !important;",
                 "animation-delay: 0ms !important;"):
        if decl not in m.group(1):
            failures.append("S3: %s missing from reduced-motion block" % decl)

# S4 rAF inventory stays gated-only in network.js; count-up gated in app.js
net_raf = NET.count("requestAnimationFrame(")
if net_raf != 4:
    failures.append("S4: network.js requestAnimationFrame sites = %d, expected 4 "
                    "(long-press ring + start, search pulse loop + start)" % net_raf)
if not re.search(
    r"function animateMetricValue\(el, endVal, formatter, duration\) \{\s*"
    r"if \(!el\) return;\s*// Skip animation when reduced motion is preferred\s*"
    r"if \(prefersReducedMotion\(\)\) \{",
    APP,
):
    failures.append("S4: animateMetricValue reduced-motion gate missing")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS reduced-motion loops: path overlay loop removed, minimap "
      "extent single-draw under reduced motion, CSS delays zeroed, "
      "rAF inventory gated-only")
