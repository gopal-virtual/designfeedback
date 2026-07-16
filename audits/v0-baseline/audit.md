# Design Audit — v0-baseline

**Date:** 2026-07-16
**App:** StatPecker (https://app.statpecker.com)
**PostHog data:** Pull of same date — 19 users/7d, 10 returning/30d

---

## 1. Landing / Welcome

![Welcome page](screenshots/welcome.png)

**What's here:** Hero section with tagline, social proof badge ("1437 joined, 1318 infographics"), product screenshot, features grid, about us bios, pricing section.

**Findings:**
- ✅ Tagline is clear and above-the-fold
- ✅ Social proof badge at top is a good trust signal
- ⚠️ Hero screenshot is too busy — shows 3 overlapping device frames (mobile, desktop editor, theme panel) that are hard to parse at landing-page scale
- ⚠️ Two empty placeholder boxes visible below the hero (likely broken video/image embeds) — bad first impression
- ⚠️ "Continue as afterwardprocur" CTA uses the raw username slug — feels unpolished and confusing for guest visitors
- ❌ Features section uses emoji headers (🛠️, 🎖️) — looks informal for a product page
- ❌ About Us section is very long bios — no one reads this at this length on a landing page
- ❌ Pricing section is below the fold of the fold — only 1 view in PostHog confirms most users never scroll there

---

## 2. Projects Dashboard

![Projects page](screenshots/projects.png)

**What's here:** Table layout with columns (Project Name, Article Name, Embeds, Collaborators, Last Updated). "Previously Opened" card in top right. Create new project button.

**Findings:**
- ✅ Clean table layout, easy to scan
- ✅ "Previously Opened" quick-access card is a good pattern
- ⚠️ Huge empty space below the single project — feels barren for a new user. No empty-state guidance like "Create your first infographic"
- ⚠️ "Article Name" column is empty — unclear what it's for
- ⚠️ Background is a light purple-to-blue gradient — inconsistent with the white welcome page
- ❌ No visual thumbnails for projects — just text rows. Users who make visual content expect visual previews
- ❌ Username "afterwardprocur" shown as collaborator — same raw slug issue

---

## 3. Embeds List

![Embeds list](screenshots/embeds-list.png)

**What's here:** Card-based grid showing embed previews. "Create new embeds" button top right.

**Findings:**
- ✅ Card preview with actual chart thumbnail is great — users can recognize their work
- ✅ Title and timestamp metadata visible
- ⚠️ Same light gradient background — slightly different shade from projects page
- ⚠️ Card title truncates ("Top 5 Countries by Military Sp...") — needs more room or tooltip
- ❌ Massive empty space — only 1 embed, rest of page is void
- ❌ No sorting or filtering options

---

## 4. Embed Editor

![Embed editor](screenshots/editor.png)

**What's here:** Three-panel layout — left sidebar (template picker), center (preview), right panel (Ask AI / Edit data / Share tabs).

**Findings:**
- ✅ Three-panel layout is a solid editor pattern — familiar from design tools
- ✅ AI chat interface on the right is well-placed — conversation history visible
- ✅ Template thumbnails in left sidebar give good visual orientation
- ✅ Live preview in center is the hero — consistent with design principle #1
- ⚠️ Left sidebar template thumbnails are very small — hard to differentiate templates at that scale
- ⚠️ "Switch Template" label at top of sidebar is the only heading — no section for "My templates" vs "Community"
- ⚠️ Breadcrumb nav (Projects / Embeds / Edit) is functional but visually flat
- ❌ Right panel shows AI suggestions ("Ask your question...") but there's no onboarding guidance for first-time users
- ❌ "Apply data" button is easy to miss — low visual weight for a critical action
- ❌ "Crafted with StatPecker" watermark in preview — is this removable for paid users? Not clear

---

## Summary

### What's working
- Core editor layout is solid — three-panel with live preview as hero
- AI query → visual generation flow works
- Card-based embed previews give visual recognition
- Social proof badge on landing page

### What needs improvement
- Empty states across all pages (projects, embeds, new user)
- Landing page hero is too cluttered with overlapping device mockups
- Placeholder/broken content visible on landing page
- Raw username slugs shown to users
- Pricing is buried below fold (1 view confirms this)
- No onboarding flow — users land directly in workspace without context
- Inconsistent background colors across pages (white vs purple gradient)

### Priority actions (data-driven, from PostHog)

| Priority | Issue | Signal |
|----------|-------|--------|
| P0 | Fix broken placeholder content on landing page | `/welcome` is top page (16 views) — first impression is damaged |
| P0 | Empty state for new users on projects dashboard | Most users see an empty table after first login |
| P1 | Surface pricing earlier — sticky header or in-app prompt | Only 1 pricing view despite 19 users — they never see it |
| P1 | Clean up hero section — single clear product screenshot | Current overlapping mockups are confusing at first glance |
| P2 | Add onboarding prompt or example queries in editor | Only 34 `sql_engine_operation` events — low engagement depth |
| P2 | Unify background styling across pages | Visual inconsistency undermines trust |
