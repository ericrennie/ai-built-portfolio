# Cisco Brand and Presentation Guidelines for AI Slide Generation

This file is the single reference an AI agent needs to generate on-brand Cisco PowerPoint slides using python-pptx. Read this file instead of inspecting the template .pptx each time.

**Last updated:** 2026-04-16

---

## 1. Fonts

- **Primary Font Family:** CiscoSansTT exclusively.
- **Common Weights and Usage:**
  - CiscoSansTT ExtraLight: Titles and headlines.
  - CiscoSansTT Light: Body text.
  - CiscoSansTT Medium: Subheadings.
  - Courier font: Only for code representation.
- **Installation:** Ensure CiscoSansTT fonts are installed on the system to avoid display issues.
- **Compatibility Note:** Avoid using Microsoft 365 PowerPoint online as it does not support CiscoSansTT fonts properly; use desktop PowerPoint instead.

---

## 2. Brand Colors

Use only Cisco-approved brand colors and their associated tints and shadows.

### Primary Palette

| Color | RGB | Hex | Usage |
|---|---|---|---|
| Hero Sky Blue | 0, 188, 235 | #00BCEB | Primary accent, links, highlights |
| Midnight Blue | 13, 39, 77 | #0D274D | Backgrounds, dark text, headers |
| Accent Green | 116, 191, 75 | #74BF4B | Positive indicators, success states |
| Accent Red | 227, 36, 27 | #E3241B | Alerts, negative indicators |
| Medium Blue | 0, 81, 175 | #0051AF | Secondary accent, chart series |
| Orange | 251, 171, 24 | #FBAB18 | **Restricted** (see below) |
| Magenta | TBD | TBD | **Restricted** (see below) |
| White | 255, 255, 255 | #FFFFFF | Backgrounds, text on dark |
| Light Gray | 240, 240, 240 | #F0F0F0 | Alternating table rows, subtle fills |
| Medium Gray | 200, 200, 200 | #C8C8C8 | Borders, dividers |

### Color Restriction (April 2026 Template)

Solid Magenta and solid Orange must **never** be:
- Used as text color
- Used appearing solely with white or Midnight Blue
- Used as background fills on their own
- Used as standalone accent colors

They are for **small, intentional use only** (e.g., within gradients, small icons, or multi-color illustrations).

### General Color Rules
- Avoid using standard or custom colors outside this approved palette.
- Use accent colors sparingly to highlight important details or calls to action.
- Avoid gradients and solid fills except where specified in the template.

---

## 3. Slide Dimensions and Units

| Property | Value |
|---|---|
| Aspect ratio | 16:9 widescreen |
| Dimensions (inches) | 13.33" x 7.50" |
| Dimensions (EMU) | 12,192,000 x 6,858,000 |
| 1 inch | 914,400 EMU |

python-pptx conversion helpers:
```python
from pptx.util import Inches, Pt, Emu

# Inches to EMU
Inches(1)    # = 914400
Inches(0.35) # = 320040

# Points to EMU (for font sizes)
Pt(16)  # = 203200
Pt(14)  # = 177800
Pt(12)  # = 152400
Pt(10)  # = 101600
```

---

## 4. Font Size Hierarchy

| Role | Size | EMU | Weight | Notes |
|---|---|---|---|---|
| Titles | ~36pt (inherited) | ~457200 | CiscoSansTT ExtraLight | Set by layout; do not override unless needed |
| Subtitles | ~16pt | 203200 | CiscoSansTT Light | |
| Body text | 16pt | 203200 | CiscoSansTT Light | Standard paragraph text |
| Subheadings/labels | 14pt | 177800 | CiscoSansTT Medium, bold | Column headers, section labels |
| Footnotes/sources | 12pt | 152400 | CiscoSansTT Light | Footer text, source citations |
| Minimum readable | 10pt | 101600 | Any weight | Only for badges, buttons, fine print |

**General rules:**
- Minimum font size for readability: 14pt for projected slides.
- Use sentence case for titles and body text.
- Use Cisco highlight color (Hero Sky Blue) for emphasis; avoid italics.

---

## 5. PowerPoint Template

### Primary Template

- **File:** Ask the user for their local template path. The template is available from Cisco Brand Exchange.
- **Source:** Downloaded from Cisco Brand Exchange.
- **Contains:** 56 slide layouts across all use cases.

### Security Booster Pack (Preferred for Security Decks)

- **File:** `Cisco Security PPT Booster Pack_Dark_071125.pptx`
- **Purpose:** Dark-themed layouts optimized for Cisco Security content — preferred over the standard dark template for firewall, SASE, and Security BU decks.
- **Local placement:** Save to `~/Documents/ClaudeCode_LisaBruce/CiscoBrand/` and reference by full path when generating security presentations.
- **Default path:** `~/Documents/ClaudeCode_LisaBruce/CiscoBrand/Cisco Security PPT Booster Pack_Dark_071125.pptx`
- If the user hasn't placed the file yet, instruct them to copy it there before generating slides.

### Additional Template Files

| File | Purpose |
|---|---|
| `Cisco Security PPT Booster Pack_Dark_071125.pptx` | **Dark security layouts — use for all Security BU decks** |
| `Cisco_PowerPoint_Template_DARK_03-04-2026.pptx` | Dark variant of the standard template |
| `Cisco-icons-and-Illustrations-toolkit-01-05-2026.pptx` | Icons and illustration assets |

### Template Rules

- Always start from the official Cisco template; never build from a blank Presentation().
- Assign every slide to a predefined layout from the template.
- Use Slide Master view for any global formatting changes.
- Use the current Cisco fiscal year (e.g., "FY26") in the bottom footer.
- Avoid custom animations as they may not function properly in WebEx.

---

## 6. Layout Catalog

This section catalogs the template layouts an AI agent will most commonly use. Each entry provides the exact layout name string, placeholder indices, types, positions, and sizes.

### Common Footer and Slide Number Positions

Nearly all content layouts share these footer elements:

| Element | Position | Size |
|---|---|---|
| Footer | pos=(4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | pos=(9.97", 7.05") | 1.94" x 0.45" |

Placeholder indices for footer/slide number vary by layout (documented per layout below).

---

### Category: Content Slides

These are the most commonly used layouts for AI-generated content.

#### `Title Only 1` (Layout 9) — Blank canvas with title bar

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Footer | 11 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Slides where you add shapes, images, or tables manually below the title.

#### `Title, Subtitle Only 1` (Layout 10) — Title + subtitle

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Subtitle | 11 | BODY | (0.35", 0.88") | 6.31" x 0.32" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Section headers within content, intro slides for topics.

#### `Title, 1 Column with Bullets` (Layout 19) — Full-width bullet list

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Body | 12 | BODY | (0.35", 1.04") | 12.62" x 5.60" |
| Footer | 11 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Key findings, executive summaries, bullet-point content. **This is the default workhorse layout.**

#### `Title, 2 Columns with Bullets` (Layout 20) — Side-by-side comparison

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Left Column | 14 | BODY | (0.35", 2.73") | 6.00" x 2.04" |
| Right Column | 15 | BODY | (6.98", 2.73") | 6.00" x 2.04" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Before/after, pros/cons, two-topic comparisons.

#### `Title, Subtitle, 2 Columns` (Layout 21) — Comparison with subtitle

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Subtitle | 11 | BODY | (0.35", 0.88") | 6.31" x 0.32" |
| Left Column | 14 | BODY | (0.35", 2.73") | 6.00" x 2.04" |
| Right Column | 15 | BODY | (6.98", 2.73") | 6.00" x 2.04" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Labeled two-column comparisons with context.

#### `Title, Subtitle, 3 Columns` (Layout 22) — Three-column layout

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Subtitle | 11 | BODY | (0.35", 0.88") | 6.31" x 0.32" |
| Column 1 | 13 | BODY | (0.35", 2.38") | 3.80" x 2.73" |
| Column 2 | 14 | BODY | (4.77", 2.38") | 3.80" x 2.73" |
| Column 3 | 15 | BODY | (9.18", 2.39") | 3.80" x 2.73" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Three-pillar frameworks, triple comparisons, feature breakdowns.

#### `Title, Subtitle, 4 Columns` (Layout 23) — Four-column layout

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Subtitle | 11 | BODY | (0.35", 0.88") | 6.31" x 0.32" |
| Column 1 | 13 | BODY | (0.36", 2.38") | 2.70" x 2.73" |
| Column 2 | 14 | BODY | (3.66", 2.38") | 2.70" x 2.73" |
| Column 3 | 15 | BODY | (6.97", 2.38") | 2.70" x 2.73" |
| Column 4 | 16 | BODY | (10.27", 2.38") | 2.70" x 2.73" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Quarterly breakdowns, four-step processes, multi-category comparisons.

#### `Title, Subtitle, Chart 1` (Layout 44) — Chart slide

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Subtitle | 11 | BODY | (0.35", 0.88") | 6.31" x 0.32" |
| Chart | 13 | CHART | (0.79", 1.70") | 11.75" x 4.94" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Data visualization slides. Note: python-pptx chart support is limited; consider using the Blank layout and adding chart shapes manually.

#### `Title, Subtitle, Table 1` (Layout 45) — Table slide

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 12.62" x 0.54" |
| Subtitle | 11 | BODY | (0.35", 0.88") | 6.31" x 0.32" |
| Table | 13 | TABLE | (0.35", 1.70") | 12.62" x 4.94" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Data tables, comparison matrices. Note: TABLE placeholders cannot be populated directly via python-pptx; add tables manually to the slide instead.

---

### Category: Half-Slide Layouts (Narrative + Visual)

Use these when you need text on one side and a visual element (image, chart, diagram) on the other.

#### `1/2 Slide Title, Body Copy 1` (Layout 17) — Big title left, body right

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 2.56") | 5.78" x 2.38" |
| Body | 12 | BODY | (7.20", 1.36") | 5.78" x 4.78" |
| Footer | 11 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Key message with supporting detail, narrative slides.

#### `1/2 Slide, Title, Body Copy, Graphic` (Layout 42) — Title + body left, graphic space right

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 6.22" x 1.04" |
| Body | 11 | BODY | (0.35", 1.70") | 6.22" x 1.01" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Text left with a manually-placed image or diagram on the right half.

#### `1/2 Slide Title, Chart` (Layout 46) — Big title left, chart right

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 2.56") | 5.78" x 2.38" |
| Chart | 12 | CHART | (7.20", 1.04") | 5.35" x 5.43" |
| Footer | 11 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Key stat or message paired with a chart.

#### `1/2 Slide Title, Top Subheading` (Layout 11) — Split title with subheading area

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 5.14" x 1.04" |
| Body | 11 | BODY | (6.76", 0.35") | 6.22" x 1.01" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Title left with a right-side label or context bar.

---

### Category: Statement / Impact Slides

#### `Statement 1, Title, Subtitle` (Layout 47) — Centered statement

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (2.49", 1.04") | 8.35" x 2.71" |
| Subtitle | 11 | BODY | (2.49", 4.09") | 8.35" x 1.02" |
| Footer | 12 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Bold statements, key metrics, "big number" slides, quotes.

---

### Category: Section Dividers

#### `Segue 1` (Layout 49) — Section break, dark background

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 2.73") | 8.35" x 2.05" |

Best for: Breaking the deck into major sections. No footer placeholders.

#### `Segue 2` (Layout 50) — Section break variant

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 2.73") | 8.35" x 2.04" |

Best for: Alternate section break styling. No footer placeholders.

---

### Category: Structural

#### `Blank` (Layout 43) — Empty slide with footer only

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Slide Number | 10 | — | (9.97", 7.05") | 1.94" x 0.45" |
| Footer | 11 | — | (4.63", 7.05") | 4.08" x 0.45" |

Best for: Fully custom slides where you place all shapes manually. Use the standard content area: left=0.35", top=1.04", width=12.62", height=5.60".

#### `Agenda 1` (Layout 8) — Agenda with table

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 0.33") | 3.01" x 0.54" |
| Table | 22 | TABLE | (6.13", 0.32") | 6.85" x 5.47" |
| Footer | 21 | — | (4.63", 7.05") | 4.08" x 0.45" |
| Slide Number | 19 | — | (9.97", 7.05") | 1.94" x 0.45" |

Best for: Meeting agendas, session outlines.

---

### Category: Title Slides (Deck Openers and Closers)

#### `Title Slide 2, Two Speakers` (Layout 1) — Standard opener

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 2.39") | 7.28" x 1.70" |
| Subtitle | 13 | BODY | (0.35", 4.19") | 7.28" x 0.24" |
| Speaker 1 | 11 | BODY | (0.35", 4.77") | 4.07" x 0.50" |
| Speaker 2 | 14 | BODY | (4.63", 4.77") | 4.08" x 0.50" |
| Date | 12 | BODY | (0.35", 6.96") | 4.27" x 0.54" |

Best for: Deck opening slides with presenter names.

#### `Thank you 1` (Layout 53) — Closing slide

| Placeholder | idx | Type | Position | Size |
|---|---|---|---|---|
| Title | 0 | TITLE | (0.35", 3.41") | 3.01" x 0.68" |

Best for: Final slide of any presentation.

---

### Layout Selection Quick Reference

| Scenario | Recommended Layout |
|---|---|
| General bullet points | `Title, 1 Column with Bullets` (Layout 19) |
| Two-item comparison | `Title, 2 Columns with Bullets` (Layout 20) |
| Three pillars/categories | `Title, Subtitle, 3 Columns` (Layout 22) |
| Data table | `Blank` (Layout 43) + manual table |
| Chart/visualization | `Blank` (Layout 43) + manual chart |
| Key stat or bold claim | `Statement 1, Title, Subtitle` (Layout 47) |
| Section divider | `Segue 1` (Layout 49) |
| Narrative + image | `1/2 Slide Title, Body Copy 1` (Layout 17) |
| Custom/complex layout | `Blank` (Layout 43) |
| Deck opener | `Title Slide 2, Two Speakers` (Layout 1) |
| Deck closer | `Thank you 1` (Layout 53) |
| Agenda | `Agenda 1` (Layout 8) |

---

## 7. python-pptx Usage Patterns

### Basic Slide Creation

```python
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# Always start from the Cisco template
TEMPLATE_PATH = "/path/to/Cisco Template.pptx"
prs = Presentation(TEMPLATE_PATH)

# Find a layout by name
def get_layout(prs, name):
    for layout in prs.slide_masters[0].slide_layouts:
        if layout.name == name:
            return layout
    raise ValueError(f"Layout '{name}' not found")

# Add a content slide with bullets
layout = get_layout(prs, "Title, 1 Column with Bullets")
slide = prs.slides.add_slide(layout)

# Set title
title = slide.placeholders[0]
title.text = "Slide Title Here"

# Set body with bullets
body = slide.placeholders[12]
tf = body.text_frame
tf.text = "First bullet point"

p = tf.add_paragraph()
p.text = "Second bullet point"

p = tf.add_paragraph()
p.text = "Third bullet point"

# Save
prs.save("output.pptx")
```

### Setting Font Properties

```python
from pptx.util import Pt
from pptx.dml.color import RGBColor

def set_font(run, name="CiscoSansTT Light", size=Pt(16), color=None, bold=False):
    """Apply Cisco font styling to a text run."""
    run.font.name = name
    run.font.size = size
    run.font.bold = bold
    if color:
        run.font.color.rgb = color

# Brand colors as RGBColor objects
CISCO_COLORS = {
    "sky_blue":     RGBColor(0, 188, 235),
    "midnight_blue": RGBColor(13, 39, 77),
    "green":        RGBColor(116, 191, 75),
    "red":          RGBColor(227, 36, 27),
    "medium_blue":  RGBColor(0, 81, 175),
    "orange":       RGBColor(251, 171, 24),   # restricted use
    "white":        RGBColor(255, 255, 255),
    "light_gray":   RGBColor(240, 240, 240),
    "medium_gray":  RGBColor(200, 200, 200),
}
```

### Adding a Table to a Blank Slide

```python
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

# Use the Blank layout for manual table placement
layout = get_layout(prs, "Blank")
slide = prs.slides.add_slide(layout)

# Standard content area positioning
left = Inches(0.35)
top = Inches(1.04)
width = Inches(12.62)
rows, cols = 5, 4
height = Inches(4.0)

table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
table = table_shape.table

# Set column widths explicitly
col_widths = [Inches(3.0), Inches(3.0), Inches(3.31), Inches(3.31)]
for i, w in enumerate(col_widths):
    table.columns[i].width = w

# Style header row
for cell in table.rows[0].cells:
    cell.fill.solid()
    cell.fill.fore_color.rgb = RGBColor(13, 39, 77)  # Midnight Blue
    for paragraph in cell.text_frame.paragraphs:
        for run in paragraph.runs:
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.name = "CiscoSansTT Medium"
            run.font.size = Pt(12)

# Style data rows with alternating colors
for row_idx in range(1, rows):
    for cell in table.rows[row_idx].cells:
        cell.fill.solid()
        if row_idx % 2 == 0:
            cell.fill.fore_color.rgb = RGBColor(240, 240, 240)  # Light gray
        else:
            cell.fill.fore_color.rgb = RGBColor(255, 255, 255)  # White
        for paragraph in cell.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.name = "CiscoSansTT Light"
                run.font.size = Pt(11)
```

### Adding a Title to a Blank Slide

When using the Blank layout, add a title manually:

```python
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

slide = prs.slides.add_slide(get_layout(prs, "Blank"))

# Add title text box matching standard title position
txBox = slide.shapes.add_textbox(
    Inches(0.35), Inches(0.33), Inches(12.62), Inches(0.54)
)
tf = txBox.text_frame
p = tf.paragraphs[0]
p.text = "Slide Title"
run = p.runs[0]
run.font.name = "CiscoSansTT ExtraLight"
run.font.size = Pt(36)
run.font.color.rgb = RGBColor(13, 39, 77)
```

### Setting Footer Text

```python
# After adding a slide, set the footer (check layout-specific idx above)
# Example for "Title, 1 Column with Bullets" where footer idx=11
footer = slide.placeholders[11]
footer.text = "FY26"
```

### Multi-Column Layout Example

```python
layout = get_layout(prs, "Title, Subtitle, 3 Columns")
slide = prs.slides.add_slide(layout)

slide.placeholders[0].text = "Three Pillars of Our Strategy"
slide.placeholders[11].text = "FY26 Strategic Framework"

# Populate columns
for idx, (col_idx, header, bullets) in enumerate([
    (13, "Pillar 1", ["Point A", "Point B"]),
    (14, "Pillar 2", ["Point C", "Point D"]),
    (15, "Pillar 3", ["Point E", "Point F"]),
]):
    tf = slide.placeholders[col_idx].text_frame
    tf.text = header
    # Style the header
    for run in tf.paragraphs[0].runs:
        run.font.name = "CiscoSansTT Medium"
        run.font.size = Pt(14)
        run.font.bold = True
    # Add bullets
    for bullet in bullets:
        p = tf.add_paragraph()
        p.text = bullet
        for run in p.runs:
            run.font.name = "CiscoSansTT Light"
            run.font.size = Pt(16)
```

---

## 8. Table and Chart Styling

### Table Styling Guidelines

| Element | Style |
|---|---|
| Header row background | Midnight Blue (13, 39, 77) |
| Header row text | White, CiscoSansTT Medium, 12pt |
| Data row text | CiscoSansTT Light, 11pt |
| Data row fills | Alternating white / light gray (240, 240, 240) |
| Text alignment | Left-aligned for text, right-aligned for numbers |
| Borders | 0.5pt, light gray (200, 200, 200) |
| Column widths | Set explicitly; do not rely on auto-fit |

Notes:
- Rounded corners are not available for tables in python-pptx. This is acceptable.
- For TABLE placeholder layouts (e.g., Layout 45), you cannot populate the placeholder directly. Instead, use the Blank layout and add tables manually with `slide.shapes.add_table()`.

### Chart Styling Guidelines

- Use Cisco brand colors for chart series (Hero Sky Blue, Medium Blue, Accent Green, Accent Red).
- Set chart fonts to CiscoSansTT Light.
- Include data labels where appropriate.
- For CHART placeholder layouts (e.g., Layout 44), python-pptx has limited chart placeholder support. Prefer the Blank layout with manually added charts.

---

## 9. Presentation Content Guidelines

- Titles should mention Cisco technology first and be concise (maximum 100 characters).
- Avoid including dates in titles unless absolutely necessary.
- Use storytelling techniques:
  - Keep slides simple.
  - Use visuals over text.
  - Focus on 2-3 key takeaways per slide.
- Use the footer area for session IDs and confidentiality notices.
- Use the Cisco Webex App for audience interaction during presentations.
- Use rounded corners on containers and picture frames, except for titles and segues.

---

## 10. Additional Resources

- For detailed assets, templates, and brand resources, visit the Cisco Brand Exchange portal:
  https://appstore.cisco.com/details/cisco-brand-exchange
- For official PowerPoint templates and font downloads, use Cisco Live SharePoint links or Brand Exchange.

### Reference Document Links

1. [Cisco Brand Exchange](https://appstore.cisco.com/details/cisco-brand-exchange)
2. [CL2023 PPT Template_FINAL_042623.pptx](https://cisco.sharepoint.com/sites/CiscoLiveAmericas/_layouts/15/Doc.aspx?sourcedoc=%7BF95FF8EB-1832-44BE-A696-500991FBB1BE%7D&file=CL2023%20PPT%20Template_FINAL_042623.pptx&action=edit&mobileredirect=true)
3. [CX-How To Set-up and Run Successful Virtual Events-Creating Your PPT](https://salesconnect.seismic.com/Link/Content/DC3cbb516d-b2d1-4afc-90de-054d7f960968)
4. [2024 Template Guidelines and Instructions](https://www.cisco.com/c/en/us/td/docs/solutions/CVD/Campus/2024_template_guidelines_and_instructions.html)
