# StatPecker Design Feedback Pipeline

A data-driven local design feedback loop connecting **PostHog Analytics**, **Paper.design (optional, via MCP)**, and **Claude Code** to continuously audit and improve the user interface.

---

## 🚀 Quick Start

```bash
git clone <repo-url> && cd DesignFeedback
cp .env.example .env          # then fill in your PostHog credentials
chmod +x run.sh               # make the runner executable
./run.sh setup                # validates everything and tells you what's missing
```

That's it. The setup command checks Python, `.env`, directory structure, and PostHog connectivity — and tells you exactly what to fix if anything is wrong.

---

## 🔁 The Design Loop

```mermaid
graph TD
    PH[PostHog Analytics] -->|scripts/posthog_pull.py| UI[facts/usage-insights.md]
    UI -->|Synthesis| Agent[Claude Designer Node]
    DP[design-principles.md] -->|Synthesis| Agent
    ICP[facts/icp.md] -->|Synthesis| Agent
    Agent -->|Paper MCP| Paper[Paper.design Canvas]
    Paper -->|export/screenshots| Audit[audits/vX-audit/]
    Audit -->|Iteration Reference| Agent
```

1. **Pull Metrics:** Custom HogQL queries pull usage details (top events, retention, funnel pageviews) from PostHog.
2. **Review Facts:** These signals are appended to `usage-insights.md` and read alongside durable `design-principles.md` and user profiles (`icp.md`).
3. **Design on Canvas:** The agent makes incremental visual updates directly on the Paper.design canvas using real HTML/CSS (or you design manually — Paper is optional).
4. **Audit and Capture:** Completed designs are exported as versioned screenshots under `audits/` — either manually or via automated Playwright capture.
5. **Ship and Measure:** Changes are built in the codebase, shipped to production, and new metrics flow back into PostHog.

---

## 📂 Project Structure

```
DesignFeedback/
  run.sh                     ← Runner script (setup, pull, audit, status)
  .env.example               ← Template for PostHog credentials (copy to .env)
  .env                       ← Your actual credentials (gitignored)
  CLAUDE.md                  ← Designer rules & versioned audit instructions
  SETUP.md                   ← Comprehensive setup documentation
  design-principles.md       ← Durable design POV (Visuals, Interactions, Copy)
  requirements.txt           ← Documents stdlib-only dependency (no pip needed)
  facts/
    icp.md                   ← Ideal Customer Profile (ICP) for the target app
    usage-insights.md        ← Append-only PostHog pull output
  scripts/
    preflight.py             ← Shared pre-flight checks (used by all scripts)
    posthog_pull.py          ← PostHog data pull script
    audit_capture.py         ← Versioned design audit generator (+ optional auto-screenshots)
  audits/
    v0-baseline/             ← Original app screenshots & baseline critique
    v1-improved-designs/     ← v1 redesigns of Welcome Hero & Projects page
```

---

## 🛠️ Running the Pipeline

### Check your setup
```bash
./run.sh setup     # validates env, credentials, directory structure
./run.sh status    # shows last pull date, audit count, Playwright availability
```

### Pull latest PostHog metrics
```bash
./run.sh pull              # fetch and append to facts/usage-insights.md
./run.sh pull --dry-run    # validate credentials without writing
```

### Create a design audit
```bash
# Scaffold only (place screenshots manually)
./run.sh audit "dashboard-redesign"

# Auto-capture screenshots from the live app (requires Playwright)
./run.sh audit "baseline" --capture

# Auto-capture from localhost or staging
./run.sh audit "local-test" --capture --url-base http://localhost:3000
```

> **Note:** Automated screenshots require Playwright. Install it with:
> ```bash
> pip install playwright && playwright install chromium
> ```
> This is entirely optional — the pipeline works without it.

---

## ⚙️ Initial Setup

### 1. PostHog Credentials

Copy the template and fill in your values:
```bash
cp .env.example .env
```

Then edit `.env`:
```ini
POSTHOG_API_KEY=phx_your_actual_key_here
POSTHOG_PROJECT_ID=your_project_id
POSTHOG_HOST=https://us.posthog.com
```

- **API Key:** PostHog → Settings → Personal API keys → Create new (needs `Query → Read` scope)
- **Project ID:** PostHog → Settings → Project → Project ID
- **Host:** Usually `https://us.posthog.com` (or `https://eu.posthog.com` for EU, or your self-hosted URL)

### 2. Validate
```bash
./run.sh setup          # checks everything
./run.sh pull --dry-run  # confirms PostHog connectivity
```

### 3. (Optional) Connect Paper.design MCP

Paper.design is **not required** to use this pipeline. If you do want to use it for canvas-based design:

1. Install Paper Desktop from paper.design/downloads.
2. Open Paper Desktop and start your design file.
3. Add Paper as an MCP server:
   ```bash
   claude mcp add paper -- <command from Paper's MCP setup page>
   ```
4. Verify: `claude mcp list` → you should see `paper` listed.

Without Paper, you can still run the full pull → audit → iterate loop using manual screenshots or Playwright auto-capture.

---

## 🔄 Switching to a Different App

This system is completely app-agnostic. To switch it to a new project:
1. **Reset metrics:** Clear all historical pulls from `facts/usage-insights.md` below the `---` line.
2. **Update configurations:**
   - In `CLAUDE.md`, update the `Current app` description and URLs.
   - In `scripts/posthog_pull.py`, edit `APP_CONFIG` (app name and URL) and adjust the HogQL `QUERIES` dictionary to track your new app's custom events.
3. **Rewrite design principles & ICP:**
   - Update `design-principles.md` and `facts/icp.md` to reflect the new app's goals, constraints, and target users.
4. **Run a new baseline audit:** Take screenshots of the new app, create a new baseline directory using `./run.sh audit "baseline"`, and save them there.

---

## ❓ Troubleshooting

| Problem | Fix |
|---------|-----|
| `python3 not found` | Install Python 3.8+ from [python.org](https://python.org/downloads/) |
| `.env file not found` | Run `cp .env.example .env` and fill in credentials |
| `401 Unauthorized` | API key is invalid — create a new one in PostHog → Settings → Personal API keys |
| `404 Not Found` | Project ID is wrong — check PostHog → Settings → Project |
| `Can't reach PostHog` | Check internet connection and `POSTHOG_HOST` in `.env` |
| `Playwright not installed` | `pip install playwright && playwright install chromium` (optional) |
| `run.sh: Permission denied` | `chmod +x run.sh` |

Run `./run.sh setup` anytime to diagnose issues — it checks everything and tells you exactly what to fix.
