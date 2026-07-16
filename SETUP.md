# Setup: local design loop (Claude Code + Paper.design + PostHog)

## 1. Folder structure

```
design-system/
  CLAUDE.md                 <- Designer role instructions (auto-read by Claude Code)
  design-principles.md      <- your durable design POV
  facts/
    icp.md                  <- ICP, edited by hand, reviewed occasionally
    usage-insights.md        <- append-only, written by the pull script
  scripts/
    posthog_pull.py
  SETUP.md                  <- this file
```

Everything here is plain text/markdown on your machine. No cloud storage
is required for any of it.

## 2. Fill in the templates

- `design-principles.md` — write your actual principles, replacing the
  bracketed examples.
- `facts/icp.md` — same.
- `facts/usage-insights.md` — leave as-is; the script appends to it.

## 3. Connect Claude Code to Paper.design via MCP

1. Install Paper Desktop from paper.design/downloads.
2. Open Paper Desktop and start (or open) the design file you want the
   agent to work in.
3. From your `design-system/` folder, add Paper as an MCP server to
   Claude Code:

   ```
   claude mcp add paper -- <command Paper's docs give you for their MCP server>
   ```

   (Paper's docs give you the exact command/URL for their local MCP
   server — it changes as they ship updates, so pull it from
   paper.design's own MCP setup page rather than hardcoding it here.)

4. Verify the connection:

   ```
   claude mcp list
   ```

   You should see `paper` listed as connected.

## 4. Set up the PostHog pull

1. In PostHog: Settings -> Personal API keys -> create one scoped to
   read access on your project.
2. Find your Project ID (Settings -> Project -> Project ID).
3. Export the three env vars (put these in your shell profile, not in
   any file that gets committed anywhere):

   ```
   export POSTHOG_API_KEY="phx_..."
   export POSTHOG_PROJECT_ID="12345"
   export POSTHOG_HOST="https://us.posthog.com"
   ```

4. Edit `scripts/posthog_pull.py` — the `QUERIES` dict — to reflect the
   actual metrics that matter for your design decisions (funnel
   completion, feature usage, drop-off points, etc.). The two included
   queries are placeholders.

5. Run it:

   ```
   python3 scripts/posthog_pull.py
   ```

   Check `facts/usage-insights.md` — a new dated section should be
   appended at the bottom.

6. (Optional) Schedule it, e.g. weekly via cron:

   ```
   0 9 * * 1 cd /path/to/design-system && POSTHOG_API_KEY=... POSTHOG_PROJECT_ID=... python3 scripts/posthog_pull.py
   ```

## 5. Run a design session

From the `design-system/` folder:

```
claude
```

Then just ask for what you need, e.g.:

> Design a signup flow for [feature]. Check the current facts first.

Because `CLAUDE.md` is in the folder, Claude Code will automatically
read your design principles and facts before responding, and will use
the Paper MCP tools to build the actual design on the canvas rather
than just describing it.

## 6. Iterating after a new pull

After running `posthog_pull.py`, just say:

> Usage data updated — review it and tell me what should change about
> [the last design].

This closes the loop: new facts in, updated design out.

## 7. Switching to a different app

This workflow is app-agnostic. To point it at a different product:

1. **`CLAUDE.md`** — update the "Current app" section with the new app's
   name, URL, and key surfaces.
2. **`facts/icp.md`** — rewrite with the new app's ICP. Keep the section
   headings intact.
3. **`design-principles.md`** — rewrite with principles relevant to the
   new app. Keep the section headings intact.
4. **`facts/usage-insights.md`** — clear everything below the `---` line.
   Old app's data isn't useful for the new one.
5. **`scripts/posthog_pull.py`** — update `APP_CONFIG` and `QUERIES` to
   match the new app's PostHog project and the metrics that matter for
   its design decisions.
6. Update your PostHog env vars if the new app uses a different project:

   ```
   export POSTHOG_API_KEY="phx_..."
   export POSTHOG_PROJECT_ID="new_project_id"
   ```

That's it — the loop structure stays the same regardless of the app.
