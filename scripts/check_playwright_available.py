#!/usr/bin/env python3
"""Regression guard: Python playwright must be importable and headless
Chromium must launch in the canary environment.

Failure mode (647th review, 2026-11-30 17:00 PT): this VM had no Python
playwright package, so every render guard's render half silently SKIPPED
("SKIP: render checks need playwright") and exited 0. The shard-1
re-baseline that ran here recorded 63/63 PASS in 47s with render guards
at 0.1-0.5s each -- static-only passes recorded as full passes. The
merged canary state claimed 238 fresh / complete=True while shard 1's
verdicts had never exercised a browser. The same morning's shard-3 run
on a playwright-equipped runner genuinely rendered (17-103s per render
guard) and caught the one real FAIL of the day
(check_network_legend_keyboard, 21:03 UTC, since adjudicated transient
-- 12/12 genuine PASS on re-run). A playwright-less runner is therefore
a silent coverage hole, not a passing suite.

This guard makes the hole visible instead of silent:

  S1 (static, runs in the pre-commit hook): `import playwright`
     succeeds. Missing -> INFRA (exit 2), with the install command.
  S2 (full mode only): headless Chromium launches and closes via
     playwright's sync API (short timeout). Launch failure -> INFRA
     (exit 2). The launch probe is what the render halves actually
     need; an installed-but-broken playwright (no browser binary,
     sandbox failure) must not read as available.

Exit 2 is INFRA, never FAIL: a missing optional test dependency is an
environment gap, not a product defect -- the same convention as the
hook-sync guards. A runner that cannot render must show INFRA in the
merged canary overall, never a clean PASS built on skipped renders.

Usage:
  scripts/check_playwright_available.py              # static + launch probe
  scripts/check_playwright_available.py --static-only # import check only

Exit: 0 = playwright importable (+ Chromium launches in full mode);
      2 = infra problem (playwright missing or Chromium will not launch).

Honors the pre-commit auto-discovery CONTRACT: named scripts/check_<thing>.py
and contains the literal "--static-only" in sys.argv.

History:
  2026-11-30 17:00 - created (647th review). Pins the render-coverage
    hole found the same run: shard 1 re-baselined vacuous on this VM
    until playwright 1.65.2 was installed system-wide (pip install
    --break-system-packages playwright; PEP 668 blocks bare pip and
    --user installs land in a user site this python runs with
    ENABLE_USER_SITE=False, so the package must live in the system
    dist-packages to be importable). Chromium already cached under
    ~/.cache/ms-playwright, so no browser download was needed.
"""
import sys

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL") + ": " + name
          + ("" if ok else " -- " + detail))


def check_import():
    """S1: playwright importable. Returns (ok, detail)."""
    try:
        import playwright  # noqa: F401
    except ImportError as e:
        return False, "playwright not importable (%s); run: pip install --break-system-packages playwright" % e
    return True, ""


def check_launch(timeout_ms=30000):
    """S2: headless Chromium launches and closes. Returns (ok, detail)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        return False, "playwright sync API not importable (%s)" % e
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(args=["--no-proxy-server"],
                                         timeout=timeout_ms)
            version = browser.version
            browser.close()
    except Exception as e:  # noqa: BLE001 - launch failure is the signal
        return False, "Chromium launch failed (%s)" % str(e)[:300]
    return True, "Chromium %s" % version


def main(argv):
    static_only = "--static-only" in argv
    ok_import, detail_import = check_import()
    if not ok_import:
        # INFRA, not FAIL: the exit-consistency guard (S2b) flags any
        # guard that prints a FAIL verdict while exiting rc != 1, so
        # the infra path must print INFRA lines, never route through
        # check() with ok=False.
        print("INFRA: S1 playwright importable -- " + detail_import)
        print("INFRA: render guards will SKIP on this runner; "
              "install playwright to restore genuine render coverage")
        return 2
    check("S1 playwright importable", True)
    if static_only:
        print("1/1 checks passed")
        return 0
    ok_launch, detail_launch = check_launch()
    if not ok_launch:
        print("INFRA: S2 headless Chromium launches -- " + detail_launch)
        print("INFRA: playwright installed but Chromium will not launch; "
              "render guards cannot run genuinely on this runner")
        return 2
    check("S2 headless Chromium launches", True)
    print("2/2 checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
