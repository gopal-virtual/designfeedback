# Design Audit — v1-improved-designs

**Date:** 2026-07-16
**App:** StatPecker (https://app.statpecker.com)
**Iteration Goal:** Redesign Welcome page Hero and Projects empty state to solve P0/P1 baseline issues and align with PostHog usage data.

---

## 1. Landing / Welcome Hero Redesign

### Before (v0-baseline)
- The hero featured a cluttered mix of overlapping device mockups (mobile, desktop, theme panel) which was difficult to parse.
- Two broken/empty placeholder boxes sat immediately below the fold.
- "Continue as afterwardprocur" CTA was confusing for anonymous visitors.
- Emojis were used excessively in headings, looking unprofessional.

### After (v1-improved-designs)
![Landing / Welcome Hero Redesign](screenshots/welcome.png)

**Key Improvements:**
- **Social Proof Top Banner:** Replaced the weird top bar with a clean, high-contrast dark banner highlighting: `"✨ Trusted by 1,400+ creators — 1,300+ infographics published"`.
- **Editorial Brand Nav:** A minimalist navbar with a clear, professional logo, typography scale (Inter), and structured navigation paths (`Features`, `Pricing`, `Log in`, and `Get Started Free`).
- **Clean Center-Aligned Typography:** Bold Swiss-inspired display heading (`Smart insights. Stunning visuals.`) paired with a clear, readable subtitle explaining the core value proposition.
- **Centering & Simplified CTAs:** Single primary CTA (`Start Creating — It's Free`) with an inline secondary link (`see pricing — $150 lifetime`) that surfaces the pricing option above the fold (addressing the PostHog signal where pricing page had 0 visibility).
- **Hero Product Showcase:** Replaced overlapping devices with a clean, single browser frame featuring a high-fidelity product mockup (interactive template sidebar, military spending bar chart, and AI chat query panel). This immediately shows visitors exactly how the product functions.

---

## 2. Projects Dashboard Empty State Redesign

### Before (v0-baseline)
- The dashboard was a barren empty table for new users.
- No onboarding flow, instructions, or suggestions for what to do next.
- Confusing "Collaborators" column showing raw slug.

### After (v1-improved-designs)
![Projects Dashboard Empty State Redesign](screenshots/projects.png)

**Key Improvements:**
- **Guided Onboarding Shell:** Replaced the empty table with a welcoming empty-state card centering the primary action.
- **Empty State Illustrative Icon:** Clean chart-themed upload icon signaling action.
- **Instructive Copy:** Clear header (`Create your first project`) and description explaining what a project is and how to start (`AI query or upload a CSV`).
- **One Clear Primary CTA:** Prominent `+ New Project` button to focus the user on the primary action.
- **Interactive Suggestions ("Or try one of these"):** Addresses the "every empty state is a prompt" design principle. Shows four quick-start cards:
  1. *Bar Chart* - "Top 5 countries by GDP in 2025" (AI query hint)
  2. *Timeline* - "Global smartphone adoption 2010–2025" (AI query hint)
  3. *Fact Card* - "Average salary of a software engineer in the US" (AI query hint)
  4. *Upload CSV* - "Drop a CSV and we'll suggest the best chart type" (CSV upload callout)

---

## 3. Other Pages (Unchanged)
- **Embeds List:** Stays as is in v0.
- **Embed Editor:** Stays as is in v0.
- **Pricing:** Teased above the fold in welcome page, but pricing page itself stays as is in v0.

---

## Summary

### What's working
- Both redesigns follow the **editorial** mood system (pure white ground, `#2553E8` cobalt primary, Inter typography).
- Visual clutter is reduced; the value proposition and core product features are shown cleanly.
- The projects page empty state is now productive instead of barren, offering immediate paths to action.

### What's next / Priority actions
1. Instrument PostHog to track clicks on the new quick-start cards on the Projects page.
2. Build the "Upload CSV" wizard flow based on the card trigger.
3. Review the Embed Editor UI to align its theme and typography with the new cobalt-and-white editorial design.
