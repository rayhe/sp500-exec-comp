#!/usr/bin/env python3
"""Regression guard: D3 transitions honor prefers-reduced-motion.

1001st review (2026-12-30): CSS transitions were flattened by the
style.css reduced-motion block, but D3 transitions are JS-driven and
ignored the preference: 46 hardcoded .duration() sites (150-2000ms)
plus entrance stagger .delay() sites in app.js/charts.js/network.js
animated for reduced-motion users. app.js now defines motionDuration /
motionDelay (0 under reduced motion, identity otherwise) and every
entrance/stagger site routes through them. Semantic hold delays (how
long a highlight stays readable before fading) deliberately stay
literal so reduced-motion users keep the information.

Checks (static):
  S1 motionDuration/motionDelay helpers exist in js/app.js and gate on
     prefersReducedMotion().
  S2 no bare numeric .duration(<number>) remains in js/*.js (the
     pre-existing prefersReducedMotion()/mmDragging ternaries in
     network.js are already gated and allowed).
  S3 every .delay(...) routes through motionDelay, except semantic
     holds: the literal 3000ms arrow hold and the
     prefersReducedMotion() ? 3000 : 0 static-ring hold.

Usage:
  scripts/check_reduced_motion_d3.py
  scripts/check_reduced_motion_d3.py --static-only

Exit: 0 = all checks pass; 1 = a check failed.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = open(os.path.join(ROOT, "js", "app.js")).read()

failures = []

for helper in ("motionDuration", "motionDelay"):
    m = re.search(r"function %s\(ms\) \{\s*return prefersReducedMotion\(\) \? 0 : ms;\s*\}" % helper, APP)
    if not m:
        failures.append("S1: %s helper missing or not gated on prefersReducedMotion()" % helper)

for path in sorted(glob.glob(os.path.join(ROOT, "js", "*.js"))):
    src = open(path).read()
    name = os.path.basename(path)
    for m in re.finditer(r"\.duration\((\d+)\)", src):
        failures.append("S2: %s bare .duration(%s) bypasses motionDuration" % (name, m.group(1)))
    for m in re.finditer(r"\.delay\(((?:[^()]|\([^()]*\))*)\)", src):
        arg = m.group(1).strip()
        if arg.startswith("motionDelay("):
            continue
        if arg == "3000" or arg == "prefersReducedMotion() ? 3000 : 0":
            continue  # semantic hold, deliberately literal
        failures.append("S3: %s .delay(%s) bypasses motionDelay" % (name, arg[:60]))

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS reduced-motion D3: helpers gated, no bare durations, "
      "stagger delays wrapped, semantic holds preserved")
