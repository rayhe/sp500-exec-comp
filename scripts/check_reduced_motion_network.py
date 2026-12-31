#!/usr/bin/env python3
"""Regression guard: network force layout honors prefers-reduced-motion.

1002nd review (2026-12-30): after the 1001st review collapsed D3
transition durations, the peer-network force simulation remained the
largest animation on the page: initial settling at alpha 0.8, alpha
restarts on edge-filter / resize / clustering-heatmap toggle, an
alphaTarget(0.3) hold while dragging, and a forever-looping
search-focus pulse ring all ignored the preference. network.js now
routes every settle through settleSimulation(), which pre-ticks
synchronously to alpha <= 0.01 and stops the timer under reduced
motion; drag moves the node directly under the pointer; the pulse
keeps only its static inner ring and never starts its rAF loop.

Checks (static):
  S1 settleSimulation() exists, gates on prefersReducedMotion(),
     stops the timer, pre-ticks in a bounded loop, redraws.
  S2 the only simulation.alpha(...).restart() is inside
     settleSimulation's animated branch; initial/filter/resize/
     heatmap settles call settleSimulation(0.8/0.5/0.3/0.15).
  S3 drag alphaTarget(0.3).restart() is gated on NOT reduced motion,
     and drag mousemove moves the node directly under reduced motion.
  S4 pulseAlpha is 0 under reduced motion (static inner ring kept)
     and _startPulseAnimation returns before starting its rAF loop.

Usage:
  scripts/check_reduced_motion_network.py
  scripts/check_reduced_motion_network.py --static-only

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = open(os.path.join(ROOT, "js", "network.js")).read()

failures = []

# S1 helper shape
m = re.search(
    r"function settleSimulation\(alpha\) \{\s*"
    r"if \(typeof prefersReducedMotion === 'function' && prefersReducedMotion\(\)\) \{\s*"
    r"simulation\.stop\(\);\s*"
    r"simulation\.alphaTarget\(0\);\s*"
    r"simulation\.alpha\(alpha\);\s*"
    r"for \(var i = 0; i < 300 && simulation\.alpha\(\) > 0\.01; i\+\+\) \{\s*"
    r"simulation\.tick\(\);\s*\}\s*"
    r"rebuildQuadtree\(\);\s*draw\(\);\s*"
    r"\} else \{\s*simulation\.alpha\(alpha\)\.restart\(\);\s*\}\s*\}",
    SRC,
)
if not m:
    failures.append("S1: settleSimulation helper missing or not pre-tick/stop gated")

# S2 single restart site + four settle call sites
restarts = re.findall(r"simulation\.alpha\([^)]*\)\.restart\(\)", SRC)
if restarts != ["simulation.alpha(alpha).restart()"]:
    failures.append("S2: unexpected alpha restart sites: %r" % restarts)
for alpha in ("0.8", "0.5", "0.3", "0.15"):
    if ("settleSimulation(%s);" % alpha) not in SRC:
        failures.append("S2: settleSimulation(%s) call site missing" % alpha)

# S3 drag gating + direct move
if not re.search(
    r"if \(!\(typeof prefersReducedMotion === 'function' && prefersReducedMotion\(\)\)\) \{\s*"
    r"simulation\.alphaTarget\(0\.3\)\.restart\(\);",
    SRC,
):
    failures.append("S3: drag alphaTarget(0.3) restart not gated on reduced motion")
if not re.search(
    r"dragNode\.x = pt\[0\];\s*dragNode\.y = pt\[1\];\s*rebuildQuadtree\(\);\s*draw\(\);",
    SRC,
):
    failures.append("S3: reduced-motion drag direct-move/redraw missing")

# S4 pulse gating
if "var pulseAlpha = (typeof prefersReducedMotion === 'function' && prefersReducedMotion()) ? 0 :" not in SRC:
    failures.append("S4: pulseAlpha not zeroed under reduced motion")
if not re.search(
    r"function _startPulseAnimation\(\) \{\s*"
    r"if \(_pulseAnimFrame\) cancelAnimationFrame\(_pulseAnimFrame\);\s*"
    r"if \(typeof prefersReducedMotion === 'function' && prefersReducedMotion\(\)\) return;",
    SRC,
):
    failures.append("S4: _startPulseAnimation does not return early under reduced motion")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS reduced-motion network: settle pre-ticks and stops, drag "
      "direct-moves, pulse static-only, single animated restart site")
