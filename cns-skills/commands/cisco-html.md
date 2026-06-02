---
description: Generate Cisco-branded single-file HTML — dashboards, narrative deep-dives, briefings, architecture sketches, interactive walkthroughs, seller tools, portal content for things.cisco.com. Self-contained (all CSS/JS inline), brand palette, expanded abbreviations, confidentiality footer, optional presentation mode.
allowed-tools: Read, Write, Edit
---

You are about to generate or modify a Cisco-branded HTML page. These are self-contained, single-file `.html` documents used for internal portals, data dashboards, educational narratives, and seller-facing tools.

Read the full HTML generation guide before proceeding:

$CNS_SKILLS_PATH/context/ciscohtml.md

After reading, apply all guidelines to the user's request. Key reminders:

- **Single-file, self-contained** — all CSS in `<style>`, all JS in `<script>`, no external dependencies (exception: Chart.js CDN when charts are needed). The file must open in any browser with no build tools.
- **Start from the Quick Start base** (§2) — never build from scratch without the CSS reset, custom properties, and typography stack
- **Pick the right page archetype** (§3): Narrative (scroll storytelling + optional presentation mode), Dashboard (KPIs + data tables + toggles), or Seller Tool (dark theme + account navigation + charts)
- **Brand colors only** — use the approved Cisco palette from `:root` custom properties. Orange and Magenta are restricted to small intentional use, never as backgrounds or text color.
- **Every abbreviation must be expanded on first use** — e.g., "TAM (Total Addressable Market)". In presentation mode, expand per-slide since slides are consumed independently.
- **Confidentiality footer required** — include "Cisco Confidential – Internal Use Only" and the current fiscal year (e.g., FY26) in the page footer
- **Source attribution** — always include data source, generation date, and methodology reference in a subtitle or footer
- **Inline SVG for icons** — no external image dependencies, no emoji in professional content (emoji are acceptable in presentation-mode speaker notes only)
- **Responsive design** — CSS Grid layouts must collapse gracefully at 820px and 560px breakpoints, with `@media print` rules for PDF export
- **Color-meaning consistency** — green = positive/success, red/orange = alert/negative, blue = neutral/informational, throughout the page
- **Component catalog** (§5) — use the documented component patterns (KPI cards, finding cards, horizontal bars, data tables, tab bars, gauges) as building blocks rather than inventing new patterns

When generating presentation mode content, use the full PM specification from §6 — it includes speaker notes, slide index, progressive builds, and keyboard navigation.
