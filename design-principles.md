# Design Principles

Last reviewed: 2026-07-16

<!-- APP: StatPecker (https://app.statpecker.com)
     To switch this to another app, replace all content below with
     the new app's design principles. Keep the section headings intact. -->

## Visual

- Principle: "Output-first UI — the generated visual is always the hero, not the controls."
  Rationale: Users judge StatPecker by the quality of what it produces. The editor UI should recede; the chart/infographic should dominate visual hierarchy.

- Principle: "Dark mode as the default canvas, with light output previews."
  Rationale: Dark backgrounds make colorful data visuals pop. The editor already uses dark theme — lean into it as a deliberate brand choice, not just a toggle.

- Principle: "No more than 2 accent colors in any single UI surface."
  Rationale: The generated visuals are already color-rich. The surrounding UI must stay neutral to avoid visual competition.

## Interaction

- Principle: "Query-to-visual in 2 steps or fewer: type → see result."
  Rationale: The core value prop is speed. Every extra click between 'I have a question' and 'I have a visual' erodes the magic.

- Principle: "Editing is optional, never mandatory — the first output should be publishable as-is."
  Rationale: Most users want to grab-and-go. Manual editing (data table, styling) is a power-user path, not the default path.

- Principle: "Progressive disclosure for editor controls — show template picker and basic options first, reveal data table and advanced styling on demand."
  Rationale: The embed editor currently shows everything at once (template types, data table, AI panel). This overwhelms first-time users.

## Content / copy

- Principle: "Write for someone who says 'make me a chart about X' not 'configure a horizontal bar visualization'."
  Rationale: The ICP thinks in terms of questions and stories, not chart types. UI labels and prompts should mirror natural language.

- Principle: "Every empty state is a prompt, not a blank void."
  Rationale: The projects page for new users is empty. An empty state should show example queries or template suggestions to reduce 'what do I do first?' friction.

## Open questions / contested principles

<!-- Track principles that usage data has recently challenged, so the
     Designer can flag friction between stated principles and evidence. -->

- Does the guest-auto-login (no landing page) help or hurt conversion? Users land directly in a workspace — good for activation, but they may not understand the product before using it.
- Is $150 lifetime the right framing? No monthly option means no recurring revenue signal, but it removes friction.
- Should the AI query panel be the default view in the editor, or should users pick a template first?
