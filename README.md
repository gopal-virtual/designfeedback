# StatPecker Design Feedback Pipeline

A data-driven local design feedback loop connecting **PostHog Analytics**, **Paper.design (via MCP)**, and **Claude Code** to continuously audit and improve the user interface.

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
3. **Design on Canvas:** The agent makes incremental visual updates directly on the Paper.design canvas using real HTML/CSS.
4. **Audit and Capture:** Completed designs are exported as versioned screenshots under `audits/` to track baseline vs. current progress.
5. **Ship and Measure:** Changes are built in the codebase, shipped to production, and new metrics flow back into PostHog.

---

## 📂 Project Structure

```
DesignFeedback/
  run.sh                     ← Runner script to execute the pipeline operations
  CLAUDE.md                  ← Designer rules & versioned audit instructions
  SETUP.md                   ← Comprehensive setup documentation
  design-principles.md       ← Durable design POV (Visuals, Interactions, Copy)
  .env                       ← PostHog API credentials (gitignored)
  facts/
    icp.md                   ← Ideal Customer Profile (ICP) for the target app
    usage-insights.md        ← Append-only PostHog pull output
  scripts/
    posthog_pull.py          ← PostHog data pull script
    audit_capture.py         ← Versioned design audit directory generator
  audits/
    v0-baseline/             ← Original app screenshots & baseline critique
    v1-improved-designs/     ← v1 redesigns of Welcome Hero & Projects page
```

---

## 🚀 Running the Pipeline

A master runner script `run.sh` is provided to run pipeline commands easily.

### 1. Pull Latest PostHog Metrics
Run this command to fetch fresh usage metrics and append them with the current date to `facts/usage-insights.md`:
```bash
./run.sh pull
```

### 2. Capture a New Design Audit Version
Run this command after completing or exporting a set of redesigns on the Paper canvas. This will automatically scaffold a new versioned folder under `audits/` with report templates and screenshot placeholders:
```bash
./run.sh audit "your-redesign-label"
```
*Note: Exported artboard PNGs from Paper.design should be copied into the generated `screenshots/` directory inside the new audit folder.*

---

## ⚙️ Initial Setup

### 1. PostHog Credentials
Create a `.env` file in the root of the project with your PostHog keys (a template is provided in [.env](file:///Users/gopalojha/workspace/DesignFeedback/.env)):
```ini
POSTHOG_API_KEY=phx_your_personal_read_only_key
POSTHOG_PROJECT_ID=your_project_id
POSTHOG_HOST=https://us.posthog.com
```
*Make sure to assign the **Query → Read** permission scope to the PostHog API key.*

### 2. Connect Paper.design MCP
Ensure Paper Desktop is running with your active project. Run the command to register Paper's MCP server to your agent instance (retrieve the exact port/URL from Paper's local MCP setup instructions):
```bash
claude mcp add paper -- <command provided by Paper Desktop>
```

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
