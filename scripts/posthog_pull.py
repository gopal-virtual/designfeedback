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
1. Create a Personal API key in PostHog:
   Settings -> Personal API keys -> create new
2. Set the three env vars below (don't hardcode the key in this file).
3. Edit APP_CONFIG and QUERIES below to match your app.

    export POSTHOG_API_KEY="phx_..."
    export POSTHOG_PROJECT_ID="12345"
    export POSTHOG_HOST="https://us.posthog.com"   # or your self-hosted URL

    python3 scripts/posthog_pull.py
"""

import os
import sys
import json
import datetime
import urllib.request
import urllib.error

# ---------------------------------------------------------------------------
# Load .env file from the project root (no external dependencies needed).
# ---------------------------------------------------------------------------
ENV_FILE = os.path.join(os.path.dirname(__file__), "..", ".env")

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

load_dotenv(ENV_FILE)

API_KEY = os.environ.get("POSTHOG_API_KEY")
PROJECT_ID = os.environ.get("POSTHOG_PROJECT_ID")
HOST = os.environ.get("POSTHOG_HOST", "https://us.posthog.com")

FACTS_FILE = os.path.join(
    os.path.dirname(__file__), "..", "facts", "usage-insights.md"
)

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


def run_query(hogql: str) -> dict:
    url = f"{HOST}/api/projects/{PROJECT_ID}/query/"
    payload = json.dumps({"query": {"kind": "HogQLQuery", "query": hogql}}).encode()
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        print(f"HTTP error querying PostHog: {e.code} {e.read().decode()}", file=sys.stderr)
        sys.exit(1)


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
    if not API_KEY or not PROJECT_ID:
        print(
            "Missing POSTHOG_API_KEY or POSTHOG_PROJECT_ID env vars.",
            file=sys.stderr,
        )
        sys.exit(1)

    date_str = datetime.date.today().isoformat()
    sections = [f"## Pull: {date_str} — {APP_CONFIG['name']} ({APP_CONFIG['url']})\n"]

    for name, hogql in QUERIES.items():
        result = run_query(hogql)
        sections.append(format_result(name, result))
        sections.append("")

    sections.append("_Read: (fill in interpretation here)_\n")
    sections.append("---\n")

    block = "\n".join(sections)

    with open(FACTS_FILE, "a", encoding="utf-8") as f:
        f.write("\n" + block + "\n")

    print(f"Appended pull for {date_str} to {FACTS_FILE}")


if __name__ == "__main__":
    main()
