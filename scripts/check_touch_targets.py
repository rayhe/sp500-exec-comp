#!/usr/bin/env python3
"""Regression guard: standalone touch targets keep a 44px floor.

1011th review (2026-12-31): rendered audit at touch 390px showed
the primary standalone controls 19-34px tall (scatter-preset and
density-preset 19px, pagination 21px, top10-mode 23px, chip and
legend-item ~24px, control-btn 27px, trend-overlay 28px,
theme-toggle 34px), under the 44px Apple HIG / WCAG 2.5.5 target
size. css/modern.css raises standalone controls to min-height
44px under (pointer:coarse) only. Dense inline table badges and
cells are deliberately excluded (WCAG inline exception), as is
the sticky section nav.

1012th review (2026-12-31): icon/close buttons join the floor.
methodology-info was 20x20, detail-close and
methodology-modal-close 28x28, kbd-modal-close ~32px,
comparison-close ~28px tall, kbd-hint 34px. Standalone close/hint
buttons take a real 44px box; the methodology info button is
inline inside headings, so it keeps its 20px circle and gains a
44x44 hit area via ::after inset:-12px instead of inflating
every heading line.

Checks (static):
  A1 modern.css has a (pointer:coarse) block with min-height:44px.
  A2 the block names every audited standalone control class.
  A3 pagination and theme-toggle also get min-width:44px.
  A4 inline table badges/cells and section nav are not in the block.
  A5 icon/close buttons are in a coarse 44px block.
  A6 methodology-info hit area is the ::after inset, not a 44px box.

Usage:
  scripts/check_touch_targets.py

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


failures = []
modern = read("css/modern.css")

blocks = re.findall(r"@media \(pointer:coarse\)\{(.*?)\n\}", modern, re.S)
block = next((b for b in blocks if "min-height:44px" in b), "")
if not block:
    failures.append("A1: modern.css missing coarse 44px touch-target block")

for sel in (".control-btn", ".chip", ".pagination-btn", ".legend-item",
            ".scatter-preset-btn", ".top10-mode-btn", ".density-preset",
            ".trend-overlay-btn", ".role-chip", ".theme-toggle",
            ".export-csv-btn", ".advanced-filters-toggle",
            ".rs-mode-btn"):
    if sel not in block:
        failures.append("A2: touch-target block missing selector %s" % sel)

if block.count("min-width:44px") < 2:
    failures.append("A3: pagination/theme-toggle min-width:44px missing")

for sel in (".eq-tbl-badge", ".corr-cell", ".hm-cell",
            ".section-nav-link", ".compare-btn"):
    if sel in block:
        failures.append("A4: touch-target block should not restyle %s" % sel)

icon_block = next((b for b in blocks if ".methodology-info-btn" in b), "")
for sel in (".detail-close-btn", ".methodology-modal-close",
            ".kbd-modal-close", ".comparison-close-btn", ".kbd-hint",
            ".methodology-info-btn"):
    if sel not in icon_block:
        failures.append("A5: icon/close touch block missing %s" % sel)
if "min-width:44px" not in icon_block or "min-height:44px" not in icon_block:
    failures.append("A5: icon/close block missing 44px min sizes")

if ".methodology-info-btn::after" not in icon_block \
        or "inset:-12px" not in icon_block:
    failures.append("A6: methodology-info ::after hit area missing")
if re.search(r"\.methodology-info-btn\{[^}]*min-(width|height):44px",
             icon_block):
    failures.append("A6: methodology-info must not take a 44px box "
                    "(would inflate heading lines)")

if failures:
    for failure in failures:
        print("FAIL", failure)
    sys.exit(1)

print("PASS check_touch_targets (A1-A6)")
