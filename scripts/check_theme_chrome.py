#!/usr/bin/env python3
"""Regression guard: browser chrome follows the Proxy Ledger theme.

1006th review (2026-12-31): theme-color metas still carried the
pre-redesign #ffffff/#1a1a2e, the page declared no color-scheme (so
native scrollbars/form controls rendered in the wrong scheme), and
prefers-reduced-transparency was unhandled while the sticky
header/nav, modal overlays, tooltips and floating labels used
translucent fills with backdrop blur.

Checks (static):
  T1 index.html theme-color metas are the ledger backgrounds
     (#faf8f3 light, #141311 dark), no stale values remain.
  T2 app.js syncThemeColor() re-points both metas at the active
     theme and runs from initTheme() and toggleTheme().
  T3 modern.css declares color-scheme dark on :root and light under
     [data-theme="light"].
  T4 modern.css @media (prefers-reduced-transparency: reduce) drops
     backdrop-filter and makes header/nav opaque.

Usage:
  scripts/check_theme_chrome.py

Exit: 0 = all checks pass; 1 = a check failed.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return f.read()


failures = []
index = read("index.html")
app = read("js/app.js")
modern = read("css/modern.css")

if 'content="#faf8f3"' not in index or 'content="#141311"' not in index:
    failures.append("T1: theme-color metas are not the ledger backgrounds")
if 'name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff"' in index:
    failures.append("T1: stale light theme-color #ffffff remains")
if 'name="theme-color" media="(prefers-color-scheme: dark)" content="#1a1a2e"' in index:
    failures.append("T1: stale dark theme-color #1a1a2e remains")

if "function syncThemeColor()" not in app:
    failures.append("T2: app.js missing syncThemeColor()")
elif app.count("syncThemeColor();") < 2:
    failures.append("T2: syncThemeColor() not called from init and toggle")

if ":root{color-scheme:dark}" not in modern:
    failures.append("T3: modern.css missing :root color-scheme dark")
if '[data-theme="light"]{color-scheme:light}' not in modern:
    failures.append("T3: modern.css missing light color-scheme")

rt = modern.find("@media (prefers-reduced-transparency: reduce)")
if rt == -1:
    failures.append("T4: modern.css missing prefers-reduced-transparency block")
else:
    block = modern[rt:]
    if "backdrop-filter:none !important" not in block:
        failures.append("T4: reduced-transparency block does not drop backdrop-filter")
    if "background:var(--bg-primary)" not in block:
        failures.append("T4: reduced-transparency block does not opacify header/nav")

if failures:
    for failure in failures:
        print("FAIL", failure)
    sys.exit(1)

print("PASS check_theme_chrome (T1-T4)")
