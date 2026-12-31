#!/usr/bin/env python3
"""Regression guard: native scroll landings clear the sticky header + nav.

1005th review (2026-12-31): manual window.scrollTo sites subtract
getStickyOffset(), but native anchor jumps, keyboard-focus scrolling and
scrollIntoView(block:'start') sites landed targets hidden under the
sticky header + section nav because the page had no scroll-padding-top.
modern.css now carries a 160px pre-JS fallback and initSectionNav()
refines it to the measured sticky height + 12px on load and resize.

Checks (static):
  S1 modern.css declares html scroll-padding-top fallback.
  S2 app.js sets documentElement scrollPaddingTop from getStickyOffset().
  S3 the refinement lives in updateNavTop (runs on load and resize).

Usage:
  scripts/check_scroll_padding.py
  scripts/check_scroll_padding.py --static-only

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


failures = []
modern = read("css/modern.css")
app = read("js/app.js")

if "html{scroll-padding-top:160px}" not in modern:
    failures.append("S1: modern.css missing html scroll-padding-top fallback")

if "document.documentElement.style.scrollPaddingTop" not in app:
    failures.append("S2: app.js never sets scrollPaddingTop")
elif "(getStickyOffset() + 12) + 'px'" not in app:
    failures.append("S2: scrollPaddingTop not derived from getStickyOffset() + 12")

nav_top = app.find("function updateNavTop()")
set_pos = app.find("document.documentElement.style.scrollPaddingTop")
if nav_top == -1 or set_pos == -1 or not (0 < set_pos - nav_top < 600):
    failures.append("S3: scrollPaddingTop refinement not inside updateNavTop")

if failures:
    for failure in failures:
        print("FAIL", failure)
    sys.exit(1)

print("PASS check_scroll_padding (S1-S3)")
