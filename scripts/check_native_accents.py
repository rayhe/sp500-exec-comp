#!/usr/bin/env python3
"""Regression guard: native accents, caret and selection follow theme.

1007th review (2026-12-31): color-scheme was declared (1006) but no
caret-color or ::selection existed anywhere, so text inputs showed a
default caret and selected text used the OS blue highlight against
the warm Proxy Ledger palette in both themes. Existing controls keep scoped accent-colors (scatter/density warm
in the overlay; community purple and GER pink semantic).

Checks (static, css/modern.css):
  A1 :root accent-color uses var(--accent) (inherits to controls).
  A2 caret-color var(--accent) for input/textarea/select/contenteditable.
  A3 ::selection solid var(--accent) with var(--bg-primary) text.
  A4 forced-colors ::selection uses Highlight/HighlightText.
  A5 style.css keeps exactly its 4 scoped accent-colors and no
     caret-color/::selection (single source in the overlay).

Usage:
  scripts/check_native_accents.py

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
style = read("css/style.css")

if ":root{accent-color:var(--accent)}" not in modern:
    failures.append("A1: modern.css missing :root accent-color var(--accent)")
if "input,textarea,select,[contenteditable]{caret-color:var(--accent)}" not in modern:
    failures.append("A2: modern.css missing caret-color var(--accent) rule")
if "::selection{background:var(--accent);color:var(--bg-primary)}" not in modern:
    failures.append("A3: modern.css missing ::selection accent/bg-primary rule")

# Any forced-colors block counts (1013th review added a second one
# for scrollbar-color after this guard's original rfind assumption).
fc_blocks = re.findall(r"@media \(forced-colors: active\)\{(.*?)\n\}",
                       modern, re.S)
if not any("::selection{background:Highlight;color:HighlightText}" in b
           for b in fc_blocks):
    failures.append("A4: forced-colors ::selection Highlight pair missing")

if style.count("accent-color:") != 4:
    failures.append("A5: style.css scoped accent-color count != 4")
for token in ("caret-color", "::selection"):
    if token in style:
        failures.append("A5: style.css unexpectedly contains %s" % token)

if failures:
    for failure in failures:
        print("FAIL", failure)
    sys.exit(1)

print("PASS check_native_accents (A1-A5)")
