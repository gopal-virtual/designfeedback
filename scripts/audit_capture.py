#!/usr/bin/env python3
"""
audit_capture.py

Captures the current state of app screenshots for a versioned design audit.
Creates a new versioned directory (v0, v1, v2...) under audits/ and stores
screenshots + metadata.

Usage:
    python3 scripts/audit_capture.py [--version v1] [--label "post-nav-redesign"]

If --version is omitted, it auto-increments from the latest existing version.
Screenshots are captured manually (browser) and placed in the screenshots/ dir.
This script creates the folder structure and audit metadata stub.
"""

import os
import sys
import json
import datetime
import argparse

AUDITS_DIR = os.path.join(os.path.dirname(__file__), "..", "audits")

# Pages to audit — edit when switching apps
PAGES = [
    {"slug": "welcome", "url": "/welcome", "label": "Landing / Welcome"},
    {"slug": "projects", "url": "/projects", "label": "Projects Dashboard"},
    {"slug": "embeds-list", "url": "/projects/{id}", "label": "Embeds List"},
    {"slug": "editor", "url": "/embed-edit/{id}", "label": "Embed Editor"},
    {"slug": "pricing", "url": "/pricing", "label": "Pricing"},
]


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


def create_audit_dir(version: int, label: str = ""):
    """Create the audit directory structure."""
    dir_name = f"v{version}"
    if label:
        dir_name += f"-{label}"

    audit_path = os.path.join(AUDITS_DIR, dir_name)
    screenshots_path = os.path.join(audit_path, "screenshots")
    os.makedirs(screenshots_path, exist_ok=True)

    # Create metadata
    metadata = {
        "version": version,
        "label": label,
        "date": datetime.date.today().isoformat(),
        "app": "StatPecker",
        "app_url": "https://app.statpecker.com",
        "pages": PAGES,
        "screenshots": [],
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

    print(f"Created audit directory: {audit_path}")
    print(f"  Screenshots dir: {screenshots_path}")
    print(f"  Metadata: {meta_path}")
    print(f"  Report stub: {report_path}")
    print(f"\nNext steps:")
    print(f"  1. Place screenshots in {screenshots_path}/")
    print(f"  2. Fill in {report_path}")
    return audit_path


def main():
    parser = argparse.ArgumentParser(description="Create a versioned design audit")
    parser.add_argument("--version", type=int, default=None)
    parser.add_argument("--label", type=str, default="")
    args = parser.parse_args()

    version = args.version if args.version is not None else get_next_version()
    create_audit_dir(version, args.label)


if __name__ == "__main__":
    main()
