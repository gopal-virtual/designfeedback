#!/usr/bin/env python3
"""
preflight.py

Shared pre-flight checks used by all pipeline scripts.
Each check returns a (passed: bool, message: str) tuple.
Run standalone to see a full status report.

Usage:
    python3 scripts/preflight.py          # run all checks
    python3 scripts/preflight.py --quick  # skip network checks
"""

import os
import sys
import json
import urllib.request
import urllib.error

# ---------------------------------------------------------------------------
# Paths (relative to project root)
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
ENV_FILE = os.path.join(PROJECT_ROOT, ".env")
ENV_EXAMPLE = os.path.join(PROJECT_ROOT, ".env.example")
FACTS_DIR = os.path.join(PROJECT_ROOT, "facts")
AUDITS_DIR = os.path.join(PROJECT_ROOT, "audits")
USAGE_FILE = os.path.join(FACTS_DIR, "usage-insights.md")

# Placeholder values that indicate the user hasn't configured .env yet
PLACEHOLDER_VALUES = {
    "POSTHOG_API_KEY": "phx_your_personal_read_only_key",
    "POSTHOG_PROJECT_ID": "your_project_id",
}


# ---------------------------------------------------------------------------
# .env loader (same zero-dependency approach as posthog_pull.py)
# ---------------------------------------------------------------------------
def load_dotenv(path):
    """Read key=value pairs from a .env file into os.environ."""
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip().strip("\"'")
            if value:
                os.environ.setdefault(key, value)


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------
def check_python_version():
    """Python >= 3.8 is required."""
    v = sys.version_info
    if v >= (3, 8):
        return True, f"Python {v.major}.{v.minor}.{v.micro}"
    return False, (
        f"Python {v.major}.{v.minor} found — 3.8+ required.\n"
        "  Fix: Install Python 3.8+ from https://python.org/downloads/"
    )


def check_env_file():
    """Check .env exists."""
    if os.path.isfile(ENV_FILE):
        return True, ".env file found"
    fix = "  Fix: cp .env.example .env  — then fill in your PostHog credentials."
    if not os.path.isfile(ENV_EXAMPLE):
        fix = "  Fix: Create a .env file with POSTHOG_API_KEY, POSTHOG_PROJECT_ID, and POSTHOG_HOST."
    return False, f".env file not found.\n{fix}"


def check_env_values():
    """Check .env has non-placeholder values for required keys."""
    load_dotenv(ENV_FILE)

    missing = []
    placeholder = []
    for key, placeholder_val in PLACEHOLDER_VALUES.items():
        val = os.environ.get(key, "")
        if not val:
            missing.append(key)
        elif val == placeholder_val:
            placeholder.append(key)

    if missing:
        return False, (
            f"Missing env var(s): {', '.join(missing)}\n"
            "  Fix: Open .env and set these values. See .env.example for the format."
        )
    if placeholder:
        return False, (
            f"Placeholder value(s) still in .env: {', '.join(placeholder)}\n"
            "  Fix: Replace the placeholder values in .env with your actual PostHog credentials.\n"
            "       Get your API key at: PostHog → Settings → Personal API keys\n"
            "       Get your Project ID at: PostHog → Settings → Project → Project ID"
        )
    return True, "PostHog credentials configured"


def check_directory_structure():
    """Check expected directories exist."""
    problems = []
    for d in [FACTS_DIR, AUDITS_DIR]:
        if not os.path.isdir(d):
            problems.append(d)
    if problems:
        names = ", ".join(os.path.basename(d) for d in problems)
        return False, (
            f"Missing directories: {names}\n"
            "  Fix: Run `mkdir -p facts audits` from the project root."
        )
    return True, "Directory structure intact"


def check_usage_insights_file():
    """Check usage-insights.md exists."""
    if os.path.isfile(USAGE_FILE):
        return True, "facts/usage-insights.md exists"
    return False, (
        "facts/usage-insights.md is missing.\n"
        "  Fix: Create it with a header. The pull script will append to it."
    )


def check_posthog_connectivity():
    """Verify PostHog credentials by making a lightweight test query."""
    load_dotenv(ENV_FILE)
    api_key = os.environ.get("POSTHOG_API_KEY", "")
    project_id = os.environ.get("POSTHOG_PROJECT_ID", "")
    host = os.environ.get("POSTHOG_HOST", "https://us.posthog.com")

    if not api_key or not project_id:
        return False, "Skipped — credentials not configured yet."

    # Check for placeholder values
    for key, placeholder_val in PLACEHOLDER_VALUES.items():
        if os.environ.get(key, "") == placeholder_val:
            return False, "Skipped — placeholder credentials detected."

    url = f"{host}/api/projects/{project_id}/query/"
    payload = json.dumps({
        "query": {"kind": "HogQLQuery", "query": "SELECT 1"}
    }).encode()
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                return True, "PostHog API connection verified"
            return False, f"PostHog responded with status {resp.status}"
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode()[:200]
        except Exception:
            pass
        if e.code == 401:
            return False, (
                "PostHog returned 401 Unauthorized.\n"
                "  Fix: Your API key is invalid or expired.\n"
                "       Create a new one at: PostHog → Settings → Personal API keys\n"
                "       Make sure it has 'Query → Read' permission scope."
            )
        if e.code == 404:
            return False, (
                "PostHog returned 404 Not Found.\n"
                "  Fix: Your Project ID is incorrect.\n"
                "       Find it at: PostHog → Settings → Project → Project ID"
            )
        return False, f"PostHog HTTP {e.code}: {body}"
    except urllib.error.URLError as e:
        return False, (
            f"Can't reach PostHog at {host}.\n"
            f"  Error: {e.reason}\n"
            "  Fix: Check your internet connection and the POSTHOG_HOST value in .env."
        )
    except Exception as e:
        return False, f"Unexpected error connecting to PostHog: {e}"


def check_playwright():
    """Check if Playwright is available for automated screenshots."""
    try:
        import playwright  # noqa: F401
        return True, "Playwright installed (automated screenshots available)"
    except ImportError:
        return False, (
            "Playwright not installed (automated screenshots unavailable — manual mode only).\n"
            "  Optional fix: pip install playwright && playwright install chromium"
        )


def check_run_sh_executable():
    """Check if run.sh is executable."""
    run_sh = os.path.join(PROJECT_ROOT, "run.sh")
    if not os.path.isfile(run_sh):
        return False, "run.sh not found."
    if os.access(run_sh, os.X_OK):
        return True, "run.sh is executable"
    return False, (
        "run.sh is not executable.\n"
        "  Fix: chmod +x run.sh"
    )


# ---------------------------------------------------------------------------
# Pipeline status
# ---------------------------------------------------------------------------
def get_pipeline_status():
    """Return a dict of pipeline status info."""
    status = {}

    # Last pull date
    if os.path.isfile(USAGE_FILE):
        with open(USAGE_FILE, encoding="utf-8") as f:
            content = f.read()
        # Find the last "## Pull: YYYY-MM-DD" line
        last_pull = None
        for line in content.splitlines():
            if line.startswith("## Pull:"):
                # Extract date from "## Pull: 2026-07-16 — ..."
                parts = line.split("—")[0].replace("## Pull:", "").strip()
                last_pull = parts
        status["last_pull"] = last_pull or "never"
    else:
        status["last_pull"] = "never (file missing)"

    # Audit versions
    if os.path.isdir(AUDITS_DIR):
        versions = sorted([
            d for d in os.listdir(AUDITS_DIR)
            if d.startswith("v") and os.path.isdir(os.path.join(AUDITS_DIR, d))
        ])
        status["audit_versions"] = versions if versions else ["none"]
    else:
        status["audit_versions"] = ["none (directory missing)"]

    # Playwright
    try:
        import playwright  # noqa: F401
        status["playwright"] = "installed"
    except ImportError:
        status["playwright"] = "not installed"

    return status


# ---------------------------------------------------------------------------
# Run all checks
# ---------------------------------------------------------------------------
def run_all_checks(include_network=True, include_optional=True):
    """
    Run all pre-flight checks.

    Returns:
        checks: list of (name, passed, message) tuples
        all_passed: bool — True if all required checks passed
    """
    checks = []

    required = [
        ("Python version", check_python_version),
        (".env file", check_env_file),
        ("PostHog credentials", check_env_values),
        ("Directory structure", check_directory_structure),
        ("Usage insights file", check_usage_insights_file),
        ("run.sh executable", check_run_sh_executable),
    ]

    for name, fn in required:
        passed, msg = fn()
        checks.append((name, passed, msg, True))

    if include_network:
        passed, msg = check_posthog_connectivity()
        checks.append(("PostHog connectivity", passed, msg, True))

    if include_optional:
        passed, msg = check_playwright()
        checks.append(("Playwright (optional)", passed, msg, False))

    all_required_passed = all(passed for _, passed, _, is_required in checks if is_required)
    return checks, all_required_passed


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------
def main():
    import argparse
    parser = argparse.ArgumentParser(description="Run pre-flight checks for the design feedback pipeline")
    parser.add_argument("--quick", action="store_true", help="Skip network checks")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    checks, all_passed = run_all_checks(include_network=not args.quick)

    if args.json:
        output = {
            "checks": [
                {"name": name, "passed": passed, "message": msg, "required": req}
                for name, passed, msg, req in checks
            ],
            "all_required_passed": all_passed,
            "status": get_pipeline_status(),
        }
        print(json.dumps(output, indent=2))
        sys.exit(0 if all_passed else 1)

    # Pretty-print
    print("\n  Design Feedback Pipeline — Pre-flight Checks\n")
    print("  " + "─" * 50)

    for name, passed, msg, is_required in checks:
        icon = "✅" if passed else ("❌" if is_required else "⚠️ ")
        label = f"  {icon} {name}: {msg.splitlines()[0]}"
        print(label)
        # Print fix instructions on failure (indented under the check)
        if not passed:
            for line in msg.splitlines()[1:]:
                print(f"     {line}")

    print("  " + "─" * 50)

    if all_passed:
        print("\n  ✅ All checks passed — pipeline is ready to run.\n")
    else:
        failed = sum(1 for _, p, _, r in checks if not p and r)
        print(f"\n  ❌ {failed} required check(s) failed — fix the issues above and re-run.\n")

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
