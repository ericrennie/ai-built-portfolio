#!/usr/bin/env python3
"""
Creates a PowerPoint presentation on how Cisco Secure Network Analytics
baselines traffic using the Behavioral Detection Engine.
Content sourced from: Baselines_CI_TI_Alarm_Model_swFlow_erennie_14Jan2020_v1.3.pptx
and Jan 2022 Webinar - Evolving behavioral detections in SNA.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# Cisco brand colors
CISCO_BLUE       = RGBColor(0x00, 0x4F, 0x9F)
CISCO_TEAL       = RGBColor(0x00, 0x9C, 0xDE)
CISCO_DARK_GRAY  = RGBColor(0x1E, 0x1E, 0x1E)
CISCO_MID_GRAY   = RGBColor(0x58, 0x58, 0x58)
CISCO_LIGHT_GRAY = RGBColor(0xF2, 0xF4, 0xF8)
WHITE            = RGBColor(0xFF, 0xFF, 0xFF)
ORANGE           = RGBColor(0xFF, 0x6B, 0x00)
GREEN            = RGBColor(0x00, 0xA9, 0x68)
YELLOW           = RGBColor(0xFF, 0xCC, 0x00)
RED              = RGBColor(0xE2, 0x23, 0x1A)
LIGHT_BLUE_BG    = RGBColor(0xE8, 0xF4, 0xFF)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)


def add_rect(slide, l, t, w, h, fill_color):
    shape = slide.shapes.add_shape(1, l, t, w, h)
    shape.line.fill.background()
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    return shape


def add_text_box(slide, text, l, t, w, h, font_size=12, bold=False,
                 color=WHITE, align=PP_ALIGN.LEFT, italic=False, wrap=True):
    txBox = slide.shapes.add_textbox(l, t, w, h)
    txBox.word_wrap = wrap
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = "CiscoSans"
    return txBox


def add_slide_header(slide, title, subtitle=None):
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.1), CISCO_BLUE)
    add_rect(slide, 0, Inches(1.1), SLIDE_W, Inches(0.05), CISCO_TEAL)
    add_text_box(slide, title, Inches(0.4), Inches(0.12), Inches(12.5), Inches(0.72),
                 font_size=28, bold=True, color=WHITE)
    if subtitle:
        add_text_box(slide, subtitle, Inches(0.4), Inches(0.76), Inches(12.5), Inches(0.35),
                     font_size=13, color=CISCO_TEAL)


def add_footer(slide, left="Cisco Confidential"):
    add_rect(slide, 0, Inches(7.1), SLIDE_W, Inches(0.4), CISCO_DARK_GRAY)
    add_text_box(slide, left, Inches(0.3), Inches(7.13), Inches(6), Inches(0.28),
                 font_size=9, color=RGBColor(0xAA, 0xAA, 0xAA))
    add_text_box(slide, "Cisco Secure Network Analytics", Inches(7), Inches(7.13),
                 Inches(6), Inches(0.28), font_size=9,
                 color=RGBColor(0xAA, 0xAA, 0xAA), align=PP_ALIGN.RIGHT)


def add_card(slide, title, bullets, l, t, w, h, title_color=CISCO_BLUE, bg=CISCO_LIGHT_GRAY):
    box = slide.shapes.add_shape(1, l, t, w, h)
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = title_color
    box.line.width = Pt(1.5)

    hdr = slide.shapes.add_shape(1, l, t, w, Inches(0.42))
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = title_color
    hdr.line.fill.background()

    add_text_box(slide, title, l + Inches(0.12), t + Inches(0.06),
                 w - Inches(0.2), Inches(0.35), font_size=13, bold=True, color=WHITE)

    txBox = slide.shapes.add_textbox(l + Inches(0.15), t + Inches(0.5),
                                     w - Inches(0.3), h - Inches(0.6))
    txBox.word_wrap = True
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = f"\u2022  {bullet}"
        run.font.size = Pt(11)
        run.font.color.rgb = CISCO_DARK_GRAY
        run.font.name = "CiscoSans"


def add_info_box(slide, label, body, l, t, w, h, label_color=CISCO_BLUE):
    box = slide.shapes.add_shape(1, l, t, w, h)
    box.fill.solid()
    box.fill.fore_color.rgb = LIGHT_BLUE_BG
    box.line.color.rgb = label_color
    box.line.width = Pt(1.5)

    bar = slide.shapes.add_shape(1, l, t, Inches(0.08), h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = label_color
    bar.line.fill.background()

    add_text_box(slide, label, l + Inches(0.18), t + Inches(0.06),
                 w - Inches(0.25), Inches(0.35), font_size=12, bold=True, color=label_color)
    add_text_box(slide, body, l + Inches(0.18), t + Inches(0.38),
                 w - Inches(0.25), h - Inches(0.45), font_size=11, color=CISCO_DARK_GRAY)


# ─────────────────────────────────────────────────────────────────────────────
prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H
blank = prs.slide_layouts[6]


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 1 — Title
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, CISCO_BLUE)
add_rect(slide, 0, Inches(6.3), SLIDE_W, Inches(1.2), CISCO_DARK_GRAY)
add_rect(slide, 0, Inches(6.25), SLIDE_W, Inches(0.07), CISCO_TEAL)

add_text_box(slide, "Cisco Secure Network Analytics",
             Inches(0.8), Inches(1.5), Inches(11.5), Inches(0.6),
             font_size=20, color=CISCO_TEAL)
add_text_box(slide, "Traffic Baselining &\nBehavioral Detection",
             Inches(0.8), Inches(2.1), Inches(11.5), Inches(2.0),
             font_size=44, bold=True, color=WHITE)
add_text_box(slide, "How SNA Learns Normal to Detect the Abnormal",
             Inches(0.8), Inches(4.1), Inches(11.5), Inches(0.55),
             font_size=18, color=RGBColor(0xCC, 0xDD, 0xFF), italic=True)
add_text_box(slide, "Cisco Systems  |  Security Business Group",
             Inches(0.8), Inches(6.4), Inches(8), Inches(0.38),
             font_size=12, color=RGBColor(0xAA, 0xAA, 0xAA))


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 2 — What is a Stealthwatch Flow (swFlow)?
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "The Foundation: Stealthwatch Flow (swFlow)",
                 "SNA baselines from flow telemetry — no packet capture required")
add_footer(slide)

# Left — definition
add_card(slide,
    "What is a swFlow?",
    [
        "Audit trail of communication between two endpoints",
        "Defined by a 3-tuple: Client IP + Server IP + Service Port",
        "A new flow is created if ANY of the three values change",
        "5-minute default timeout — if no packets seen, flow ends",
        "A single packet before the 5-min window keeps the flow alive",
        "NOT the same as a TCP socket or firewall session",
        "Based on NetFlow / IPFIX — metadata only, no payload inspection",
    ],
    Inches(0.3), Inches(1.35), Inches(6.1), Inches(5.35),
    title_color=CISCO_BLUE
)

# Right — telemetry sources
add_card(slide,
    "Telemetry Sources",
    [
        "NetFlow v5/v9/IPFIX from routers & switches",
        "Cisco Secure Firewall (ASA, FTD) — firewall flows",
        "AnyConnect / Secure Client NVM — endpoint flows",
        "Cisco ISE — user identity enrichment",
        "Encrypted Traffic Analytics (ETA) metadata",
        "Public Cloud (AWS VPC Flow Logs, Azure NSG)",
        "Third-party exporters via standard NetFlow",
    ],
    Inches(6.6), Inches(1.35), Inches(6.4), Inches(3.0),
    title_color=CISCO_TEAL
)

# Right bottom — key insight
add_info_box(slide,
    "Key Point",
    "SNA is focused on Network Activity — NOT attack signatures. "
    "Misconfigured, malfunctioning, and unauthorized devices also create "
    "unexpected traffic that SNA will detect.",
    Inches(6.6), Inches(4.55), Inches(6.4), Inches(1.15),
    label_color=ORANGE
)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 3 — What is a Baseline?
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "What is a Baseline?",
                 "Expected behavior + tolerance — the foundation of all SNA detections")
add_footer(slide)

# Central definition box
add_rect(slide, Inches(0.3), Inches(1.35), Inches(12.7), Inches(1.3), LIGHT_BLUE_BG)
bar = slide.shapes.add_shape(1, Inches(0.3), Inches(1.35), Inches(0.1), Inches(1.3))
bar.fill.solid(); bar.fill.fore_color.rgb = CISCO_TEAL; bar.line.fill.background()
add_text_box(slide, "Definition",
             Inches(0.55), Inches(1.4), Inches(3), Inches(0.38),
             font_size=13, bold=True, color=CISCO_BLUE)
add_text_box(slide,
    "A baseline is a statistical model of expected behavior for a host or host group, "
    "built from observed network traffic over time. It represents the normal traffic "
    "envelope — plus a configurable tolerance — within which a host typically operates.",
    Inches(0.55), Inches(1.75), Inches(12.3), Inches(0.8),
    font_size=12, color=CISCO_DARK_GRAY)

# Three boxes below
for i, (title, color, lines) in enumerate([
    ("Per-Host Baseline", CISCO_BLUE, [
        "Every active host on the network is observed",
        "Individual host baselining enabled per Host Group setting",
        "Tracks ~90 attributes per host",
        "Learns daily maximum values for each attribute",
        "Updated continuously as traffic evolves",
    ]),
    ("Host Group Baseline", CISCO_TEAL, [
        "Every Host Group is always baselined",
        "Group baseline = average of member host daily maxes",
        "Used as fallback if no individual host baseline exists",
        "If host in multiple groups: group with fewer hosts is used",
        "If group baseline = 0, policy max is applied",
    ]),
    ("Threats Can't Hide", ORANGE, [
        "Threats bypass perimeter defenses but create unexpected traffic",
        "Lateral movement, exfiltration, and C2 all deviate from baseline",
        "Rogue/unauthorized devices also trigger baseline deviations",
        "SNA detects behavioral change — not just known signatures",
        "Works even if traffic is encrypted",
    ]),
]):
    x = Inches(0.3) + i * Inches(4.35)
    add_card(slide, title, lines, x, Inches(2.85), Inches(4.1), Inches(3.85), title_color=color)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 4 — The Baseline Formula
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "The Baseline Formula",
                 "Heavily weighted toward recent behavior — adapts as your network evolves")
add_footer(slide)

# Formula highlight box
add_rect(slide, Inches(0.3), Inches(1.3), Inches(12.7), Inches(1.35), CISCO_BLUE)
add_text_box(slide, "Baseline =",
             Inches(0.55), Inches(1.38), Inches(2.0), Inches(0.4),
             font_size=14, bold=True, color=CISCO_TEAL)
add_text_box(slide,
    "Weighted average of the last 7 daily maximum values",
    Inches(2.4), Inches(1.38), Inches(10.0), Inches(0.4),
    font_size=16, bold=True, color=WHITE)
add_text_box(slide, "+",
             Inches(2.2), Inches(1.75), Inches(0.4), Inches(0.35),
             font_size=16, bold=True, color=CISCO_TEAL)
add_text_box(slide,
    "Maximum value for the same day of the week for the previous 3 weeks",
    Inches(2.4), Inches(1.75), Inches(10.0), Inches(0.38),
    font_size=14, color=RGBColor(0xCC, 0xDD, 0xFF))

# Four explanation cards
details = [
    ("Current Week — Heavily Weighted", CISCO_BLUE, [
        "The most recent 7 days carry the most weight",
        "Host Baseline = daily maximum observed value",
        "Reflects current network behavior accurately",
        "Prevents stale baselines from hiding real threats",
    ]),
    ("3-Week Lookback", CISCO_TEAL, [
        "Captures weekly cyclical patterns (Mon vs Fri)",
        "Payroll, backup, and batch job patterns are preserved",
        "Same day-of-week comparison reduces false positives",
        "Prevents weekend traffic from skewing weekday baseline",
    ]),
    ("~90 Attributes Tracked", CISCO_BLUE, [
        "Bandwidth (bytes/sec, packets/sec)",
        "Communication peers and flow count",
        "Concurrent connections and flow duration",
        "Protocols, ports, and service usage",
        "SYNs sent/received, UDP sent/received",
        "Flows initiated vs. flows served",
    ]),
    ("Fallback Logic", ORANGE, [
        "No host baseline? Use Host Group baseline",
        "Host in multiple groups? Use group with fewer hosts",
        "Group baseline = 0? Use policy maximum",
        "Policy max = last resort when no data available",
        "Ensures no host is ever unmonitored",
    ]),
]

for i, (title, color, bullets) in enumerate(details):
    col = i % 2
    row = i // 2
    x = Inches(0.3) + col * Inches(6.55)
    y = Inches(2.85) + row * Inches(2.15)
    add_card(slide, title, bullets, x, y, Inches(6.3), Inches(2.05), title_color=color)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 5 — Tolerance
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Tolerance — Controlling Alert Sensitivity",
                 "A configurable buffer zone above/below the baseline to reduce false positives")
add_footer(slide)

# Tolerance diagram description
add_rect(slide, Inches(0.3), Inches(1.35), Inches(12.7), Inches(2.3), CISCO_LIGHT_GRAY)

# Draw the tolerance diagram using shapes
# Never fire zone (bottom)
add_rect(slide, Inches(0.5), Inches(2.95), Inches(12.3), Inches(0.5), RGBColor(0xD0, 0xEE, 0xD0))
add_text_box(slide, "NEVER fire when below lower bound",
             Inches(0.6), Inches(2.97), Inches(8), Inches(0.38),
             font_size=11, color=GREEN, bold=True)

# Tolerance zone (middle)
add_rect(slide, Inches(0.5), Inches(2.35), Inches(12.3), Inches(0.6), RGBColor(0xFF, 0xF0, 0xCC))
add_text_box(slide, "TOLERANCE ZONE  —  acceptable deviation from baseline (scale 1-100, mapped to standard deviations)",
             Inches(0.6), Inches(2.42), Inches(11), Inches(0.38),
             font_size=11, color=RGBColor(0x99, 0x66, 0x00), bold=True)

# Baseline line
add_rect(slide, Inches(0.5), Inches(2.28), Inches(12.3), Inches(0.07), CISCO_TEAL)
add_text_box(slide, "BASELINE / Expected Value / Rolling Average",
             Inches(0.6), Inches(1.43), Inches(8), Inches(0.38),
             font_size=11, color=CISCO_TEAL, bold=True)

# Threshold (top)
add_rect(slide, Inches(0.5), Inches(1.38), Inches(12.3), Inches(0.07), RED)
add_text_box(slide, "THRESHOLD  —  ALWAYS trigger when greater than this value",
             Inches(0.6), Inches(1.5), Inches(8), Inches(0.38),
             font_size=11, color=RED, bold=True)

# Daily index value indicator
add_rect(slide, Inches(9.5), Inches(1.35), Inches(0.07), Inches(1.2), CISCO_BLUE)
add_text_box(slide, "Daily Index Value", Inches(9.65), Inches(1.6), Inches(2.5), Inches(0.38),
             font_size=10, color=CISCO_BLUE, bold=True)

# Three tolerance outcome cards
for i, (title, color, desc) in enumerate([
    ("High Tolerance (1-30)", GREEN,
     "More tolerant of behavior fluctuating from normal.\n"
     "Wider buffer zone = fewer alerts.\n"
     "Best for noisy, variable environments.\n"
     "Reduces alert fatigue."),
    ("Medium Tolerance (31-70)", RGBColor(0xCC, 0x88, 0x00),
     "Balanced sensitivity — default starting point.\n"
     "Moderate buffer around baseline.\n"
     "Good for most enterprise environments.\n"
     "Adjust up/down based on SOC feedback."),
    ("Low Tolerance (71-100)", RED,
     "Less tolerant of any deviation from normal.\n"
     "Narrow buffer = more alerts generated.\n"
     "Best for critical/sensitive hosts.\n"
     "Use for servers, domain controllers, databases."),
]):
    x = Inches(0.3) + i * Inches(4.35)
    add_card(slide, title, desc.split('\n'), x, Inches(3.85), Inches(4.1), Inches(2.85), title_color=color)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 6 — Host Reputation Scores: CI, TI, FSI
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Host Reputation Scores",
                 "Three indices that quantify suspicious behavior for every host on the network")
add_footer(slide)

scores = [
    ("Concern Index (CI)", CISCO_BLUE,
     "Score of suspicious behavior ORIGINATING from a host",
     [
         "Primary means by which SNA notifies you of suspicious activity",
         "Basically a demerit system for bad behavior",
         "Tracks hosts that appear to be compromising network integrity",
         "Inside host with high CI: examine for compromise, misuse, policy violation",
         "Outside host with high CI: likely attempting to violate network integrity",
         "CI is calculated since the last FlowCollector archive hour",
         "CI% = CI value as a % of the CI threshold for that host",
     ]),
    ("Target Index (TI)", ORANGE,
     "Score of anomalous behavior TARGETED AT a host",
     [
         "Highlights suspicious behavior directed at a particular inside host",
         "Effectively the opposite of CI — accumulates for victims, not attackers",
         "DDoS: attack spread across many sources won't spike attacker CI...",
         "...but target host TI will increase rapidly",
         "High TI alarm = host may be under attack",
         "TI% = TI value as a % of the TI threshold for that host",
         "Use TI to find victims; use CI to find perpetrators",
     ]),
    ("File Sharing Index (FSI)", CISCO_TEAL,
     "Score of suspected peer-to-peer file sharing traffic",
     [
         "Highlights hosts suspected of running P2P applications",
         "Does NOT rely on knowing specific app names (Kazaa, BitTorrent)",
         "Detects P2P behavior patterns from flow telemetry",
         "Useful for policy enforcement — P2P often prohibited on enterprise nets",
         "Can indicate unauthorized software or data staging",
         "Works on encrypted P2P traffic via behavioral patterns",
         "Separate from CI/TI — does not contribute to those scores",
     ]),
]

for i, (title, color, subtitle, bullets) in enumerate(scores):
    x = Inches(0.3) + i * Inches(4.35)
    # Card
    box = slide.shapes.add_shape(1, x, Inches(1.35), Inches(4.1), Inches(5.5))
    box.fill.solid(); box.fill.fore_color.rgb = CISCO_LIGHT_GRAY
    box.line.color.rgb = color; box.line.width = Pt(2)

    hdr = slide.shapes.add_shape(1, x, Inches(1.35), Inches(4.1), Inches(0.52))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = color; hdr.line.fill.background()

    add_text_box(slide, title, x + Inches(0.12), Inches(1.38),
                 Inches(3.9), Inches(0.38), font_size=14, bold=True, color=WHITE)
    add_text_box(slide, subtitle, x + Inches(0.12), Inches(1.9),
                 Inches(3.9), Inches(0.38), font_size=11, bold=True, italic=True,
                 color=color)

    txBox = slide.shapes.add_textbox(x + Inches(0.15), Inches(2.3),
                                     Inches(3.85), Inches(4.4))
    txBox.word_wrap = True
    tf = txBox.text_frame; tf.word_wrap = True
    for j, b in enumerate(bullets):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = f"\u2022  {b}"
        run.font.size = Pt(10.5)
        run.font.color.rgb = CISCO_DARK_GRAY
        run.font.name = "CiscoSans"


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 7 — CI Math: How the Expected Value is Calculated
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Concern Index Math — How CI is Calculated",
                 "Understanding the formula behind the score")
add_footer(slide)

# Formula box
add_rect(slide, Inches(0.3), Inches(1.3), Inches(12.7), Inches(1.2), CISCO_BLUE)
add_text_box(slide, "CI Formula:",
             Inches(0.55), Inches(1.38), Inches(2.2), Inches(0.38),
             font_size=14, bold=True, color=CISCO_TEAL)
add_text_box(slide,
    "(Points Seen)  \u00f7  (Expected Value)  =  % of Threshold",
    Inches(2.6), Inches(1.38), Inches(10.2), Inches(0.45),
    font_size=20, bold=True, color=WHITE)
add_text_box(slide,
    "Points Seen = aggregate sum of points assigned to each security event observed for that host",
    Inches(0.55), Inches(1.82), Inches(12.5), Inches(0.55),
    font_size=12, color=RGBColor(0xCC, 0xDD, 0xFF))

# Left — worked example
add_rect(slide, Inches(0.3), Inches(2.65), Inches(6.3), Inches(4.1), CISCO_LIGHT_GRAY)
hdr = slide.shapes.add_shape(1, Inches(0.3), Inches(2.65), Inches(6.3), Inches(0.42))
hdr.fill.solid(); hdr.fill.fore_color.rgb = CISCO_BLUE; hdr.line.fill.background()
add_text_box(slide, "Worked Example (from v1.3 deck)",
             Inches(0.42), Inches(2.68), Inches(6.0), Inches(0.35),
             font_size=13, bold=True, color=WHITE)

example_rows = [
    ("Security Event", "Points"),
    ("High Concern Index", "21,000,000"),
    ("Addr Scan Detected", "18,000,000"),
    ("Suspect Data Loss", "12,000,000"),
    ("New Large Flow", "8,162,660"),
    ("Recon: UDP Port Scan", "4,000,000"),
    ("─────────────────", "──────────"),
    ("Total Points Seen", "63,162,660"),
    ("Expected Value (threshold)", "300,000"),
    ("CI%", "21,054% of threshold"),
]
for i, (col1, col2) in enumerate(example_rows):
    row_y = Inches(3.12) + i * Inches(0.38)
    bg = WHITE if i % 2 == 0 else CISCO_LIGHT_GRAY
    if i == 0:
        bg = CISCO_TEAL
        fc1 = fc2 = WHITE
        fb = True
    elif i >= 7:
        bg = LIGHT_BLUE_BG
        fc1 = fc2 = CISCO_BLUE
        fb = True
    else:
        fc1 = CISCO_DARK_GRAY; fc2 = CISCO_DARK_GRAY; fb = False

    add_rect(slide, Inches(0.32), row_y, Inches(6.26), Inches(0.37), bg)
    add_text_box(slide, col1, Inches(0.42), row_y + Inches(0.02),
                 Inches(4.0), Inches(0.33), font_size=10, bold=fb, color=fc1)
    add_text_box(slide, col2, Inches(4.6), row_y + Inches(0.02),
                 Inches(1.9), Inches(0.33), font_size=10, bold=fb, color=fc2,
                 align=PP_ALIGN.RIGHT)

# Right — how expected value is built
add_card(slide, "How the Expected Value is Built",
    [
        "Baselining = learning what is considered normal behavior",
        "First 7 days: SNA establishes baseline from ~90 attributes:",
        "  \u2192 Regular bandwidth consumption",
        "  \u2192 Communication with other hosts",
        "  \u2192 Number of concurrent flows",
        "  \u2192 Packets per second",
        "Look back: previous 3 weeks, heavily weighted on current week",
        "Host Baseline = daily maximum observed value",
        "Group baseline = average of host daily maxes",
        "If no host baseline for a day: use Host Group baseline",
        "Use policy max when no baseline data exists",
    ],
    Inches(6.8), Inches(2.65), Inches(6.2), Inches(4.1),
    title_color=CISCO_TEAL
)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 8 — The Alarm Model
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "The SNA Alarm Model",
                 "Security Events \u2192 Categories / Indices \u2192 Alarms (Notifications)")
add_footer(slide)

# Three-column flow diagram
col_data = [
    {
        "num": "1",
        "title": "Security Events\n(Algorithms)",
        "color": CISCO_BLUE,
        "desc": "The detection logic that SNA applies to flow data. "
                "Each event describes a specific type of suspicious behavior or traffic pattern.",
        "examples": [
            "Addr Scan Detected",
            "Fake Application Detected",
            "Suspect Data Loss",
            "New Large Flow",
            "Recon: UDP Port Scan",
            "Suspect Long Flow (SQLF)",
            "C&C Server Detected",
            "Worm Propagation",
        ]
    },
    {
        "num": "2",
        "title": "Categories / Indices\n(Point Buckets)",
        "color": CISCO_TEAL,
        "desc": "Security events contribute points to category buckets. "
                "When a host accumulates enough points in a category (more than normal), "
                "an alarm fires.",
        "examples": [
            "Concern Index (CI)",
            "Target Index (TI)",
            "File Sharing Index (FSI)",
            "Recon Category",
            "C&C Category",
            "Exfiltration Category",
            "DDoS Category",
            "Malware Category",
        ]
    },
    {
        "num": "3",
        "title": "Alarms\n(Notifications)",
        "color": ORANGE,
        "desc": "When category thresholds are exceeded for a host (compared to its baseline), "
                "SNA generates an Alarm. Some events can also fire alarms directly and immediately.",
        "examples": [
            "High Concern Index alarm",
            "High Target Index alarm",
            "Command & Control alarm",
            "Suspect Data Loss alarm",
            "Recon: Port Scan alarm",
            "Worm Propagation alarm",
            "Suspect Long Flow — fires immediately",
            "Touched (high-fidelity, rare)",
        ]
    },
]

arrow_x_positions = [Inches(4.52), Inches(9.05)]
for ax in arrow_x_positions:
    add_rect(slide, ax, Inches(3.3), Inches(0.55), Inches(0.08), CISCO_TEAL)
    # arrowhead triangle
    tri = slide.shapes.add_shape(5, ax + Inches(0.45), Inches(3.18), Inches(0.18), Inches(0.32))
    tri.fill.solid(); tri.fill.fore_color.rgb = CISCO_TEAL; tri.line.fill.background()

for i, col in enumerate(col_data):
    x = Inches(0.3) + i * Inches(4.4)
    w = Inches(4.1)

    # Number badge
    badge = slide.shapes.add_shape(9, x + Inches(1.6), Inches(1.35), Inches(0.55), Inches(0.55))
    badge.fill.solid(); badge.fill.fore_color.rgb = col["color"]; badge.line.fill.background()
    add_text_box(slide, col["num"], x + Inches(1.6), Inches(1.37),
                 Inches(0.55), Inches(0.45), font_size=18, bold=True,
                 color=WHITE, align=PP_ALIGN.CENTER)

    # Card
    box = slide.shapes.add_shape(1, x, Inches(2.0), w, Inches(5.15))
    box.fill.solid(); box.fill.fore_color.rgb = CISCO_LIGHT_GRAY
    box.line.color.rgb = col["color"]; box.line.width = Pt(2)

    hdr = slide.shapes.add_shape(1, x, Inches(2.0), w, Inches(0.55))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = col["color"]; hdr.line.fill.background()
    add_text_box(slide, col["title"], x + Inches(0.12), Inches(2.03),
                 w - Inches(0.2), Inches(0.5), font_size=13, bold=True, color=WHITE)

    add_text_box(slide, col["desc"], x + Inches(0.15), Inches(2.6),
                 w - Inches(0.3), Inches(1.1), font_size=10.5,
                 color=CISCO_DARK_GRAY, wrap=True)

    txBox = slide.shapes.add_textbox(x + Inches(0.15), Inches(3.75),
                                     w - Inches(0.3), Inches(3.3))
    txBox.word_wrap = True
    tf = txBox.text_frame; tf.word_wrap = True
    for j, ex in enumerate(col["examples"]):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.space_before = Pt(3)
        run = p.add_run()
        run.text = f"\u2022  {ex}"
        run.font.size = Pt(10)
        run.font.color.rgb = CISCO_DARK_GRAY
        run.font.name = "CiscoSans"


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 9 — Detection Engines Overview
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "SNA Detection Engines",
                 "Multiple complementary engines work together for comprehensive threat detection")
add_footer(slide)

engines = [
    {
        "title": "Behavioral Detection Engine (BDE)",
        "color": CISCO_BLUE,
        "version": "All versions",
        "bullets": [
            "Core statistical baselining engine",
            "~90 attributes tracked per host",
            "Weighted 7-day + 3-week baseline formula",
            "Concern Index / Target Index scoring",
            "Security Events \u2192 Categories \u2192 Alarms model",
            "Tunable tolerance per host/group",
            "No license add-on required",
        ]
    },
    {
        "title": "Secure Cloud Analytics Engine",
        "color": CISCO_TEAL,
        "version": "SNA 7.4.1+ (Data Store required)",
        "bullets": [
            "Cloud detection engine running on-premise",
            "Brings SCA detections into your private network",
            "First step in standardizing analytics engines",
            "Global Threat Alerts included — one checkbox to enable",
            "Added Log4j detections Dec 2021",
            "Consistently updated with new detections from Cisco",
            "Requires Data Store deployment",
        ]
    },
    {
        "title": "Encrypted Traffic Analytics (ETA)",
        "color": ORANGE,
        "version": "SNA 7.3+ with ETA-capable devices",
        "bullets": [
            "Detects threats inside TLS — no decryption",
            "Analyzes TLS metadata, JA3 hashes, cert details",
            "Cisco Talos threat intelligence enrichment",
            "Detects malware C2 over encrypted channels",
            "Identifies known-bad TLS fingerprints",
            "Requires ETA-capable Cisco infrastructure",
            "Feeds into CI scoring and Security Events",
        ]
    },
    {
        "title": "Custom Security Events",
        "color": RED,
        "version": "All versions",
        "bullets": [
            "User-defined detection rules",
            "Match on specific hosts, ports, protocols",
            "Zero-Day / IoC matching",
            "Weak Signal Amplification for subtle indicators",
            "Example: notify if host talks to Log4j C2 IPs",
            "Can fire alarms immediately on first match",
            "Integrates with Cisco Talos IOC feeds",
        ]
    },
]

for i, eng in enumerate(engines):
    col = i % 2
    row = i // 2
    x = Inches(0.3) + col * Inches(6.55)
    y = Inches(1.35) + row * Inches(2.9)
    w = Inches(6.3)
    h = Inches(2.75)

    box = slide.shapes.add_shape(1, x, y, w, h)
    box.fill.solid(); box.fill.fore_color.rgb = CISCO_LIGHT_GRAY
    box.line.color.rgb = eng["color"]; box.line.width = Pt(2)

    hdr = slide.shapes.add_shape(1, x, y, w, Inches(0.48))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = eng["color"]; hdr.line.fill.background()
    add_text_box(slide, eng["title"], x + Inches(0.12), y + Inches(0.06),
                 Inches(4.5), Inches(0.38), font_size=13, bold=True, color=WHITE)
    add_text_box(slide, eng["version"], x + Inches(4.7), y + Inches(0.09),
                 Inches(1.5), Inches(0.3), font_size=9, color=WHITE,
                 align=PP_ALIGN.RIGHT, italic=True)

    txBox = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.55),
                                     w - Inches(0.3), h - Inches(0.65))
    txBox.word_wrap = True
    tf = txBox.text_frame; tf.word_wrap = True
    for j, b in enumerate(eng["bullets"]):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.space_before = Pt(2)
        run = p.add_run()
        run.text = f"\u2022  {b}"
        run.font.size = Pt(10)
        run.font.color.rgb = CISCO_DARK_GRAY
        run.font.name = "CiscoSans"


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 10 — Threat Examples
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "What Behavioral Baselining Detects",
                 "Real-world threats caught through deviation from baseline — no signatures needed")
add_footer(slide)

threats = [
    ("Data Exfiltration", "BDE + ETA", RED,
     "Host transfers 10x normal data volume to external IP at 2AM. "
     "Baseline deviation triggers high CI. ETA catches encrypted exfil channels."),
    ("Ransomware / Lateral Movement", "BDE", RED,
     "Workstation begins scanning internal subnets on SMB/RDP — "
     "far outside its normal peer communication. Addr Scan event fires."),
    ("Command & Control (C2)", "ETA + BDE", ORANGE,
     "Periodic beaconing to rare external hosts. ETA detects via TLS metadata. "
     "Suspect Long Flow (SQLF) fires immediately for low-byte long-lived flows."),
    ("Log4j / Zero-Day", "Global Threat Alerts + CSE", ORANGE,
     "Custom Security Events and Global Threat Alerts detect hosts communicating "
     "with known Log4j C2 infrastructure — added by Cisco Dec 2021."),
    ("Insider Threat", "BDE", YELLOW,
     "Employee accesses servers outside normal role. Baseline comparison flags "
     "the abnormal access. 'Touched' alarm fires when host contacts an already-alarmed host."),
    ("DNS Tunneling", "BDE", YELLOW,
     "Unusually high DNS query volume with long subdomains. "
     "Volume deviation from baseline triggers CI. Custom Security Events can add IOC matching."),
]

for i, (title, engine, color, desc) in enumerate(threats):
    col = i % 3
    row = i // 2
    x = Inches(0.3) + col * Inches(4.35)
    y = Inches(1.35) + row * Inches(2.6)

    box = slide.shapes.add_shape(1, x, y, Inches(4.1), Inches(2.45))
    box.fill.solid(); box.fill.fore_color.rgb = CISCO_LIGHT_GRAY
    box.line.color.rgb = color; box.line.width = Pt(2)

    hdr = slide.shapes.add_shape(1, x, y, Inches(4.1), Inches(0.42))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = color; hdr.line.fill.background()

    add_text_box(slide, title, x + Inches(0.1), y + Inches(0.05),
                 Inches(2.8), Inches(0.35), font_size=12, bold=True, color=WHITE)
    add_text_box(slide, engine, x + Inches(2.5), y + Inches(0.08),
                 Inches(1.5), Inches(0.28), font_size=9, bold=True,
                 color=WHITE, align=PP_ALIGN.RIGHT)
    add_text_box(slide, desc, x + Inches(0.15), y + Inches(0.5),
                 Inches(3.85), Inches(1.85), font_size=10.5, color=CISCO_DARK_GRAY)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 11 — Key Takeaways
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, CISCO_BLUE)
add_rect(slide, 0, Inches(6.3), SLIDE_W, Inches(1.2), CISCO_DARK_GRAY)
add_rect(slide, 0, Inches(6.25), SLIDE_W, Inches(0.07), CISCO_TEAL)

add_text_box(slide, "Key Takeaways",
             Inches(0.6), Inches(0.35), Inches(12), Inches(0.6),
             font_size=32, bold=True, color=WHITE)
add_rect(slide, Inches(0.6), Inches(0.95), Inches(4.5), Inches(0.05), CISCO_TEAL)

takeaways = [
    ("Weighted Adaptive Baselining",
     "Baseline = last 7 daily maxes + same day previous 3 weeks. Heavily weighted on current week "
     "so baselines adapt as the network changes — no stale thresholds."),
    ("~90 Attributes Per Host",
     "Bandwidth, peers, protocols, flow counts, ports, connection patterns. No host goes unmonitored — "
     "fallback logic ensures every host has a baseline."),
    ("Tolerance Reduces Noise",
     "Configurable buffer (1-100, mapped to standard deviations) lets you tune sensitivity per host or group. "
     "Critical servers get low tolerance; noisy hosts get higher tolerance."),
    ("CI/TI Scoring Prioritizes Response",
     "Concern Index (originator) and Target Index (victim) give SOC teams clear, quantified scores. "
     "CI math: Points Seen \u00f7 Expected Value = % of threshold."),
    ("Multiple Engines Working Together",
     "BDE + SCA engine + ETA + Custom Security Events provide layered coverage. "
     "Global Threat Alerts (one checkbox) adds Cisco-curated detections continuously."),
]

for i, (title, desc) in enumerate(takeaways):
    y = Inches(1.15) + i * Inches(0.98)
    circle = slide.shapes.add_shape(9, Inches(0.5), y, Inches(0.45), Inches(0.45))
    circle.fill.solid(); circle.fill.fore_color.rgb = CISCO_TEAL; circle.line.fill.background()
    add_text_box(slide, str(i + 1), Inches(0.5), y + Inches(0.03),
                 Inches(0.45), Inches(0.38), font_size=14, bold=True,
                 color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, title, Inches(1.1), y,
                 Inches(11.8), Inches(0.38), font_size=14, bold=True, color=CISCO_TEAL)
    add_text_box(slide, desc, Inches(1.1), y + Inches(0.37),
                 Inches(11.8), Inches(0.5), font_size=11, color=RGBColor(0xDD, 0xEE, 0xFF))

add_text_box(slide, "Source: Baselines_CI_TI_Alarm_Model_swFlow_erennie_14Jan2020_v1.3  |  Jan 2022 Webinar - Evolving behavioral detections in SNA",
             Inches(0.6), Inches(6.4), Inches(12), Inches(0.35),
             font_size=9, color=RGBColor(0x88, 0x99, 0xBB))


# ─────────────────────────────────────────────────────────────────────────────
output_path = "SNA_Behavioral_Detection_Baselining.pptx"
prs.save(output_path)
print(f"Saved: {output_path}")
print(f"Slides: {len(prs.slides)}")
