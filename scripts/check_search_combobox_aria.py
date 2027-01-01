#!/usr/bin/env python3
"""Regression guard: table search autocomplete exposes combobox semantics.

1022nd review (2027-01-01): the table search dropdown was visual-only:
the input had no combobox role / aria-expanded / aria-controls, the
results container was not a listbox, options had no role/id/
aria-selected, and arrow-key navigation toggled a visual .active class
screen readers never saw. The external filter-reset also hid results
with inline display:none, which permanently overrode the .visible
class rule and killed the dropdown until reload.

Checks (static):
  A1 index.html: input is role=combobox, aria-expanded=false,
     aria-controls=table-search-results, aria-autocomplete=list;
     results div is role=listbox with an aria-label.
  A2 options are built with id tsr-option-<ticker>, role=option,
     aria-selected=false; the "+N more" hint is role=presentation.
  A3 hideSearchSuggestions() is the only .visible-removal site and
     syncs aria-expanded=false + drops aria-activedescendant; show
     path sets aria-expanded=true.
  A4 arrow-key branches call _syncTsrActive (2 sites), which mirrors
     .active into aria-selected and aria-activedescendant.
  A5 external reset removes .visible + syncs aria instead of inline
     display:none (no style.display hide remains for search results).

Usage: scripts/check_search_combobox_aria.py [--static-only]
Exit: 0 = pass; 1 = fail.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "index.html")) as f:
    html = f.read()
with open(os.path.join(ROOT, "js/app.js")) as f:
    app = f.read()

failures = []

# A1
for needle in ('id="table-search"', 'role="combobox"',
               'aria-expanded="false"',
               'aria-controls="table-search-results"',
               'aria-autocomplete="list"',
               'id="table-search-results" class="table-search-results" '
               'role="listbox" aria-label="Company suggestions"'):
    if needle not in html:
        failures.append("A1: index.html missing %s" % needle)

# A2
for needle in ("div.id = 'tsr-option-' + c.ticker;",
               "div.setAttribute('role', 'option');",
               "div.setAttribute('aria-selected', 'false');",
               "hint.setAttribute('role', 'presentation');"):
    if app.count(needle) != 1:
        failures.append("A2: expected 1x %r, found %d"
                        % (needle, app.count(needle)))

# A3
if app.count("searchResultsEl.classList.remove('visible')") != 1:
    failures.append("A3: .visible removal must live only in "
                    "hideSearchSuggestions, found %d sites"
                    % app.count("searchResultsEl.classList.remove('visible')"))
hide_body = app.split("function hideSearchSuggestions()", 1)[-1] \
               .split("\n    }", 1)[0]
for needle in ("aria-expanded', 'false'",
               "removeAttribute('aria-activedescendant')"):
    if needle not in hide_body:
        failures.append("A3: hideSearchSuggestions missing %s" % needle)
if app.count("searchInput.setAttribute('aria-expanded', 'true')") != 1:
    failures.append("A3: expected 1 aria-expanded=true show site, found %d"
                    % app.count(
                        "searchInput.setAttribute('aria-expanded', 'true')"))
# hide helper call sites: empty query, no matches, select, Escape, blur
if app.count("hideSearchSuggestions();") != 5:
    failures.append("A3: expected 5 hideSearchSuggestions() calls, found %d"
                    % app.count("hideSearchSuggestions();"))

# A4
if app.count("_syncTsrActive(items);") != 2:
    failures.append("A4: expected 2 _syncTsrActive(items) calls, found %d"
                    % app.count("_syncTsrActive(items);"))
sync_body = app.split("function _syncTsrActive(items)", 1)[-1] \
               .split("\n    }", 1)[0]
for needle in ("el.setAttribute('aria-selected'",
               "setAttribute('aria-activedescendant', items[tsrActiveIdx].id)"):
    if needle not in sync_body:
        failures.append("A4: _syncTsrActive missing %s" % needle)

# A5
if "searchResults.style.display = 'none'" in app:
    failures.append("A5: inline display:none hide still present")
if "searchResults.classList.remove('visible')" not in app:
    failures.append("A5: reset does not remove .visible class")

if failures:
    print("FAIL check_search_combobox_aria")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("PASS check_search_combobox_aria A1-A5 "
      "(combobox input, listbox/options, centralized hide/show, "
      "arrow-key sync, reset fix)")
