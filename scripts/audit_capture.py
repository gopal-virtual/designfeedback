#!/usr/bin/env python3
"""
audit_capture.py

Creates a versioned design audit directory under audits/ with metadata,
report stub, and (optionally) automated screenshots.

Usage:
    python3 scripts/audit_capture.py --label "post-nav-redesign"
    python3 scripts/audit_capture.py --label "baseline" --capture
    python3 scripts/audit_capture.py --label "staging-test" --capture --url-base http://localhost:3000

Modes:
    Default (no --capture):
        Scaffolds the audit directory with empty screenshots/ folder.
        You place screenshots there manually.

    With --capture:
        Uses Playwright (headless Chromium) to auto-screenshot each page.
        Requires: pip install playwright && playwright install chromium

    With --capture --url-base <url>:
        Same as above but screenshots are taken from a custom base URL
        (e.g., localhost for local dev, or a staging URL).
"""

import os
import sys
import json
import datetime
import argparse

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.normpath(os.path.join(SCRIPT_DIR, ".."))
AUDITS_DIR = os.path.join(PROJECT_ROOT, "audits")

# Pages to audit — edit when switching apps
PAGES = [
    {"slug": "welcome", "url": "/welcome", "label": "Landing / Welcome"},
    {"slug": "projects", "url": "/projects", "label": "Projects Dashboard"},
    {"slug": "embeds-list", "url": "/projects/{id}", "label": "Embeds List"},
    {"slug": "editor", "url": "/embed-edit/{id}", "label": "Embed Editor"},
    {"slug": "pricing", "url": "/pricing", "label": "Pricing"},
]

# Default app URL
DEFAULT_URL_BASE = "https://app.statpecker.com"


def err(msg):
    """Print an error message and exit."""
    print(f"\n❌ {msg}\n", file=sys.stderr)
    sys.exit(1)


def warn(msg):
    """Print a warning."""
    print(f"⚠️  {msg}")


def get_next_version():
    """Find the next version number based on existing audit dirs."""
    if not os.path.isdir(AUDITS_DIR):
        return 0
    existing = []
    for name in os.listdir(AUDITS_DIR):
        if name.startswith("v") and os.path.isdir(os.path.join(AUDITS_DIR, name)):
            try:
                num = int(name.split("-")[0][1:])
                existing.append(num)
            except ValueError:
                pass
    return max(existing) + 1 if existing else 0


def check_playwright():
    """Check if Playwright is importable and Chromium is installed."""
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
    except ImportError:
        err(
            "Playwright is not installed.\n"
            "  The --capture flag requires Playwright for automated screenshots.\n"
            "  Fix: pip install playwright && playwright install chromium\n"
            "\n"
            "  Or run without --capture to scaffold the audit directory manually:\n"
            "  python3 scripts/audit_capture.py --label \"your-label\""
        )

    # Check if chromium browser is installed
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            browser.close()
    except Exception as e:
        err(
            f"Playwright Chromium browser not ready.\n"
            f"  Error: {e}\n"
            "  Fix: playwright install chromium"
        )


def check_url_reachable(url):
    """Quick check if a URL is reachable."""
    import urllib.request
    import urllib.error

    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=10):
            return True
    except urllib.error.HTTPError:
        # HTTP errors (4xx/5xx) mean the server is reachable
        return True
    except Exception as e:
        warn(f"Can't reach {url}: {e}")
        return False


def capture_screenshots(pages, url_base, screenshots_path):
    """Use Playwright to capture screenshots of each page."""
    from playwright.sync_api import sync_playwright

    # Filter out pages with placeholder URLs (like {id})
    capturable = []
    skipped = []
    for page in pages:
        if "{" in page["url"]:
            skipped.append(page)
        else:
            capturable.append(page)

    if skipped:
        print(f"\n  ⚠️  Skipping {len(skipped)} page(s) with dynamic URLs (require real IDs):")
        for page in skipped:
            print(f"     - {page['label']} ({page['url']})")
        print(f"     Place screenshots for these manually in {screenshots_path}/\n")

    if not capturable:
        warn("No pages with static URLs to capture.")
        return []

    # Check base URL is reachable
    if not check_url_reachable(url_base):
        err(
            f"Can't reach {url_base}.\n"
            "  Fix: Make sure the app is running and accessible.\n"
            f"       Or use --url-base to point to a different URL (e.g., http://localhost:3000)."
        )

    captured = []
    print(f"\n  📸 Capturing {len(capturable)} screenshot(s) from {url_base}...\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=2,
        )
        page = ctx.new_page()

        for page_info in capturable:
            full_url = url_base.rstrip("/") + page_info["url"]
            out_path = os.path.join(screenshots_path, f"{page_info['slug']}.png")

            print(f"  → {page_info['label']} ({full_url})...", end=" ", flush=True)
            try:
                page.goto(full_url, wait_until="networkidle", timeout=30000)
                page.screenshot(path=out_path, full_page=True)
                captured.append(f"screenshots/{page_info['slug']}.png")
                print("✅")
            except Exception as e:
                print(f"❌ ({e})")
                warn(f"Failed to capture {page_info['label']}. Take this screenshot manually.")

        browser.close()

    return captured


def create_audit_dir(version: int, label: str = "", capture: bool = False, url_base: str = DEFAULT_URL_BASE):
    """Create the audit directory structure and optionally capture screenshots."""
    dir_name = f"v{version}"
    if label:
        dir_name += f"-{label}"

    audit_path = os.path.join(AUDITS_DIR, dir_name)
    screenshots_path = os.path.join(audit_path, "screenshots")
    os.makedirs(screenshots_path, exist_ok=True)

    captured_files = []

    # Capture screenshots if requested
    if capture:
        captured_files = capture_screenshots(PAGES, url_base, screenshots_path)

    # Create metadata
    metadata = {
        "version": version,
        "label": label,
        "date": datetime.date.today().isoformat(),
        "app": "StatPecker",
        "app_url": url_base,
        "pages": PAGES,
        "screenshots": captured_files,
        "capture_mode": "automated" if capture else "manual",
        "notes": "",
    }

    meta_path = os.path.join(audit_path, "metadata.json")
    if not os.path.exists(meta_path):
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

    # Create audit report stub
    report_path = os.path.join(audit_path, "audit.md")
    if not os.path.exists(report_path):
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(f"# Design Audit — {dir_name}\n\n")
            f.write(f"**Date:** {metadata['date']}\n")
            f.write(f"**App:** {metadata['app']} ({metadata['app_url']})\n\n")
            f.write("## Screenshots\n\n")
            for page in PAGES:
                f.write(f"### {page['label']}\n\n")
                f.write(f"![{page['label']}](screenshots/{page['slug']}.png)\n\n")
                f.write(f"**Findings:**\n- \n\n")
            f.write("## Summary\n\n")
            f.write("### What's working\n- \n\n")
            f.write("### What needs improvement\n- \n\n")
            f.write("### Priority actions\n- \n\n")

    # Print summary
    print(f"\n{'─' * 50}")
    print(f"  ✅ Created audit: {dir_name}")
    print(f"  📂 Path: {audit_path}")
    print(f"  📄 Report: {report_path}")
    print(f"  📸 Screenshots: {screenshots_path}/")

    if captured_files:
        print(f"     Captured: {len(captured_files)} screenshot(s)")

    # Check for missing screenshots
    expected = {p["slug"] + ".png" for p in PAGES}
    actual = set(os.listdir(screenshots_path)) if os.path.isdir(screenshots_path) else set()
    missing = expected - actual
    if missing:
        print(f"\n  ⚠️  Missing {len(missing)} screenshot(s):")
        for slug in sorted(missing):
            matching = [p for p in PAGES if p["slug"] + ".png" == slug]
            label = matching[0]["label"] if matching else slug
            print(f"     - {label} → {slug}")
        print(f"\n  Next steps:")
        print(f"    1. Place missing screenshots in {screenshots_path}/")
        print(f"    2. Fill in findings at {report_path}")
    else:
        print(f"\n  Next steps:")
        print(f"    1. Review screenshots in {screenshots_path}/")
        print(f"    2. Fill in findings at {report_path}")

    print(f"{'─' * 50}\n")
    return audit_path


def main():
    parser = argparse.ArgumentParser(
        description="Create a versioned design audit",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --label "baseline"                      # scaffold only
  %(prog)s --label "baseline" --capture             # scaffold + auto-screenshot
  %(prog)s --label "local-test" --capture --url-base http://localhost:3000
        """,
    )
    parser.add_argument("--version", type=int, default=None,
                        help="Version number (auto-increments if omitted)")
    parser.add_argument("--label", type=str, default="",
                        help="Label for this audit version (e.g., 'nav-redesign')")
    parser.add_argument("--capture", action="store_true",
                        help="Auto-capture screenshots using Playwright (headless Chromium)")
    parser.add_argument("--url-base", type=str, default=DEFAULT_URL_BASE,
                        help=f"Base URL for screenshot capture (default: {DEFAULT_URL_BASE})")
    args = parser.parse_args()

    # If --capture is requested, validate Playwright is available
    if args.capture:
        check_playwright()

    version = args.version if args.version is not None else get_next_version()
    create_audit_dir(version, args.label, capture=args.capture, url_base=args.url_base)


if __name__ == "__main__":
    main()
