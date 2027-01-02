#!/usr/bin/env python3
"""Regression guard: network + path-finder searches expose combobox semantics.

1024th review (2027-01-01): after the table search gained combobox
semantics (1022nd review), the network search and both path-finder
inputs still had visual-only dropdowns: no combobox/listbox/option
roles, no aria-expanded, and arrow-key navigation toggled a visual
.active class screen readers never saw. The no-node explanation row
was likewise invisible to assistive tech.

Checks (static):
  A1 index.html: all three inputs are role=combobox with
     aria-expanded=false, aria-controls to their results div, and
     aria-autocomplete=list; each results div is role=listbox with
     an aria-label.
  A2 options are built via _nsrMakeOption with per-dropdown id
     prefixes (nsr-option-, pf-from-option-, pf-to-option-),
     role=option, aria-selected=false; no-node rows are disabled
     options (aria-disabled=true), not plain divs.
  A3 every show/hide of the three dropdowns routes through
     _nsrShow/_nsrHide: no direct .visible add/remove remains on
     searchResults/resultsEl/container in js/network.js, and the
     helpers sync aria-expanded + drop aria-activedescendant.
  A4 arrow-key branches call _nsrSyncActive (network x2, path x1),
     which mirrors .active into aria-selected/aria-activedescendant.
  A5 pfClearPath hides both path dropdowns through _nsrHide so
     clearing cannot leave an expanded listbox over empty inputs.

Usage: scripts/check_network_search_combobox_aria.py
Exit: 0 = pass; 1 = fail.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "index.html")) as f:
    html = f.read()
with open(os.path.join(ROOT, "js/network.js")) as f:
    net = f.read()

failures = []

# A1
for needle in (
        'id="network-search"', 'aria-controls="network-search-results"',
        'id="network-search-results" class="network-search-results" '
        'role="listbox" aria-label="Network company suggestions"',
        'id="path-from-input"', 'aria-controls="path-from-results"',
        'id="path-from-results" class="network-search-results" '
        'role="listbox" aria-label="Path start company suggestions"',
        'id="path-to-input"', 'aria-controls="path-to-results"',
        'id="path-to-results" class="network-search-results" '
        'role="listbox" aria-label="Path destination company suggestions"'):
    if needle not in html:
        failures.append("A1: index.html missing %s" % needle)
for input_id in ("network-search", "path-from-input", "path-to-input"):
    tag = html.split('id="%s"' % input_id, 1)[-1].split(">", 1)[0]
    for attr in ('role="combobox"', 'aria-expanded="false"',
                 'aria-autocomplete="list"'):
        if attr not in tag:
            failures.append("A1: #%s missing %s" % (input_id, attr))

# A2
for needle, want in (
        ("_nsrMakeOption(div, 'nsr-option-', n.ticker, false);", 1),
        ("_nsrMakeOption(div, 'nsr-option-', company.ticker, true);", 1),
        ("_nsrMakeOption(div, prefix, n.ticker, false);", 1),
        ("_nsrMakeOption(div, prefix, company.ticker, true);", 1),
        ("'pf-from-option-'", 1),
        ("'pf-to-option-'", 1),
        ("div.setAttribute('role', 'option');", 1),
        ("div.setAttribute('aria-disabled', 'true');", 1)):
    if net.count(needle) != want:
        failures.append("A2: expected %dx %r, found %d"
                        % (want, needle, net.count(needle)))

# A3
for var in ("searchResults", "resultsEl", "container"):
    for op in ("add", "remove"):
        needle = "%s.classList.%s('visible')" % (var, op)
        if needle in net:
            failures.append("A3: direct %s bypasses _nsrShow/_nsrHide"
                            % needle)
hide_body = net.split("function _nsrHide(input, results)", 1)[-1] \
               .split("\n    }", 1)[0]
for needle in ("aria-expanded', 'false'",
               "removeAttribute('aria-activedescendant')"):
    if needle not in hide_body:
        failures.append("A3: _nsrHide missing %s" % needle)
show_body = net.split("function _nsrShow(input, results)", 1)[-1] \
               .split("\n    }", 1)[0]
if "aria-expanded', 'true'" not in show_body:
    failures.append("A3: _nsrShow missing aria-expanded=true")

# A4
if net.count("_nsrSyncActive(searchInput, items, activeIdx);") != 2:
    failures.append("A4: expected 2 network _nsrSyncActive calls, found %d"
                    % net.count("_nsrSyncActive(searchInput, items, activeIdx);"))
if net.count("_nsrSyncActive(input, items, newIdx);") != 1:
    failures.append("A4: expected 1 path _nsrSyncActive call, found %d"
                    % net.count("_nsrSyncActive(input, items, newIdx);"))
sync_body = net.split("function _nsrSyncActive(input, items, idx)", 1)[-1] \
               .split("\n    }", 1)[0]
for needle in ("el.setAttribute('aria-selected'",
               "setAttribute('aria-activedescendant', items[idx].id)"):
    if needle not in sync_body:
        failures.append("A4: _nsrSyncActive missing %s" % needle)

# A5
clear_body = net.split("function pfClearPath()", 1)[-1].split("\n    }", 1)[0]
for needle in ("_nsrHide(pfFromInput, pfFromResults)",
               "_nsrHide(pfToInput, pfToResults)"):
    if needle not in clear_body:
        failures.append("A5: pfClearPath missing %s" % needle)

if failures:
    print("FAIL check_network_search_combobox_aria")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("PASS check_network_search_combobox_aria A1-A5 "
      "(3 combobox inputs, listbox/options incl. disabled no-node rows, "
      "centralized show/hide, arrow-key sync, clear hides dropdowns)")
