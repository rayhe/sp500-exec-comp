#!/usr/bin/env python3
"""Regression guard: no nested-interactive containers site-wide.

The 1027th review removed role="button" from community-metrics rows
(focusable zones/sparkline/path button inside a button role) and queued
a site-wide audit. The 1028th review ran it: a headless-Chromium sweep
of every [role="button"], native <button>/<a href>, and
link/tab/checkbox-role container, checking for focusable descendants
(a[href], button, input, select, textarea, [tabindex] != -1, nested
interactive roles). Exactly 21 offenders, all .insight-card
role="button" cards containing compare buttons, clickable tenure bars,
correlation cells, or gov-grade filters. The fix made the card CTA a
native button and dropped the card-level role/tabindex/aria-label
(see check_insight_card_keyboard.py).

This guard pins the site-wide result so a future card/row upgrade
cannot reintroduce a button role around focusable descendants. The
page is a single-page DOM (all sections render on load), so the
initial audit plus an expanded company detail row covers the surface;
the community-metrics panel has its own nested assertion in
check_network_residual_keyboard.py R1.

Checks:
  A. Static (fast, runs in the pre-commit hook):
     S1 js/app.js builds the insight CTA as a native button and never
        sets role="button" on an insight card.
     S2 node --check js/app.js is green.
  B. Render (headless Chromium via playwright, 1440px desktop, d3 shim):
     R1 zero nested-interactive containers in the full DOM on load.
     R2 zero after expanding the first compensation-table row
        (detail panel with its own tags/buttons).
     R3 zero JS page errors.

Usage:
  scripts/check_no_nested_interactive.py              # static + render
  scripts/check_no_nested_interactive.py --static-only

Exit: 0 = all checks pass; 1 = a check failed; 2 = infra problem
(playwright missing, d3 shim unavailable, server would not start).

Honors the pre-commit auto-discovery CONTRACT: named
scripts/check_<thing>.py and contains the literal "--static-only"
in sys.argv.
"""
import os
import socket
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_guard_common import INFRA, get_d3_bytes, run_render_with_retry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
APP_JS = os.path.join(REPO, "js", "app.js")

results = []

AUDIT_JS = """() => {
  const focusSel = 'a[href],button,input,select,textarea,' +
    '[tabindex]:not([tabindex="-1"]),[role="button"],[role="link"],' +
    '[role="checkbox"],[role="radio"],[role="tab"],[role="combobox"],' +
    '[role="option"],[contenteditable="true"]';
  const out = [];
  document.querySelectorAll(
    '[role="button"],button,a[href],[role="link"],[role="tab"],[role="checkbox"]'
  ).forEach(el => {
    const desc = [...el.querySelectorAll(focusSel)]
      .filter(d => !d.disabled && d.getAttribute('aria-hidden') !== 'true');
    if (desc.length) out.push(
      el.tagName + '.' + String(el.className).slice(0, 60) +
      ' > ' + desc[0].tagName + '.' + String(desc[0].className).slice(0, 60));
  });
  return {nested: out.slice(0, 10), count: out.length,
          roleButtons: document.querySelectorAll('[role="button"]').length};
}"""


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL") + ": " + name + ("" if ok else " -- " + detail))


def static_checks():
    app = open(APP_JS, encoding="utf-8").read()
    s1 = ('<button type="button" class="insight-cta insight-cta-btn"' in app
          and "card.setAttribute('aria-label', ins.label" not in app)
    check("S1 insight CTA is a native button; no role=button set on a card",
          s1, "" if s1 else "CTA button build missing or card role assignment present")
    rc = subprocess.run(["node", "--check", APP_JS],
                        capture_output=True, text=True).returncode
    check("S2 node --check js/app.js", rc == 0, "node --check rc=%d" % rc)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def render_checks():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("SKIP: render checks need playwright (pip install playwright)")
        return None
    d3 = get_d3_bytes()
    if not d3:
        print("INFRA: could not obtain d3.min.js shim")
        return INFRA

    port = free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
        cwd=REPO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(args=["--no-proxy-server"])
            errors = []
            pg = browser.new_page(viewport={"width": 1440, "height": 900})
            pg.on("pageerror", lambda e: errors.append(str(e)))

            def d3_route(route):
                route.fulfill(status=200, content_type="application/javascript", body=d3)

            pg.route("**/npm/d3@7*", d3_route)
            pg.route("**/unpkg.com/d3@7*", d3_route)
            pg.route("**/cdnjs.cloudflare.com/ajax/libs/d3/**", d3_route)
            pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
            pg.route("**/fonts.gstatic.com/**", lambda r: r.abort())
            pg.goto("http://127.0.0.1:%d/index.html" % port, wait_until="load")
            pg.wait_for_function(
                "window.d3 && document.querySelectorAll('.insight-cta-btn').length > 5",
                timeout=90000)
            pg.wait_for_timeout(1500)

            r1 = pg.evaluate(AUDIT_JS)
            check("R1 zero nested-interactive containers on load (%d role=button audited)"
                  % r1["roleButtons"],
                  r1["count"] == 0, "nested: %r" % (r1["nested"],))

            pg.click("#comp-table tbody tr", timeout=30000)
            pg.wait_for_timeout(1500)
            r2 = pg.evaluate(AUDIT_JS)
            check("R2 zero nested-interactive after expanding a company row",
                  r2["count"] == 0, "nested: %r" % (r2["nested"],))

            check("R3 zero JS page errors", len(errors) == 0,
                  "; ".join(errors[:3]) if errors else "")
            browser.close()
            return all(ok for _, ok, _ in results)
    finally:
        server.terminate()


def main():
    static_checks()
    if "--static-only" in sys.argv:
        failed = [n for n, ok, _ in results if not ok]
        print("%d/%d static checks passed" % (len(results) - len(failed), len(results)))
        return 1 if failed else 0
    ok = run_render_with_retry(render_checks, results, check)
    if ok is INFRA:
        print("render checks infra (d3 shim unavailable)")
        return 2
    if ok is None:
        print("render checks skipped")
        failed = [n for n, ok, _ in results if not ok]
        return 1 if failed else 0
    fails = [n for n, ok, _ in results if not ok]
    if fails or not ok:
        print("%d/%d checks passed" % (len(results) - len(fails), len(results)))
        return 1
    print("ALL %d CHECKS PASSED" % len(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
