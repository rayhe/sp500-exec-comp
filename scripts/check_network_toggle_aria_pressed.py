#!/usr/bin/env python3
"""Regression guard: network tab toggles expose aria-pressed.

1023rd review (2027-01-01): after 1019-1022 gave filter chips, chart
toggles, sector chips and the table search combobox their ARIA state,
the network tab still marked selection visually only: the six mode
toggle buttons (comp/pr/cc/ger heatmaps, verification, community)
toggled .active with no aria-pressed, and the click-to-filter legend
items (sector, PvP ring, verification tiers, Louvain communities) were
keyboard-upgraded to role=button with no pressed state at all. The
verification-tier click also stripped the PvP legend item's active
class even though its ring stayed on.

Checks (static):
  A1 index.html: six mode toggles start aria-pressed=false; PvP legend
     item starts aria-pressed=true (rings default on).
  A2 every *Toggle.classList.remove('active') in network.js is paired
     with aria-pressed=false in the same statement block (21 sites),
     plus the _clearVerificationMode vt site.
  A3 the six mode toggle sites mirror their mode var into aria-pressed.
  A4 legend sync points exist: verification refresh, sector handler
     loop, _setPvpRings, PvP init, clearNetworkSectorFilter, and the
     verification click skips the PvP item.
  A5 community legend: build emits aria-pressed from isActiveComm;
     every community-legend-active add/remove in network/app/charts
     is paired with an aria-pressed write nearby.
  A6 _kbdUpgradeNetworkLegendControls seeds aria-pressed from the
     active classes (darling tickers excluded: action, not toggle).

Usage: scripts/check_network_toggle_aria_pressed.py
Exit: 0 = pass; 1 = fail.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(p):
    with open(os.path.join(ROOT, p)) as f:
        return f.read()


html, net, app, charts = (read(p) for p in
                          ("index.html", "js/network.js", "js/app.js", "js/charts.js"))
fails = []

# A1
for tid in ("comp-heatmap-toggle", "pr-heatmap-toggle", "cc-heatmap-toggle",
            "ger-heatmap-toggle", "verification-toggle", "community-toggle"):
    if f'id="{tid}" aria-pressed="false"' not in html:
        fails.append(f"A1 {tid} missing initial aria-pressed=false")
if 'data-pvp-legend="1" aria-pressed="true"' not in html:
    fails.append("A1 PvP legend item missing initial aria-pressed=true")

# A2
removes = re.findall(r"if \((\w+Toggle)\) \{ \1\.classList\.remove\('active'\); "
                     r"\1\.setAttribute\('aria-pressed', 'false'\); \}", net)
bare = re.findall(r"\w+Toggle\.classList\.remove\('active'\)", net)
if len(removes) != 21 or len(bare) != 21:
    fails.append(f"A2 paired removes {len(removes)}/21, total removes {len(bare)}/21")
if "if (vt) { vt.classList.remove('active'); vt.setAttribute('aria-pressed', 'false'); }" not in net:
    fails.append("A2 _clearVerificationMode vt site unpaired")

# A3
for var, mode in (("compHeatmapToggle", "compHeatmapMode"), ("prHeatmapToggle", "prHeatmapMode"),
                  ("ccHeatmapToggle", "ccHeatmapMode"), ("gerHeatmapToggle", "gerHeatmapMode"),
                  ("verificationToggle", "verificationMode"), ("communityToggle", "communityMode")):
    needle = (f"{var}.classList.toggle('active', {mode}); "
              f"{var}.setAttribute('aria-pressed', {mode} ? 'true' : 'false');")
    if needle not in net:
        fails.append(f"A3 {var} toggle unpaired")

# A4
for label, needle in (
    ("verification refresh", "item.setAttribute('aria-pressed', activeVerificationTier === t ? 'true' : 'false');"),
    ("sector loop", "li.setAttribute('aria-pressed', li.classList.contains('legend-active') ? 'true' : 'false');"),
    ("pvp rings", "legendItem.setAttribute('aria-pressed', _pvpRingsEnabled ? 'true' : 'false');"),
    ("pvp init", "legendItem.classList.add('legend-active');\n            legendItem.setAttribute('aria-pressed', 'true');"),
    ("verification skips pvp", "if (li.getAttribute('data-pvp-legend') === '1') return;"),
):
    if needle not in net:
        fails.append(f"A4 {label} sync missing")
if net.count("li.setAttribute('aria-pressed', li.classList.contains('legend-active')") != 2:
    fails.append("A4 sector loop + clearNetworkSectorFilter sync count != 2")

# A5
if "aria-pressed=\"' + (isActiveComm ? 'true' : 'false') + '\"" not in net:
    fails.append("A5 community build missing aria-pressed")
for name, src in (("network", net), ("app", app), ("charts", charts)):
    for m in re.finditer(r"classList\.(?:add|remove)\('community-legend-active'\)", src):
        window = src[m.start():m.start() + 220]
        if "aria-pressed" not in window:
            fails.append(f"A5 {name} unpaired community-legend-active at {m.start()}")

# A6
if "var _pressed = el.classList.contains('legend-active')" not in net:
    fails.append("A6 kbd upgrade does not seed aria-pressed")
if "if (!el.classList.contains('ngs-ddp-darling-ticker'))" not in net:
    fails.append("A6 darling ticker exclusion missing")

if fails:
    print("FAIL check_network_toggle_aria_pressed")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS check_network_toggle_aria_pressed A1-A6")
