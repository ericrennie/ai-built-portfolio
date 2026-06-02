---
description: Generate, modify, or convert content into Cisco-branded PowerPoint using python-pptx — builds decks from meeting transcripts, daily logs, HTML briefings, or scratch. Official Cisco template, CiscoSansTT fonts, approved color palette, layout catalog, FY-aligned footer.
allowed-tools: Read, Write, Edit, Bash(python3:*)
---

You are about to generate or modify a Cisco-branded PowerPoint presentation using python-pptx.

Read the full brand and presentation guide before proceeding:

$CNS_SKILLS_PATH/context/ciscobrand.md

After reading, apply all guidelines to the user's request. Key reminders:

- **Always start from the official Cisco template** — never `Presentation()` from scratch
- **Font**: CiscoSansTT exclusively (ExtraLight for titles, Light for body, Medium for subheadings)
- **Colors**: only use the approved brand palette. Magenta and Orange are restricted to small, intentional use only — never as text, backgrounds, or standalone accents
- **Slide dimensions**: 16:9, 13.33" x 7.50"
- **Layout selection**: use the Layout Catalog (§6) to pick the right layout by scenario. Default workhorse is `Title, 1 Column with Bullets` (Layout 19). For tables and charts, use `Blank` (Layout 43) with manual placement.
- **Tables**: Midnight Blue header row, alternating white/light gray data rows, CiscoSansTT fonts, explicit column widths
- **Minimum font size**: 14pt for projected slides, 10pt absolute minimum for fine print
- **Footer**: use current Cisco fiscal year (e.g., "FY26")
- **Content**: titles should mention Cisco technology first, max 100 characters, sentence case

**Template selection:** every Cisco-branded deck starts from an official template file — never `Presentation()` from scratch. If `$CISCO_PPT_TEMPLATE` is set in the environment, use that file. Otherwise ask the user to supply a path (Security BU decks typically use the Cisco Security PPT Booster Pack; non-security decks use the current Cisco corporate template). Once the user provides a path, offer to add it to their shell profile as `export CISCO_PPT_TEMPLATE="..."` so future sessions pick it up automatically.
