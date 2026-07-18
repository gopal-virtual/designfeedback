#!/usr/bin/env python3
"""
posthog_pull.py

Pulls usage data from PostHog via the /query (HogQL) endpoint and appends
a dated, human-readable summary to facts/usage-insights.md.

Run manually whenever you want a fresh pull, or on a cron schedule.
Nothing here touches cloud storage — it reads from PostHog's API and
writes to a local file.

SETUP
-----
1. Copy .env.example to .env and fill in your PostHog credentials.
2. Edit APP_CONFIG and QUERIES below to match your app.
3. Run:  python3 scripts/posthog_pull.py
   Or:   ./run.sh pull

FLAGS
-----
    --dry-run    Validate credentials and test connectivity without writing to file.
"""

import os
import sys
import json
import datetime
import urllib.request
import urllib.error

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.normpath(os.path.join(SCRIPT_DIR, ".."))
ENV_FILE = os.path.join(PROJECT_ROOT, ".env")
ENV_EXAMPLE = os.path.join(PROJECT_ROOT, ".env.example")

FACTS_FILE = os.path.join(PROJECT_ROOT, "facts", "usage-insights.md")

# Placeholder values that indicate the user hasn't configured .env yet
PLACEHOLDER_VALUES = {
    "POSTHOG_API_KEY": "phx_your_personal_read_only_key",
    "POSTHOG_PROJECT_ID": "your_project_id",
}

# ---------------------------------------------------------------------------
# Load .env file from the project root (no external dependencies needed).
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
            if value:  # only set if non-empty
                os.environ.setdefault(key, value)


def err(msg):
    """Print an error message and exit."""
    print(f"\n❌ {msg}\n", file=sys.stderr)
    sys.exit(1)


def warn(msg):
    """Print a warning."""
    print(f"⚠️  {msg}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Validate environment before doing anything
# ---------------------------------------------------------------------------
def validate_env():
    """Check .env and credentials. Returns (api_key, project_id, host)."""
    # Check .env exists
    if not os.path.isfile(ENV_FILE):
        fix = "cp .env.example .env" if os.path.isfile(ENV_EXAMPLE) else "create a .env file"
        err(
            f".env file not found.\n"
            f"  Fix: {fix}\n"
            f"  Then fill in your PostHog credentials.\n"
            f"  See: PostHog → Settings → Personal API keys"
        )

    load_dotenv(ENV_FILE)

    api_key = os.environ.get("POSTHOG_API_KEY", "")
    project_id = os.environ.get("POSTHOG_PROJECT_ID", "")
    host = os.environ.get("POSTHOG_HOST", "https://us.posthog.com")

    # Check for missing values
    if not api_key:
        err(
            "POSTHOG_API_KEY is not set in .env.\n"
            "  Fix: Open .env and add your API key.\n"
            "  Get one at: PostHog → Settings → Personal API keys\n"
            "  Make sure it has 'Query → Read' permission scope."
        )
    if not project_id:
        err(
            "POSTHOG_PROJECT_ID is not set in .env.\n"
            "  Fix: Open .env and add your project ID.\n"
            "  Find it at: PostHog → Settings → Project → Project ID"
        )

    # Check for placeholder values
    if api_key == PLACEHOLDER_VALUES["POSTHOG_API_KEY"]:
        err(
            "POSTHOG_API_KEY still has the placeholder value.\n"
            "  Fix: Replace it in .env with your actual PostHog API key.\n"
            "  Get one at: PostHog → Settings → Personal API keys"
        )
    if project_id == PLACEHOLDER_VALUES["POSTHOG_PROJECT_ID"]:
        err(
            "POSTHOG_PROJECT_ID still has the placeholder value.\n"
            "  Fix: Replace it in .env with your actual project ID.\n"
            "  Find it at: PostHog → Settings → Project → Project ID"
        )

    return api_key, project_id, host


# ---------------------------------------------------------------------------
# APP CONFIG — change this when switching to a different app.
# ---------------------------------------------------------------------------
APP_CONFIG = {
    "name": "StatPecker",
    "url": "https://app.statpecker.com",
}

# ---------------------------------------------------------------------------
# QUERIES — edit these HogQL queries to match what you actually want to track.
# Keep a LIMIT on every query — the query endpoint returns up to 100 rows
# by default, and up to 50k with an explicit LIMIT.
#
# To switch apps: replace these queries with ones relevant to the new app.
# ---------------------------------------------------------------------------
QUERIES = {
    # Core activation: are people actually creating visuals?
    "top_events_last_7d": """
        SELECT event, count() as c
        FROM events
        WHERE timestamp > now() - INTERVAL 7 DAY
          AND event NOT LIKE '$%'
        GROUP BY event
        ORDER BY c DESC
        LIMIT 15
    """,

    # User volume: how many unique users in the last week?
    "distinct_users_last_7d": """
        SELECT count(DISTINCT person_id) as users
        FROM events
        WHERE timestamp > now() - INTERVAL 7 DAY
    """,

    # Key custom events — track the product-specific actions
    "product_events_last_7d": """
        SELECT event, count() as c
        FROM events
        WHERE timestamp > now() - INTERVAL 7 DAY
          AND event NOT LIKE '$%'
        GROUP BY event
        ORDER BY c DESC
        LIMIT 20
    """,

    # Retention signal: users who came back on more than one distinct day
    "returning_users_last_30d": """
        SELECT count() as returning_users
        FROM (
            SELECT person_id
            FROM events
            WHERE timestamp > now() - INTERVAL 30 DAY
            GROUP BY person_id
            HAVING count(DISTINCT toDate(timestamp)) > 1
        )
    """,

    # Page-level engagement: which pages get the most views?
    "top_pages_last_7d": """
        SELECT properties.$current_url as page, count() as views
        FROM events
        WHERE timestamp > now() - INTERVAL 7 DAY
          AND event = '$pageview'
        GROUP BY page
        ORDER BY views DESC
        LIMIT 10
    """,
}


def run_query(hogql: str, api_key: str, project_id: str, host: str) -> dict:
    """Execute a HogQL query against PostHog. Returns parsed JSON response."""
    url = f"{host}/api/projects/{project_id}/query/"
    payload = json.dumps({"query": {"kind": "HogQLQuery", "query": hogql}}).encode()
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
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode()[:300]
        except Exception:
            pass

        if e.code == 401:
            err(
                "PostHog returned 401 Unauthorized.\n"
                "  Your API key is invalid or expired.\n"
                "  Fix: Create a new API key at PostHog → Settings → Personal API keys\n"
                "       Make sure it has 'Query → Read' permission scope.\n"
                "       Then update POSTHOG_API_KEY in .env."
            )
        elif e.code == 404:
            err(
                "PostHog returned 404 Not Found.\n"
                "  Your Project ID is likely incorrect.\n"
                "  Fix: Check your project ID at PostHog → Settings → Project → Project ID\n"
                "       Then update POSTHOG_PROJECT_ID in .env."
            )
        elif e.code == 429:
            err(
                "PostHog returned 429 Too Many Requests.\n"
                "  You've hit the API rate limit.\n"
                "  Fix: Wait a few minutes and try again."
            )
        else:
            err(f"PostHog HTTP error {e.code}.\n  Response: {body}")

    except urllib.error.URLError as e:
        err(
            f"Can't reach PostHog at {host}.\n"
            f"  Error: {e.reason}\n"
            "  Fix: Check your internet connection.\n"
            "       Verify POSTHOG_HOST in .env is correct (default: https://us.posthog.com)."
        )
    except json.JSONDecodeError:
        err("PostHog returned invalid JSON. The API may be temporarily down — try again later.")


def test_connectivity(api_key: str, project_id: str, host: str):
    """Run a trivial query to verify credentials work."""
    print("  Testing PostHog connection...", end=" ", flush=True)
    run_query("SELECT 1", api_key, project_id, host)
    print("✅")


def format_result(name: str, result: dict) -> str:
    cols = result.get("columns", [])
    rows = result.get("results", [])
    lines = [f"**{name}**"]
    if not rows:
        lines.append("- (no data returned)")
        return "\n".join(lines)
    for row in rows:
        pairs = ", ".join(f"{c}={v}" for c, v in zip(cols, row))
        lines.append(f"- {pairs}")
    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Pull usage data from PostHog")
    parser.add_argument("--dry-run", action="store_true",
                        help="Validate credentials and test connectivity without writing to file")
    args = parser.parse_args()

    # Validate environment
    api_key, project_id, host = validate_env()

    # Test connectivity first
    test_connectivity(api_key, project_id, host)

    if args.dry_run:
        print("\n✅ Dry run passed — credentials are valid and PostHog is reachable.")
        print(f"   Would append to: {FACTS_FILE}")
        sys.exit(0)

    # Run all queries
    date_str = datetime.date.today().isoformat()
    sections = [f"## Pull: {date_str} — {APP_CONFIG['name']} ({APP_CONFIG['url']})\n"]

    for name, hogql in QUERIES.items():
        print(f"  Running query: {name}...", end=" ", flush=True)
        result = run_query(hogql, api_key, project_id, host)
        sections.append(format_result(name, result))
        sections.append("")
        print("✅")

    sections.append("_Read: (fill in interpretation here)_\n")
    sections.append("---\n")

    block = "\n".join(sections)

    # Ensure facts directory exists
    facts_dir = os.path.dirname(FACTS_FILE)
    if not os.path.isdir(facts_dir):
        os.makedirs(facts_dir, exist_ok=True)
        warn(f"Created missing directory: {facts_dir}")

    with open(FACTS_FILE, "a", encoding="utf-8") as f:
        f.write("\n" + block + "\n")

    print(f"\n✅ Appended pull for {date_str} to {FACTS_FILE}")


if __name__ == "__main__":
    main()
