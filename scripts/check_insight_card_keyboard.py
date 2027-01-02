#!/usr/bin/env python3
"""Regression guard: keyboard pilot extension to insight action cards.

The 2026-10-09 14:00 PT run ran the 5-critic panel across data richness,
visual design, interactivity, network graph quality, and analytical depth.
The interactivity critic flagged the insight-card grid (js/app.js,
renderInsights) as the largest remaining mouse-only surface: the
~26 insight cards carrying a click action (each with an actionHint like
"View scatter plot" / "Filter to CEO transitions") had zero keyboard
reachability — no tabindex, no role, no keydown, no focus ring.

That run made every .insight-clickable card a full keyboard surface
(tabindex/role/aria-label on the card). The 1028th review replaced that
contract: a site-wide nested-interactive audit found exactly 21
role="button" containers with focusable descendants, all insight cards
(compare buttons, clickable tenure bars, corr cells, gov-grade filters),
so descendants were presentational to assistive tech and the card
aria-label hid every data cell. Now:

  1. The card carries no tabindex/role/aria-label/keydown; mouse click
     anywhere on the card still fires ins.action.
  2. The CTA hint is a native <button type="button" class="insight-cta
     insight-cta-btn"> with aria-label "<label>. <actionHint>"; its
     click bubbles to the card handler, so Enter/Space fire ins.action
     exactly once. CEO Tenure gained its missing actionHint
     ("Sort by tenure"); any action card without a hint falls back to
     "View details" so every clickable card has exactly one CTA button.
  3. :focus-visible ring on .insight-cta-btn uses the --accent
     convention and reveals the CTA (opacity 1) on focus as on hover.

Checks:
  A. Static (fast, runs in the pre-commit hook):
     S1 the CTA build emits a native button with aria-label from
        ins.label + actionHint, and the ins.action block sets no
        tabindex/role/aria-label on the card.
     S2 no card keydown listener (native button activation instead);
        CEO Tenure carries its "Sort by tenure" hint.
     S3 the original click handler is retained (keyboard/click parity
        via CTA click bubbling to it).
     S4 css/style.css has the .insight-cta-btn reset plus
        :focus-visible --accent ring with opacity-1 reveal.
     S5 exactly one innerHTML assignment (card.innerHTML = html) in the
        spanned block; the CTA rides the existing card build.
  B. Render (headless Chromium via playwright, 1440px desktop, d3 shim):
     R1 every rendered .insight-clickable card has no role/tabindex/
        aria-label and exactly one native .insight-cta-btn button with
        a "<label>. <hint>" aria-label; zero nested-interactive
        containers in the insights grid.
     R2 pressing Enter on the "Pay vs Performance Alignment" CTA fires
        its scroll action (stubbed scrollToSectionById records the id)
        — keyboard/click parity for the card action path.
     R3 pressing Enter while focus is on a nested compare button does
        NOT fire the card action (stopPropagation) — the button path is
        handled by the button itself.
     R4 zero JS page errors.

Usage:
  scripts/check_insight_card_keyboard.py              # static + render
  scripts/check_insight_card_keyboard.py --static-only

Exit: 0 = all checks pass; 1 = a check failed; 2 = infra problem
(playwright missing, d3 shim unavailable, server would not start).

465th review (2026-11-14): adopted scripts/render_guard_common.py
(slowest unadopted render guard in shard 4, 37.2s state seconds from
the 2026-11-14T17:14Z shard-4 run; re-profiled with the canary's exact
shard function, per the 455th note (17) -- the ranking held exactly:
check_keyboard_scatter_dots_pilot at 33.9s is the runner-up; the
in-shard order held it too, 37.2s vs 33.9s). Pre-fix defects were BOTH
429th-review classes: (#1, no retry wrapper) a transient render
exception raised before any R-check was uncaught -- traceback, exit 1,
0 R-checks, no FAIL verdict; (#2, unmasked silent pass, the 460th-review
shape) main() ignored render_checks()'s return value except for the
None/skip print, so a missing d3 shim exited 0 with all 5 static
checks passed while the render half never ran -- and the INFRA sentinel
itself is truthy, so a render half returning INFRA would have exited 0
the same way (latent silent pass, S4 form). Proved in-process before
the fix (~/workspace/sp500-465/pre465_proof.py: Test A-live rc=0,
"INFRA: could not obtain d3.min.js shim" last line, 0 R-checks;
Test A2 rc=0, "PASS: S5 ..." last line, 0 R-checks; Test B UNCATCHED
RuntimeError on a simulated transient Chromium launch stall). The
adoption restructures main() around run_render_with_retry with the
INFRA-to-exit-2 mapping (main() already returned its exit code, so no
sys.exit-to-return conversion was needed -- the S4 harness observes
the returned rc either way), and adds the "ALL N CHECKS PASSED" /
"N/N checks passed" summary lines this guard never printed.
render_checks() already returned an explicit bool on success, so no
None-on-success fix was needed (458th note (27) checked).
56 unadopted guards remain.

Honors the pre-commit auto-discovery CONTRACT: named scripts/check_<thing>.py
and contains the literal "--static-only" in sys.argv.
"""
import os
import re
import socket
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_guard_common import INFRA, get_d3_bytes, run_render_with_retry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
APP_JS = os.path.join(REPO, "js", "app.js")
CSS = os.path.join(REPO, "css", "style.css")

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL") + ": " + name + ("" if ok else " -- " + detail))


def action_block(app):
    # The CTA-build `if (ins.action)` precedes the wiring block; anchor on
    # the click-handler block (1028th review).
    m = re.search(
        r"if \(ins\.action\) \{\n(?:[\s\S]*?)card\.addEventListener\('click', ins\.action\);\n        \}",
        app)
    return m.group(0) if m else None


def static_checks():
    app = open(APP_JS, encoding="utf-8").read()
    css = open(CSS, encoding="utf-8").read()
    block = action_block(app)

    s1 = (block is not None
          and "card.setAttribute('tabindex'" not in block
          and "card.setAttribute('role'" not in block
          and "card.setAttribute('aria-label'" not in block
          and '<button type="button" class="insight-cta insight-cta-btn"' in app
          and "ins.label + '. ' + ctaHint" in app)
    check("S1 CTA is a native button labelled label+hint; card carries no tabindex/role/aria-label",
          s1, "" if s1 else "CTA button build missing or card keyboard attributes remain")

    s2 = (block is not None
          and "card.addEventListener('keydown'" not in block
          and "actionHint: 'Sort by tenure'" in app
          and "ins.actionHint || 'View details'" in app)
    check("S2 no card keydown; CEO Tenure hint + View-details fallback present",
          s2, "" if s2 else "card keydown remains or hint/fallback missing")

    s3 = (block is not None
          and "card.addEventListener('click', ins.action)" in block)
    check("S3 click handler retained (keyboard/click parity)",
          s3, "" if s3 else "click handler removed or diverged from ins.action")

    m = re.search(
        r"\.insight-cta-btn:focus-visible\s*\{([\s\S]*?)\}",
        css)
    s4 = (m is not None
          and "outline: 2px solid var(--accent)" in m.group(1)
          and "opacity: 1" in m.group(1)
          and re.search(r"\.insight-cta-btn\s*\{[^}]*background: none", css) is not None
          and ".insight-clickable:focus-visible" not in css)
    check("S4 .insight-cta-btn reset + :focus-visible --accent ring with opacity reveal; no card focus rule",
          s4, "" if s4 else "CTA button reset/focus rule missing or card focus rule remains")

    s5 = (block is not None and block.count("innerHTML") == 1
          and "card.innerHTML = html;" in block)
    check("S5 exactly one innerHTML assignment (card.innerHTML = html)",
          s5, "" if s5 else "unexpected innerHTML count in the action block")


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
                "window.d3 && document.querySelectorAll('.insight-clickable').length > 5",
                timeout=90000)
            pg.wait_for_timeout(1500)

            # R1: cards carry no button role; exactly one native CTA
            # button each; zero nested-interactive in the grid.
            r1info = pg.evaluate("""() => {
              const cards = [...document.querySelectorAll('.insight-clickable')];
              const focusSel = 'a[href],button,input,select,textarea,[tabindex]:not([tabindex="-1"]),[role="button"]';
              let nested = 0;
              document.querySelectorAll('#insights-grid [role="button"], #insights-grid button').forEach(el => {
                if (el.querySelectorAll(focusSel).length) nested++;
              });
              const bad = c => {
                const ctas = c.querySelectorAll(':scope .insight-cta-btn');
                return c.hasAttribute('role') || c.hasAttribute('tabindex') ||
                  c.hasAttribute('aria-label') || ctas.length !== 1 ||
                  ctas[0].tagName !== 'BUTTON' || ctas[0].type !== 'button' ||
                  !(ctas[0].getAttribute('aria-label') || '').includes('. ');
              };
              return {n: cards.length, bad: cards.filter(bad).length, nested: nested,
                      sample: cards[0] ? cards[0].querySelector('.insight-cta-btn').getAttribute('aria-label') : null};
            }""")
            r1 = (r1info["n"] > 5 and r1info["bad"] == 0 and r1info["nested"] == 0)
            check("R1 all %d insight cards: no card role/tabindex/label, one native CTA button, nested=0"
                  % r1info["n"],
                  r1, ("n=%d bad=%d nested=%d sample=%r" % (
                      r1info["n"], r1info["bad"], r1info["nested"], r1info["sample"]))
                  if not r1 else "")

            # R2: stub the scroll target, Enter on the PvP card fires its
            # action (same path as click).
            pg.evaluate("""() => {
              window.__scrollCalls = [];
              window.scrollToSectionById = function(id) {
                window.__scrollCalls.push(id); };
            }""")
            pg.evaluate("""() => {
              const btn = [...document.querySelectorAll('.insight-cta-btn')]
                .find(c => (c.getAttribute('aria-label') || '')
                  .indexOf('Pay vs Performance Alignment') === 0);
              if (!btn) throw new Error('pvp CTA not found');
              btn.scrollIntoView({block: 'center'});
              btn.focus();
            }""")
            pg.wait_for_timeout(400)
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(500)
            r2info = pg.evaluate("window.__scrollCalls")
            r2 = (r2info == ["pvp-comparison-section"])
            check("R2 Enter on Pay-vs-Performance CTA button fires scrollToSectionById('pvp-comparison-section')",
                  r2, "calls recorded: %r" % (r2info,) if not r2 else "")

            # R3: Enter on a nested compare button must NOT fire the card
            # action (e.target guard); the button path handles it.
            r3ok = pg.evaluate("""() => {
              window.__toggleCalls = [];
              window._toggleCompare = function(t) { window.__toggleCalls.push(t); };
              window.__scrollCalls = [];
              const btn = document.querySelector('.insight-clickable .insight-compare-btn');
              if (!btn) return 'NO_BTN';
              btn.focus();
              return 'OK';
            }""")
            if r3ok == "NO_BTN":
                check("R3 nested-button guard", False, "no insight-compare-btn rendered")
            else:
                pg.keyboard.press("Enter")
                pg.wait_for_timeout(500)
                r3info = pg.evaluate(
                    "({toggle: window.__toggleCalls, scroll: window.__scrollCalls})")
                r3 = (len(r3info["toggle"]) == 1 and r3info["scroll"] == [])
                check("R3 Enter on nested compare button fires _toggleCompare only, not the card action",
                      r3, "recorded: %r" % (r3info,) if not r3 else "")

            # R4: zero JS page errors across the lifecycle.
            check("R4 zero JS page errors", len(errors) == 0,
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
