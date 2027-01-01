#!/usr/bin/env python3
"""Regression guard: scrollbars follow the Proxy Ledger theme.

1013th review (2026-12-31): color-scheme (1006th) made native
scrollbars scheme-correct, but no scrollbar-color or
::-webkit-scrollbar rule existed anywhere, so the page and the
21 inner overflow containers showed the OS default gray
thumb/track against the warm ledger surfaces in both themes.
css/modern.css sets scrollbar-color on :root (inherited, so it
themes the viewport and every inner scroller) with a
--text-muted color-mix thumb on a transparent track, mirrors
the same colors in the -webkit- pseudos for Safari, and hands
scrollbars back to the system palette under forced-colors.
Width stays at the platform default: no scrollbar-width:thin,
so the grab target never shrinks. The section nav keeps its
hidden scrollbar (style.css scrollbar-width:none).

Checks (static):
  A1 modern.css sets scrollbar-color on :root from --text-muted
     color-mix with a transparent track.
  A2 -webkit- thumb/track pseudos mirror the same colors, with
     a --text-muted hover.
  A3 forced-colors block resets scrollbar-color to auto.
  A4 no scrollbar-width:thin anywhere in modern.css.
  A5 style.css still hides the section-nav scrollbar.

Usage:
  scripts/check_scrollbar_theme.py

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
modern = re.sub(r"/\*.*?\*/", "", read("css/modern.css"), flags=re.S)
style = read("css/style.css")

thumb = r"color-mix\(in srgb,var\(--text-muted\) 55%,transparent\)"
if not re.search(r":root\{scrollbar-color:" + thumb + r" transparent\}",
                 modern):
    failures.append("A1: modern.css missing :root scrollbar-color "
                    "ledger thumb on transparent track")

if not re.search(r"::-webkit-scrollbar-thumb\{background:" + thumb,
                 modern):
    failures.append("A2: modern.css missing -webkit- thumb mirror")
if "::-webkit-scrollbar-track{background:transparent}" not in modern:
    failures.append("A2: modern.css missing -webkit- transparent track")
if "::-webkit-scrollbar-thumb:hover{background:var(--text-muted)}" \
        not in modern:
    failures.append("A2: modern.css missing -webkit- thumb hover")

forced = re.findall(r"@media \(forced-colors: active\)\{(.*?)\n\}",
                    modern, re.S)
if not any(":root{scrollbar-color:auto}" in b for b in forced):
    failures.append("A3: forced-colors block does not reset "
                    "scrollbar-color to auto")

if "scrollbar-width:thin" in modern.replace(" ", ""):
    failures.append("A4: modern.css shrinks scrollbars with "
                    "scrollbar-width:thin")

if "scrollbar-width: none" not in style and \
        "scrollbar-width:none" not in style:
    failures.append("A5: style.css lost the hidden section-nav "
                    "scrollbar")

if failures:
    for f in failures:
        print("FAIL", f)
    sys.exit(1)
print("PASS check_scrollbar_theme (A1-A5)")
