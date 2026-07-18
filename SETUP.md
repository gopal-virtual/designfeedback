# Setup: Design Feedback Pipeline

## 1. Prerequisites

- **Python 3.8+** — check with `python3 --version`
- **PostHog account** with API access — [posthog.com](https://posthog.com)

That's all you need. No other dependencies, no npm, no Docker.

## 2. Clone and configure

```bash
git clone <repo-url> && cd DesignFeedback
cp .env.example .env
```

Open `.env` and fill in your PostHog credentials:

```ini
POSTHOG_API_KEY=phx_your_actual_key
POSTHOG_PROJECT_ID=your_project_id
POSTHOG_HOST=https://us.posthog.com
```

Where to find these:
- **API Key:** PostHog → Settings → Personal API keys → Create new
  - Scope: `Query → Read` permission
- **Project ID:** PostHog → Settings → Project → Project ID
- **Host:** `https://us.posthog.com` (US) or `https://eu.posthog.com` (EU) or your self-hosted URL

## 3. Validate the setup

```bash
chmod +x run.sh
./run.sh setup
```

This checks:
- Python version
- `.env` exists and has real (non-placeholder) values
- Directory structure (`facts/`, `audits/`)
- PostHog API connectivity (makes a test query)
- Whether Playwright is installed (optional, for auto-screenshots)

If anything is wrong, it tells you exactly what to fix.

## 4. Folder structure

```
DesignFeedback/
  run.sh                     ← All commands go through here
  .env.example               ← Template (committed)
  .env                       ← Your credentials (gitignored)
  CLAUDE.md                  ← Designer role instructions (auto-read by Claude Code)
  design-principles.md       ← Your durable design POV
  requirements.txt           ← Documents that no pip install is needed
  facts/
    icp.md                   ← ICP, edited by hand
    usage-insights.md        ← Append-only, written by the pull script
  scripts/
    preflight.py             ← Shared pre-flight checks
    posthog_pull.py          ← PostHog data pull
    audit_capture.py         ← Audit directory scaffold + optional auto-screenshots
  audits/
    v0-baseline/             ← Initial screenshots + critique
    v1-improved-designs/     ← Iteration history
```

Everything is plain text/markdown on your machine. No cloud storage required.

## 5. Fill in the templates

- `design-principles.md` — Write your actual design principles.
- `facts/icp.md` — Write your Ideal Customer Profile.
- `facts/usage-insights.md` — Leave as-is; the pull script appends to it.

## 6. Run the pipeline

### Pull fresh PostHog data
```bash
./run.sh pull
```
Check `facts/usage-insights.md` — a new dated section is appended at the bottom.

### Create a design audit
```bash
# Scaffold a new audit directory (add screenshots manually)
./run.sh audit "your-label"

# Or auto-capture screenshots (requires Playwright)
./run.sh audit "your-label" --capture

# Point at localhost or staging instead of production
./run.sh audit "local-test" --capture --url-base http://localhost:3000
```

### Check pipeline status
```bash
./run.sh status
```

## 7. (Optional) Auto-screenshots with Playwright

If you want automated screenshot capture, install Playwright:

```bash
pip install playwright
playwright install chromium
```

Then use the `--capture` flag:
```bash
./run.sh audit "baseline" --capture
```

This is entirely optional. Without Playwright, the audit command scaffolds the directory and you place screenshots manually.

## 8. (Optional) Connect Paper.design via MCP

Paper.design is **not required**. If you want to use it for canvas-based design with Claude Code:

1. Install Paper Desktop from paper.design/downloads.
2. Open Paper Desktop and start (or open) the design file you want the agent to work in.
3. Add Paper as an MCP server to Claude Code:
   ```
   claude mcp add paper -- <command Paper's docs give you for their MCP server>
   ```
   (Paper's docs give you the exact command — it changes as they ship updates, so pull it from paper.design's own MCP setup page.)
4. Verify: `claude mcp list` — you should see `paper` listed as connected.

## 9. (Optional) Run a design session with Claude Code

From the `DesignFeedback/` folder:

```bash
claude
```

Then ask for what you need:

> Design a signup flow for [feature]. Check the current facts first.

Because `CLAUDE.md` is in the folder, Claude Code will automatically
read your design principles and facts before responding.

## 10. Iterating after a new pull

After running `./run.sh pull`, just say:

> Usage data updated — review it and tell me what should change about [the last design].

This closes the loop: new facts in, updated design out.

## 11. Switching to a different app

This workflow is app-agnostic. To point it at a different product:

1. **`CLAUDE.md`** — update the "Current app" section with the new app's name, URL, and key surfaces.
2. **`facts/icp.md`** — rewrite with the new app's ICP. Keep the section headings intact.
3. **`design-principles.md`** — rewrite with principles relevant to the new app. Keep the section headings intact.
4. **`facts/usage-insights.md`** — clear everything below the `---` line. Old app's data isn't useful for the new one.
5. **`scripts/posthog_pull.py`** — update `APP_CONFIG` and `QUERIES` to match the new app's PostHog project and the metrics that matter for its design decisions.
6. Update your `.env` if the new app uses a different PostHog project.

## 12. Troubleshooting

Run `./run.sh setup` — it diagnoses everything and prints fix instructions.

Common issues:

| Symptom | Cause | Fix |
|---------|-------|-----|
| `python3 not found` | Python not installed | Install from [python.org](https://python.org/downloads/) |
| `.env file not found` | Haven't created it | `cp .env.example .env` and fill in values |
| `Placeholder value(s) still in .env` | Forgot to edit `.env` | Replace placeholder values with real credentials |
| `401 Unauthorized` | Bad API key | Create new key: PostHog → Settings → Personal API keys |
| `404 Not Found` | Wrong project ID | Check: PostHog → Settings → Project → Project ID |
| `Can't reach PostHog` | Network / wrong host | Check internet and `POSTHOG_HOST` in `.env` |
| `Permission denied` | `run.sh` not executable | `chmod +x run.sh` |
| `Playwright not installed` | Missing optional dep | `pip install playwright && playwright install chromium` |
