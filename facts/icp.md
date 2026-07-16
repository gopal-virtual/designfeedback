# Ideal Customer Profile (ICP)

Last reviewed: 2026-07-16

<!-- APP: StatPecker (https://app.statpecker.com)
     To switch this to another app, replace all content below with
     the new app's ICP details. Keep the section headings intact. -->

## Who they are

- Role / context: Content creators, bloggers, journalists, and indie founders who need data-driven visuals for their content but don't have data visualization skills or design resources.
- Primary goal when using the product: Turn a data question or CSV into a polished, embeddable infographic or chart — quickly and without technical expertise.
- Technical comfort level: Low-to-medium. Comfortable using web apps and embedding widgets, but not comfortable writing code, using spreadsheet formulas, or tools like D3/Matplotlib.

## What they need from the design specifically

- Must understand what StatPecker does within 10 seconds of landing on the dashboard — no onboarding wall.
- "Ask a query → get a visual" flow must feel instant and magical; any friction here kills the value prop.
- Exported visuals must look credible and professional enough to publish directly — users judge the product by the output quality.
- Embed workflow (copy code, preview, publish) must be dead simple — these users embed into WordPress, Substack, Medium, etc.

## What they explicitly don't need

- Advanced data science features — they don't need pivot tables, statistical tests, or complex transformations.
- Not price-sensitive on the paid tier ($150 lifetime is impulse-buy territory for working professionals) — don't over-index on cost messaging.
- Don't need collaboration features (solo creators, not teams).

## Constraints

- Brand constraints: Friendly, modern, data-credible. The brand identity is "Sreniq" (parent brand). Tone should be approachable but not juvenile — users publish the output professionally.
- Technical constraints: Web app (Next.js), no native mobile app. Must work well on laptop/desktop browsers. Mobile is view-only for embeds.
- Accessibility requirements: Charts and infographics must have alt-text support for embeds. Color choices in generated visuals should be colorblind-safe by default.
