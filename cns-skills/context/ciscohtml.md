# Cisco Brand HTML Generation Guide

This file is the single reference an AI agent needs to generate on-brand, self-contained Cisco HTML pages. Read this file instead of asking the user for brand specs each time.

**Last updated:** 2026-04-28

---

## 1. Brand Color System

All pages must use CSS custom properties for colors. Never hardcode hex values in component styles — reference the variables.

### Light Theme (default — dashboards, narrative pages)

```css
:root {
  /* Primary brand */
  --midnight:    #0D274D;
  --midnight2:   #071428;
  --hero-sky:    #00BCEB;
  --medium-blue: #0051AF;
  --accent-green:#74BF4B;
  --accent-red:  #E3241B;
  --orange:      #FBAB18;  /* RESTRICTED — small intentional use only */
  --magenta:     #D4007A;  /* RESTRICTED — small intentional use only */

  /* Surfaces and text */
  --bg:          #F4F6F8;
  --card:        #FFFFFF;
  --text:        #1B2A3D;
  --muted:       #6B7F94;
  --border:      #DDE3EA;
  --shadow:      0 2px 8px rgba(0,0,0,0.08), 0 8px 24px rgba(0,0,0,0.05);
  --radius:      12px;
}
```

### Dark Theme (seller-facing tools, presentation mode)

```css
:root {
  --midnight:    #0D274D;
  --midnight2:   #071428;
  --hero-sky:    #00BCEB;
  --medium-blue: #0051AF;
  --accent-green:#74BF4B;
  --accent-red:  #E3241B;
  --orange:      #FBAB18;
  --magenta:     #D4007A;

  --bg:          #0D274D;
  --card:        #00306A;
  --alt:         #071B36;
  --text:        #FFFFFF;
  --muted:       #8AA5C2;
  --border:      #1A3A5C;
  --shadow:      0 2px 8px rgba(0,0,0,0.3);
  --radius:      12px;
}
```

### Color Restrictions

Orange and Magenta must **never** be used as:
- Text color
- Background fills
- Standalone accents appearing solely with white or Midnight Blue

They are for **small, intentional use only** — within gradients, small icons, chart series where other colors are already present, or warning badges.

### Color-Meaning Convention

Use color consistently to convey meaning throughout every page:

| Color | Meaning | Use for |
|---|---|---|
| `--accent-green` | Positive / success / growth | Completed, refreshed, renewed, on-track |
| `--accent-red` | Negative / alert / decline | Lost, at-risk, overdue, out-of-compliance |
| `--orange` | Warning / caution | Grace period, partial, needs-attention (restricted use) |
| `--hero-sky` | Neutral / informational / primary | Links, highlights, primary accent, KPI values |
| `--medium-blue` | Secondary / category | Chart series, secondary accent, tier labels |
| `--midnight` | Authority / structure | Headers, dark backgrounds, table headers |

---

## 2. Quick Start Base

Every Cisco HTML page must begin with this foundation. Copy and extend — never start from an empty `<html>`.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Page Title | Cisco Topic Area</title>
<style>
:root {
  --midnight:    #0D274D;
  --midnight2:   #071428;
  --hero-sky:    #00BCEB;
  --medium-blue: #0051AF;
  --accent-green:#74BF4B;
  --accent-red:  #E3241B;
  --orange:      #FBAB18;
  --bg:          #F4F6F8;
  --card:        #FFFFFF;
  --text:        #1B2A3D;
  --muted:       #6B7F94;
  --border:      #DDE3EA;
  --shadow:      0 2px 8px rgba(0,0,0,0.08), 0 8px 24px rgba(0,0,0,0.05);
  --radius:      12px;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html { scroll-behavior: smooth; }

body {
  font-family: 'CiscoSansTT', -apple-system, BlinkMacSystemFont,
               'Segoe UI', Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  font-size: 15px;
  line-height: 1.6;
}
</style>
</head>
<body>

<!-- Page content here -->

<footer style="text-align:center;color:var(--muted);font-size:11px;padding:20px;border-top:1px solid var(--border);margin-top:20px;">
  &copy; 2026 Cisco and/or its affiliates. All rights reserved. &nbsp;|&nbsp;
  Cisco Confidential &ndash; Internal Use Only &nbsp;|&nbsp; FY26
</footer>

</body>
</html>
```

### Typography Stack

| Role | CSS | Weight | Notes |
|---|---|---|---|
| Page title / hero | `font-size: 2rem; font-weight: 300;` | Light | Use `<strong>` within for emphasis on key word |
| Section label | `font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em;` | Bold | Color: `--hero-sky` |
| Section title | `font-size: 2rem; font-weight: 300; color: var(--midnight);` | Light | Bold key words with `<strong>` |
| Section intro | `font-size: 1.05rem; color: var(--muted); max-width: 680px;` | Regular | Brief paragraph under section title |
| Body text | `font-size: 0.85rem; line-height: 1.6;` | Regular | Standard content |
| Card title | `font-size: 0.9rem; font-weight: 700;` | Bold | |
| Card body | `font-size: 0.82rem; color: var(--muted); line-height: 1.5;` | Regular | |
| KPI value | `font-size: 28px; font-weight: 700; color: var(--hero-sky);` | Bold | Large metric numbers |
| KPI label | `font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px;` | Regular | |
| Table header | `font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.3px;` | Semibold | |
| Table data | `font-size: 13px;` | Regular | `font-variant-numeric: tabular-nums` for number columns |
| Fine print / footer | `font-size: 0.75rem; color: var(--muted);` | Regular | Source attributions, methodology notes |
| Badge | `font-size: 9px; font-weight: 700; padding: 1px 6px; border-radius: 3px;` | Bold | Status indicators |

### Number Formatting

- Always format large numbers: `$1.4B` not `1400000000`, `$139.3M` not `139300000`
- Use `font-variant-numeric: tabular-nums` on all numeric table columns for alignment
- Right-align numeric columns, left-align text columns
- Use consistent decimal precision within a column

---

## 3. Page Archetypes

Choose the right archetype based on the audience and purpose. Each archetype has distinct layout, theme, and interaction patterns.

### Archetype A: Narrative / Educational

**When:** Explaining a concept, proposal, or initiative to a mixed audience. Storytelling structure.

**Characteristics:**
- Light theme (white/gray background)
- Scroll-based sections with reveal animations
- Problem → Solution → How It Works → Details → Comparison → Summary flow
- `<hr class="section-divider">` between major sections
- Section label + section title + section intro pattern for each block
- Optional presentation mode (§6) with "Present" button in header
- Each section has `max-width: 1100px; margin: 0 auto; padding: 72px 32px;`
- Full-bleed colored backgrounds on alternating sections for visual rhythm

**Header pattern:**
```html
<header style="background:linear-gradient(135deg,var(--midnight) 0%,var(--midnight2) 100%);color:white;padding:0 32px;height:64px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:100;box-shadow:0 2px 12px rgba(0,0,0,0.3);">
  <div style="display:flex;align-items:center;gap:16px;">
    <span style="background:var(--hero-sky);color:var(--midnight);font-size:0.7rem;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;padding:4px 10px;border-radius:4px;">Cisco</span>
    <span style="font-size:1.05rem;font-weight:600;opacity:0.95;">Page Title</span>
  </div>
  <div style="font-size:0.75rem;opacity:0.55;text-align:right;line-height:1.4;">
    Topic Area<br>Cisco Confidential &middot; FY26
  </div>
</header>
```

**Section pattern:**
```html
<section style="padding:72px 32px;max-width:1100px;margin:0 auto;">
  <p class="section-label">LABEL TEXT</p>
  <h2 class="section-title">Title with <strong>emphasis</strong></h2>
  <p class="section-intro">One to two sentences of context.</p>
  <!-- Section content -->
</section>
```

### Archetype B: Analytical Dashboard

**When:** Presenting data analysis, metrics, and findings to leadership or analysts.

**Characteristics:**
- Light theme
- Header with gradient background, subtitle showing data source and generation timestamp
- KPI row at top with 4-6 headline metrics
- Toggle controls for different views (strategy, segment, time period)
- Findings cards in 2-column grid
- Data tables with sorting, horizontal bar visualizations
- Assumptions/methodology section at bottom
- Jump-nav links to sections

**Header pattern:**
```html
<div style="background:linear-gradient(135deg,#049fd9 0%,#00bceb 100%);color:white;padding:30px 40px;border-radius:12px;margin-bottom:24px;display:flex;justify-content:space-between;align-items:flex-start;">
  <div>
    <h1 style="font-size:24px;margin-bottom:8px;">Dashboard Title</h1>
    <div style="opacity:0.85;font-size:14px;">Generated YYYY-MM-DD HH:MM | Data source | Key parameters</div>
  </div>
  <div><!-- Toggle controls here --></div>
</div>
```

**Toggle pattern:**
```css
.toggle { display: flex; gap: 2px; background: rgba(255,255,255,0.2); border-radius: 6px; padding: 2px; }
.toggle-btn { border: none; background: transparent; padding: 5px 14px; border-radius: 4px;
              font-size: 12px; font-weight: 600; color: rgba(255,255,255,0.7); cursor: pointer; }
.toggle-btn.active { background: white; color: #049fd9; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
```

### Archetype C: Seller-Facing Tool

**When:** Interactive tool for account teams — account profiles, customer data, deal exploration.

**Characteristics:**
- Dark theme (`--bg: #0D274D`)
- Compact layout — dense information, small fonts
- Account selector with prev/next navigation
- KPI cards row for per-account metrics
- Two-column panel layout (left: install base / technical, right: commercial / opportunity)
- Chart.js for visualizations (bar charts, pie charts)
- Sortable data tables for roll-up views
- Tab bar for switching between account detail and summary views
- Data injected as `const DATA = [...]` in a `<script>` block

**Account navigation pattern:**
```html
<div class="controls">
  <label>Account:</label>
  <button class="nav-btn" onclick="navAccount(-1)">&#8592;</button>
  <select id="acct-select" onchange="renderAccount(this.value)"></select>
  <button class="nav-btn" onclick="navAccount(1)">&#8594;</button>
  <span id="acct-meta"></span>
</div>
```

---

## 4. Content Rules

### Abbreviation Expansion

**Every abbreviation and acronym must be expanded on first use.** The audience spans sellers, leaders, partners, and engineers with varying domain knowledge.

Format: `Full Name (ABBREV)` on first occurrence, then `ABBREV` thereafter.

Examples:
- "Total Addressable Market (TAM)" → then "TAM"
- "Last Date of Support (LDoS)" → then "LDoS"
- "Firewall Management Center (FMC)" → then "FMC"
- "Intrusion Prevention System / Intrusion Detection System (IPS/IDS)" → then "IPS/IDS"
- "Advanced Malware Protection (AMP)" → then "AMP"
- "Software as a Value (SAV)" → then "SAV"

**In presentation mode:** Expand abbreviations per-slide, not per-page. Each slide may be viewed independently (via the slide index), so readers should never encounter an unexplained abbreviation on any single slide.

**In dashboards:** Include an abbreviation glossary in the methodology/assumptions section at the bottom of the page if the page uses more than 5 abbreviations.

### Confidentiality and Attribution

Every page must include in the footer:
1. `© 2026 Cisco and/or its affiliates. All rights reserved.`
2. `Cisco Confidential – Internal Use Only`
3. Current fiscal year (e.g., `FY26`)
4. Data source and generation date (for data-driven pages)
5. Methodology reference (link to playbook, GitHub, or inline description)
6. Builder credit (optional): `Built by [Name] using Claude Code`

### Data Security

- Never embed customer-identifiable data (account names, IDs, AE names) in files that will be committed to public or broadly-shared repositories
- For seller-facing tools, inject data as a JS constant at the bottom of the file — this allows the HTML template to be committed while the data payload is generated separately
- Include `Cisco Confidential – Internal Use Only` prominently when customer data is present

---

## 5. Component Catalog

Use these proven patterns as building blocks. All CSS classes should be defined in the page's `<style>` block.

### 5.1 KPI Card Row

```html
<div class="kpi-row">
  <div class="kpi">
    <div class="kpi-value">$1.53B</div>
    <div class="kpi-label">Total Addressable Market (TAM)</div>
  </div>
  <div class="kpi">
    <div class="kpi-value" style="color:var(--accent-green);">68.6%</div>
    <div class="kpi-label">Software Renewal Rate</div>
  </div>
  <!-- More KPIs -->
</div>
```

```css
.kpi-row { display: flex; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }
.kpi { background: var(--card); border-radius: 10px; padding: 20px 24px; flex: 1; min-width: 180px;
       box-shadow: var(--shadow); }
.kpi-value { font-size: 28px; font-weight: 700; color: var(--hero-sky); }
.kpi-label { font-size: 12px; color: var(--muted); text-transform: uppercase;
             letter-spacing: 0.5px; margin-top: 4px; }
```

### 5.2 Finding Card

Cards with a left-border accent color indicating sentiment.

```html
<div class="findings-grid">
  <div class="finding-card alert">
    <h3>Urgent Headline</h3>
    <p>Brief explanation with <strong>key stat bolded</strong>.</p>
    <div class="stat">$718.1M</div>
  </div>
  <div class="finding-card success">
    <h3>Positive Headline</h3>
    <p>Brief explanation.</p>
  </div>
</div>
```

```css
.findings-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.finding-card { background: #f8f9fa; border-radius: 8px; padding: 20px; border-left: 4px solid var(--hero-sky); }
.finding-card.alert { border-left-color: var(--accent-red); }
.finding-card.success { border-left-color: var(--accent-green); }
.finding-card.info { border-left-color: var(--medium-blue); }
.finding-card h3 { font-size: 14px; color: var(--text); margin-bottom: 12px; }
.finding-card p { font-size: 13px; color: var(--muted); line-height: 1.5; margin-bottom: 8px; }
.finding-card .stat { font-size: 22px; font-weight: 700; color: var(--hero-sky); }
.finding-card.alert .stat { color: var(--accent-red); }
.finding-card.success .stat { color: var(--accent-green); }
```

### 5.3 Horizontal Bar Chart

For composition and progress visualizations without Chart.js.

```html
<div class="horiz-bar-row">
  <div class="horiz-bar-label">FY2026</div>
  <div class="horiz-bar-track">
    <div class="horiz-bar-fill" style="width:65%;background:var(--accent-green);">$102M</div>
  </div>
  <div class="horiz-bar-value">$157M total</div>
</div>
```

```css
.horiz-bar-row { display: flex; align-items: center; margin: 6px 0; font-size: 12px; }
.horiz-bar-label { width: 90px; font-weight: 500; color: var(--text); flex-shrink: 0; }
.horiz-bar-track { flex: 1; height: 22px; background: #f1f2f6; border-radius: 4px;
                   overflow: hidden; margin: 0 10px; }
.horiz-bar-fill { height: 100%; border-radius: 4px; display: flex; align-items: center;
                  padding-left: 8px; font-size: 11px; font-weight: 600; color: white; }
.horiz-bar-value { font-size: 12px; color: var(--muted); min-width: 80px; text-align: right; }
```

### 5.4 Stacked Composition Bar

For showing proportions within a total (e.g., refresh vs remaining vs growth).

```html
<div class="viz-bar-container">
  <div class="viz-bar">
    <div style="width:10%;background:var(--accent-green);">10%</div>
    <div style="width:50%;background:var(--border);color:var(--muted);">50%</div>
    <div style="width:40%;background:#55efc4;">40%</div>
  </div>
  <div class="viz-legend">
    <span class="leg-captured">Captured</span>
    <span class="leg-remaining">Remaining</span>
    <span class="leg-growth">Growth</span>
  </div>
</div>
```

```css
.viz-bar { display: flex; height: 28px; border-radius: 6px; overflow: hidden;
           font-size: 11px; font-weight: 600; line-height: 28px; }
.viz-bar > div { display: flex; align-items: center; justify-content: center; color: white;
                 min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; padding: 0 6px; }
.viz-legend { display: flex; gap: 16px; font-size: 11px; color: var(--muted); margin-top: 6px; flex-wrap: wrap; }
.viz-legend span::before { content: ''; display: inline-block; width: 10px; height: 10px;
                            border-radius: 2px; margin-right: 4px; vertical-align: middle; }
```

### 5.5 Data Table with Sorting

```html
<div class="section">
  <h2>Section Title</h2>
  <table class="data-table">
    <thead>
      <tr>
        <th onclick="sortTable(0)">Name <span class="sort-arrow">&#9650;</span></th>
        <th onclick="sortTable(1)">Value <span class="sort-arrow">&#9650;</span></th>
      </tr>
    </thead>
    <tbody id="table-body"></tbody>
  </table>
</div>
```

```css
.section { background: var(--card); border-radius: 10px; padding: 24px; margin-bottom: 20px;
           box-shadow: var(--shadow); overflow-x: auto; }
.section h2 { font-size: 16px; color: var(--text); margin-bottom: 16px; padding-bottom: 8px;
              border-bottom: 2px solid var(--hero-sky); }

table.data-table { width: 100%; border-collapse: collapse; font-size: 13px; white-space: nowrap; }
table.data-table th { background: #f8f9fa; padding: 10px 12px; text-align: right; font-weight: 600;
                      border-bottom: 2px solid var(--border); color: var(--muted); font-size: 11px;
                      text-transform: uppercase; letter-spacing: 0.3px; cursor: pointer; user-select: none; }
table.data-table td { padding: 8px 12px; border-bottom: 1px solid #f1f2f6; }
table.data-table td.label { text-align: left; font-weight: 500; }
table.data-table td.num { text-align: right; font-variant-numeric: tabular-nums; }
table.data-table tr:hover { background: #f8f9fa; }
table.data-table tr.totals { background: #f0f3f7; border-top: 2px solid var(--border); font-weight: 700; }
```

**Sort function:**
```javascript
function sortTable(colIdx) {
  const table = document.querySelector('.data-table');
  const tbody = table.querySelector('tbody');
  const rows = Array.from(tbody.rows);
  const th = table.querySelectorAll('th')[colIdx];
  const asc = !th.classList.contains('sorted-asc');

  table.querySelectorAll('th').forEach(h => h.classList.remove('sorted-asc', 'sorted-desc'));
  th.classList.add(asc ? 'sorted-asc' : 'sorted-desc');

  rows.sort((a, b) => {
    let va = a.cells[colIdx].textContent.trim();
    let vb = b.cells[colIdx].textContent.trim();
    const na = parseFloat(va.replace(/[$,%BMK]/g, ''));
    const nb = parseFloat(vb.replace(/[$,%BMK]/g, ''));
    if (!isNaN(na) && !isNaN(nb)) return asc ? na - nb : nb - na;
    return asc ? va.localeCompare(vb) : vb.localeCompare(va);
  });
  rows.forEach(r => tbody.appendChild(r));
}
```

### 5.6 Tab Bar

```html
<div class="tab-bar">
  <div class="tab active" onclick="switchTab('overview', this)">Overview</div>
  <div class="tab" onclick="switchTab('detail', this)">Detail</div>
  <div class="tab" onclick="switchTab('methodology', this)">Methodology</div>
</div>
<div id="tab-overview" class="tab-content active"><!-- content --></div>
<div id="tab-detail" class="tab-content"><!-- content --></div>
<div id="tab-methodology" class="tab-content"><!-- content --></div>
```

```css
.tab-bar { display: flex; gap: 0; border-bottom: 2px solid var(--border); padding: 0 24px; }
.tab { padding: 10px 18px; cursor: pointer; font-size: 13px; color: var(--muted);
       border-bottom: 2px solid transparent; margin-bottom: -2px; }
.tab.active { color: var(--hero-sky); border-bottom-color: var(--hero-sky); }
.tab-content { display: none; }
.tab-content.active { display: block; }
```

```javascript
function switchTab(name, el) {
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  el.classList.add('active');
}
```

### 5.7 Pain / Feature Card (with icon)

```html
<div class="card-stack">
  <div class="icon-card">
    <div class="icon-card-icon red">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#E3241B" stroke-width="2">
        <!-- SVG path -->
      </svg>
    </div>
    <div>
      <h4>Card Title</h4>
      <p>Card description text.</p>
    </div>
  </div>
</div>
```

```css
.card-stack { display: flex; flex-direction: column; gap: 16px; }
.icon-card { background: var(--card); border-radius: var(--radius); padding: 20px 22px;
             box-shadow: var(--shadow); display: flex; gap: 16px; align-items: flex-start; }
.icon-card-icon { width: 40px; height: 40px; border-radius: 10px; display: flex;
                  align-items: center; justify-content: center; flex-shrink: 0; }
.icon-card-icon.red { background: #FDECEA; }
.icon-card-icon.orange { background: #FFF3E0; }
.icon-card-icon.blue { background: #E8F4FD; }
.icon-card-icon.green { background: #EDF7E4; }
.icon-card h4 { font-size: 0.9rem; font-weight: 700; color: var(--text); margin-bottom: 3px; }
.icon-card p { font-size: 0.82rem; color: var(--muted); line-height: 1.5; }
```

### 5.8 Stat Box (dark)

```html
<div class="stat-row">
  <div class="stat-box">
    <div class="stat-num">90%+</div>
    <div class="stat-label">PID Reduction</div>
  </div>
  <div class="stat-box">
    <div class="stat-num" style="color:var(--accent-green);">2</div>
    <div class="stat-label">Simplified Tiers</div>
  </div>
</div>
```

```css
.stat-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.stat-box { background: var(--midnight); color: white; border-radius: var(--radius);
            padding: 20px 22px; text-align: center; }
.stat-num { font-size: 2.2rem; font-weight: 700; color: var(--hero-sky); line-height: 1; margin-bottom: 6px; }
.stat-label { font-size: 0.75rem; color: rgba(255,255,255,0.65); line-height: 1.4; }
```

### 5.9 Pool / Gauge Visualization

For capacity, utilization, and allocation displays.

```css
.gauge-outer { width: 64px; height: 140px; background: rgba(255,255,255,0.08);
               border-radius: 8px; overflow: hidden; position: relative; margin: 0 auto 10px; }
.gauge-fill { position: absolute; bottom: 0; left: 0; width: 100%; border-radius: 0 0 8px 8px;
              transition: height 1s cubic-bezier(0.4, 0, 0.2, 1); }
.gauge-fill.blue { background: linear-gradient(180deg, #3A8FD9 0%, var(--medium-blue) 100%); }
.gauge-fill.green { background: linear-gradient(180deg, #96D665 0%, var(--accent-green) 100%); }
.gauge-fill.danger { background: linear-gradient(180deg, #F97070 0%, var(--accent-red) 100%); }
```

### 5.10 Before/After Comparison Table

```css
.compare-table { width: 100%; border-collapse: collapse; border-radius: var(--radius);
                 overflow: hidden; box-shadow: var(--shadow); }
.compare-table th, .compare-table td { padding: 15px 20px; font-size: 0.88rem; text-align: left;
                                        border-bottom: 1px solid var(--border); }
.compare-table thead th:first-child { background: var(--midnight); color: white; width: 28%; }
.compare-table thead th.before { background: #FFF3F3; color: var(--accent-red); text-align: center; }
.compare-table thead th.after { background: #F0FAE8; color: #2E6B00; text-align: center; }
.compare-table tbody td:first-child { font-weight: 600; color: var(--midnight); background: #F9FAFB; }
.compare-table tbody td.before { background: #FFFBFB; text-align: center; color: var(--muted); }
.compare-table tbody td.after { background: #FBFFF7; text-align: center; color: #2E6B00; font-weight: 600; }
```

---

## 6. Presentation Mode

Presentation mode transforms a narrative page into a full-screen slide deck. Include it only on Narrative/Educational pages (Archetype A) where the content will be presented live.

### 6.1 When to Include

- The page will be used in meetings or walkthroughs
- The content has a natural section-by-section flow
- The user requests a "Present" button or "presentation mode"

Do NOT include presentation mode on dashboards or seller tools — those are consumed interactively, not presented.

### 6.2 Structure

The presentation mode lives in a `<div id="pm-shell">` appended after the main page content. It is invisible until activated.

**Required elements:**
- `#pm-shell` — full-screen overlay container
- `#pm-hud` — bottom navigation bar (slide counter, progress, buttons)
- `#pm-stage` — contains all `.pm-slide` elements
- `#pm-notes` — speaker notes panel (slide-up from bottom)
- `#pm-index` — slide thumbnail grid overlay

**Each slide:**
```html
<div class="pm-slide" data-slide="0" data-builds="3"
     data-notes="Speaker notes for this slide. Expand all abbreviations here too.">
  <div class="pm-label">Section Label</div>
  <div class="pm-title">Slide Title with <strong>Emphasis</strong></div>
  <div class="pm-subtitle">Supporting context sentence.</div>
  <!-- Slide content -->
  <div class="pm-card pm-build" data-build="1"><!-- Revealed on first click --></div>
  <div class="pm-card pm-build" data-build="2"><!-- Revealed on second click --></div>
  <div class="pm-card pm-build" data-build="3"><!-- Revealed on third click --></div>
</div>
```

- `data-slide`: zero-indexed slide number
- `data-builds`: number of progressive reveals on this slide (0 = none)
- `data-notes`: speaker notes text (plain text, no HTML)
- `.pm-build[data-build="N"]`: elements that appear progressively. Clicking "Next" reveals build N before advancing to the next slide.

### 6.3 Header Button

Add a "Present" button to the page header:

```html
<button id="pm-btn" onclick="PM.enter()"
  style="background:var(--hero-sky);color:var(--midnight);border:none;border-radius:6px;
         padding:8px 16px;font-size:0.82rem;font-weight:700;cursor:pointer;letter-spacing:0.04em;
         display:flex;align-items:center;gap:7px;flex-shrink:0;">
  <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
    <polygon points="5 3 19 12 5 21 5 3"/>
  </svg>Present
</button>
```

### 6.4 Core CSS

```css
/* Shell */
#pm-shell { display:none; position:fixed; inset:0; z-index:9999;
            background:linear-gradient(160deg,#040E1A 0%,#0D274D 50%,#071428 100%); }
#pm-shell.pm-active { display:flex; flex-direction:column; }

/* Stage */
#pm-stage { flex:1; position:relative; overflow:hidden; }
.pm-slide { position:absolute; inset:0; display:flex; flex-direction:column;
            align-items:center; justify-content:center; padding:60px 80px;
            opacity:0; pointer-events:none; transition:opacity 0.5s, transform 0.5s; }
.pm-slide.pm-active { opacity:1; pointer-events:auto; }
.pm-slide.pm-exit-left { transform:translateX(-60px); opacity:0; }
.pm-slide.pm-exit-right { transform:translateX(60px); opacity:0; }

/* Typography */
.pm-label { font-size:0.72rem; text-transform:uppercase; letter-spacing:0.12em;
            color:var(--hero-sky); margin-bottom:12px; font-weight:700; }
.pm-title { font-size:2.6rem; font-weight:300; color:white; margin-bottom:14px;
            text-align:center; line-height:1.2; }
.pm-title strong { font-weight:700; }
.pm-subtitle { font-size:1rem; color:rgba(255,255,255,0.55); text-align:center;
               max-width:700px; line-height:1.6; }

/* Progressive builds */
.pm-build { opacity:0; transform:translateY(16px); transition:opacity 0.5s, transform 0.5s; }
.pm-build.pm-shown { opacity:1; transform:none; }

/* HUD */
#pm-hud { display:flex; align-items:center; gap:14px; padding:10px 20px;
          background:rgba(0,0,0,0.5); backdrop-filter:blur(8px);
          border-top:1px solid rgba(255,255,255,0.08); }
#pm-slide-counter { font-size:0.8rem; color:rgba(255,255,255,0.5); min-width:60px; }
#pm-progress-bar { flex:1; height:3px; background:rgba(255,255,255,0.1); border-radius:2px; }
#pm-progress-fill { height:100%; background:var(--hero-sky); border-radius:2px;
                    transition:width 0.4s; }
.pm-hud-btn { background:rgba(255,255,255,0.08); border:1px solid rgba(255,255,255,0.15);
              color:rgba(255,255,255,0.7); border-radius:5px; padding:6px 14px;
              font-size:0.8rem; cursor:pointer; }
.pm-hud-btn:hover, .pm-hud-btn.active { background:rgba(255,255,255,0.18); color:white; }
#pm-exit-btn { background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.12);
               color:rgba(255,255,255,0.5); border-radius:5px; padding:6px 12px;
               font-size:0.8rem; cursor:pointer; }

/* Speaker notes */
#pm-notes { position:absolute; bottom:0; left:0; right:0;
            background:rgba(0,0,0,0.88); backdrop-filter:blur(8px);
            border-top:1px solid rgba(255,255,255,0.1); padding:16px 28px;
            transform:translateY(100%); transition:transform 0.35s ease; }
#pm-notes.pm-notes-open { transform:none; }
#pm-notes-label { font-size:0.65rem; text-transform:uppercase; letter-spacing:0.1em;
                  color:rgba(255,255,255,0.35); margin-bottom:6px; }
#pm-notes-text { font-size:0.88rem; color:rgba(255,255,255,0.75); line-height:1.6; max-width:900px; }

/* Slide index grid */
#pm-index { display:none; position:absolute; inset:0; background:rgba(0,12,24,0.97);
            overflow-y:auto; padding:40px; z-index:10; }
#pm-index.pm-index-open { display:block; }
#pm-index-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr)); gap:16px; }
.pm-thumb { background:rgba(255,255,255,0.05); border:2px solid rgba(255,255,255,0.1);
            border-radius:8px; padding:16px; cursor:pointer; transition:all 0.2s; }
.pm-thumb:hover { border-color:var(--hero-sky); background:rgba(0,188,235,0.08); }
.pm-thumb.pm-thumb-active { border-color:var(--hero-sky); }
.pm-thumb-num { font-size:0.65rem; color:rgba(255,255,255,0.35); margin-bottom:6px; }
.pm-thumb-title { font-size:0.82rem; font-weight:600; color:rgba(255,255,255,0.8); }
```

### 6.5 Core JavaScript

```javascript
(function(){
  var SLIDES = Array.from(document.querySelectorAll('.pm-slide'));
  var TOTAL = SLIDES.length;
  var cur = 0, notesOpen = false, indexOpen = false;

  // Define slide titles and subtitles for the index grid
  var TITLES = [/* Array of slide titles */];
  var SUBS = [/* Array of slide subtitles */];

  function buildIndex(){
    var grid = document.getElementById('pm-index-grid');
    grid.innerHTML = '';
    SLIDES.forEach(function(s, i){
      var d = document.createElement('div');
      d.className = 'pm-thumb' + (i === cur ? ' pm-thumb-active' : '');
      d.innerHTML = '<div class="pm-thumb-num">' + String(i+1).padStart(2,'0') +
        '</div><div class="pm-thumb-title">' + TITLES[i] +
        '</div><div class="pm-thumb-sub">' + (SUBS[i]||'') + '</div>';
      d.onclick = function(){ PM.goTo(i); PM.toggleIndex(); };
      grid.appendChild(d);
    });
  }

  function showSlide(idx, dir){
    var prev = SLIDES[cur];
    if(prev){
      prev.classList.remove('pm-active');
      prev.classList.add(dir >= 0 ? 'pm-exit-left' : 'pm-exit-right');
      setTimeout(function(){ prev.classList.remove('pm-exit-left','pm-exit-right'); }, 500);
    }
    cur = idx;
    var s = SLIDES[cur];
    s._built = 0;
    s.classList.add('pm-active');
    s.querySelectorAll('.pm-build').forEach(function(el){ el.classList.remove('pm-shown'); });
    document.getElementById('pm-slide-counter').textContent = (cur+1) + ' / ' + TOTAL;
    document.getElementById('pm-progress-fill').style.width =
      Math.round(((cur+1)/TOTAL)*100) + '%';
    document.getElementById('pm-notes-text').textContent = s.dataset.notes || '';
    document.querySelectorAll('.pm-thumb').forEach(function(t, i){
      t.classList.toggle('pm-thumb-active', i === cur);
    });
  }

  window.PM = {
    enter: function(){
      document.getElementById('pm-shell').classList.add('pm-active');
      cur = -1;
      SLIDES.forEach(function(s){
        s.classList.remove('pm-active','pm-exit-left','pm-exit-right');
        s._built = 0;
      });
      buildIndex();
      showSlide(0, 1);
    },
    exit: function(){
      document.getElementById('pm-shell').classList.remove('pm-active');
      if(document.fullscreenElement) document.exitFullscreen();
    },
    next: function(){
      var s = SLIDES[cur];
      var builds = parseInt(s.dataset.builds) || 0;
      if(!s._built) s._built = 0;
      if(s._built < builds){
        s._built++;
        var el = s.querySelector('.pm-build[data-build="' + s._built + '"]');
        if(el) el.classList.add('pm-shown');
      } else if(cur < TOTAL - 1){
        showSlide(cur + 1, 1);
      }
    },
    prev: function(){
      if(cur > 0) showSlide(cur - 1, -1);
    },
    goTo: function(idx){
      if(idx !== cur) showSlide(idx, idx > cur ? 1 : -1);
    },
    toggleNotes: function(){
      notesOpen = !notesOpen;
      document.getElementById('pm-notes').classList.toggle('pm-notes-open', notesOpen);
    },
    toggleIndex: function(){
      indexOpen = !indexOpen;
      if(indexOpen) buildIndex();
      document.getElementById('pm-index').classList.toggle('pm-index-open', indexOpen);
    },
    toggleFS: function(){
      var shell = document.getElementById('pm-shell');
      if(!document.fullscreenElement) shell.requestFullscreen().catch(function(){});
      else document.exitFullscreen();
    }
  };

  document.addEventListener('keydown', function(e){
    if(!document.getElementById('pm-shell').classList.contains('pm-active')) return;
    if(e.key==='ArrowRight'||e.key===' '||e.key==='PageDown'){ e.preventDefault(); PM.next(); }
    else if(e.key==='ArrowLeft'||e.key==='PageUp'){ e.preventDefault(); PM.prev(); }
    else if(e.key==='Escape'){ PM.exit(); }
    else if(e.key==='g'||e.key==='G'){ PM.toggleIndex(); }
    else if(e.key==='n'||e.key==='N'){ PM.toggleNotes(); }
    else if(e.key==='f'||e.key==='F'){ PM.toggleFS(); }
  });
})();
```

### 6.6 Keyboard Shortcuts

| Key | Action |
|---|---|
| `→` / `Space` / `PageDown` | Next build or next slide |
| `←` / `PageUp` | Previous slide |
| `Esc` | Exit presentation mode |
| `G` | Toggle slide index grid |
| `N` | Toggle speaker notes |
| `F` | Toggle fullscreen |

---

## 7. Scroll Reveal Animations

For narrative pages, use `IntersectionObserver` to fade in elements as the user scrolls.

```css
.reveal { opacity: 0; transform: translateY(28px);
          transition: opacity 0.65s ease, transform 0.65s ease; }
.reveal.visible { opacity: 1; transform: none; }
.reveal.delay-1 { transition-delay: 0.1s; }
.reveal.delay-2 { transition-delay: 0.2s; }
.reveal.delay-3 { transition-delay: 0.3s; }
```

```javascript
var observer = new IntersectionObserver(function(entries) {
  entries.forEach(function(entry) {
    if (entry.isIntersecting) entry.target.classList.add('visible');
  });
}, { threshold: 0.15 });
document.querySelectorAll('.reveal').forEach(function(el) { observer.observe(el); });
```

---

## 8. Responsive Design

### Breakpoints

| Breakpoint | Behavior |
|---|---|
| > 820px | Full grid layouts, multi-column |
| 560px – 820px | 2-column grids collapse to 1-column; tables remain horizontal-scrollable |
| < 560px | Single column, reduced padding, smaller titles |

### Required media queries

```css
@media (max-width: 820px) {
  section { padding: 48px 20px; }
  .findings-grid { grid-template-columns: 1fr; }
  .stat-row { grid-template-columns: 1fr; }
  /* Collapse any 2+ column grids to 1 column */
}
@media (max-width: 560px) {
  .kpi-row { flex-direction: column; }
  header { padding: 0 16px; }
  .section-title { font-size: 1.6rem; }
}
```

### Print Styles

```css
@media print {
  body { padding: 0; background: white; }
  .nav, .tab-bar, .toggle, header button { display: none; }
  .section { break-inside: avoid; box-shadow: none; border: 1px solid var(--border); }
  .reveal { opacity: 1; transform: none; }
  #pm-shell { display: none !important; }
  footer { position: static; }
}
```

---

## 9. External Dependencies

### Chart.js (when needed)

Use Chart.js only when the page requires line charts, bar charts, pie charts, or scatter plots that CSS-only bars cannot handle. Prefer the CSS horizontal bar components (§5.3, §5.4) when possible.

```html
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
```

**Chart color scheme:** Use Cisco brand colors for series:
1. `#00BCEB` (Hero Sky)
2. `#0051AF` (Medium Blue)
3. `#74BF4B` (Accent Green)
4. `#E3241B` (Accent Red)
5. `#FBAB18` (Orange — only if 4+ series needed)

Chart.js is the **only** approved CDN dependency. Do not add jQuery, Bootstrap, Tailwind, D3, or any other library unless the user explicitly requests it.

---

## 10. Anti-Patterns

| Do NOT | Do Instead |
|---|---|
| Use Bootstrap, Tailwind, or framework CSS | Write vanilla CSS with custom properties |
| Use `<table>` for page layout | Use CSS Grid and Flexbox |
| Use inline styles for repeating patterns | Define CSS classes in `<style>` |
| Use emoji in page content | Use inline SVG icons |
| Use external image files | Use inline SVG or CSS-drawn shapes |
| Use `alert()` or `console.log()` | Use on-page status indicators |
| Use `document.write()` | Use DOM manipulation |
| Hardcode hex colors in component HTML | Reference `var(--color-name)` |
| Create separate CSS/JS files | Keep everything in the single HTML file |
| Add unused CSS "just in case" | Only include styles for components actually used |
| Use `px` for layout widths | Use `%`, `fr`, `rem`, or `max-width` for fluid layout |
| Skip the footer | Always include confidentiality + attribution footer |

---

## 11. Performance and File Size

- **Target:** Total file size under 500KB (excluding Chart.js CDN)
- Use CSS `transition` for interactivity, not `animation` (lighter on rendering)
- `loading="lazy"` on any `<img>` tags
- `defer` on CDN `<script>` tags when not needed for above-fold content
- Minify data payloads: round numbers to appropriate precision, abbreviate repetitive keys
- For very large data (1000+ rows), paginate or virtualize rather than rendering all DOM nodes at once

---

## 12. Accessibility

- `lang="en"` on `<html>` element
- `<meta name="viewport" content="width=device-width, initial-scale=1.0">`
- Meaningful `<title>` — format: `Page Title | Cisco Topic Area`
- `alt` attributes on any `<img>` elements
- Sufficient color contrast: never rely on color alone to convey meaning — pair with text labels, icons, or patterns
- Keyboard-navigable interactive elements (all buttons and tabs must be reachable via Tab key)
- `aria-label` on icon-only buttons
- Tables must have `<thead>` with `<th>` elements, not styled `<td>`

---

## 13. Icons (Inline SVG)

Use inline SVG for all icons. Common icons used in Cisco HTML pages:

```html
<!-- Warning -->
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
  <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/>
  <line x1="12" y1="16" x2="12.01" y2="16"/>
</svg>

<!-- Checkmark -->
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
  <polyline points="20 6 9 17 4 12"/>
</svg>

<!-- X / Close -->
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
  <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
</svg>

<!-- Arrow right -->
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
  <line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>
</svg>

<!-- Lock -->
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
  <rect x="3" y="11" width="18" height="11" rx="2"/>
  <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
</svg>

<!-- Chart / Trend -->
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
  <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/>
  <polyline points="17 6 23 6 23 12"/>
</svg>

<!-- Play (for Present button) -->
<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
  <polygon points="5 3 19 12 5 21 5 3"/>
</svg>
```

Set `stroke="currentColor"` so icons inherit the text color of their parent element.
