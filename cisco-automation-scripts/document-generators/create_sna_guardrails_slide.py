#!/usr/bin/env python3
"""
Single slide: What stops SNA from learning bad traffic as normal?
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

CISCO_BLUE       = RGBColor(0x00, 0x4F, 0x9F)
CISCO_TEAL       = RGBColor(0x00, 0x9C, 0xDE)
CISCO_DARK_GRAY  = RGBColor(0x1E, 0x1E, 0x1E)
CISCO_LIGHT_GRAY = RGBColor(0xF2, 0xF4, 0xF8)
WHITE            = RGBColor(0xFF, 0xFF, 0xFF)
ORANGE           = RGBColor(0xFF, 0x6B, 0x00)
GREEN            = RGBColor(0x00, 0xA9, 0x68)
LIGHT_BLUE_BG    = RGBColor(0xE8, 0xF4, 0xFF)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)


def rect(slide, l, t, w, h, color):
    s = slide.shapes.add_shape(1, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background()
    return s


def tb(slide, text, l, t, w, h, size=12, bold=False, color=WHITE,
       align=PP_ALIGN.LEFT, italic=False):
    box = slide.shapes.add_textbox(l, t, w, h)
    box.word_wrap = True
    tf = box.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size); run.font.bold = bold
    run.font.italic = italic; run.font.color.rgb = color
    run.font.name = "CiscoSans"
    return box


prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
slide = prs.slides.add_slide(prs.slide_layouts[6])

# ── Background
rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)

# ── Header bar
rect(slide, 0, 0, SLIDE_W, Inches(1.18), CISCO_BLUE)
rect(slide, 0, Inches(1.18), SLIDE_W, Inches(0.05), CISCO_TEAL)

tb(slide, "What Stops SNA from Learning Bad Traffic as Normal?",
   Inches(0.4), Inches(0.12), Inches(12.5), Inches(0.72),
   size=26, bold=True, color=WHITE)
tb(slide, "Built-in guardrails prevent malicious activity from being silently absorbed into the baseline",
   Inches(0.4), Inches(0.78), Inches(12.5), Inches(0.35),
   size=13, color=CISCO_TEAL)

# ── Footer
rect(slide, 0, Inches(7.1), SLIDE_W, Inches(0.4), CISCO_DARK_GRAY)
tb(slide, "Cisco Secure Network Analytics",
   Inches(0.3), Inches(7.13), Inches(12.8), Inches(0.28),
   size=9, color=RGBColor(0xAA, 0xAA, 0xAA), align=PP_ALIGN.RIGHT)

# ── Answer summary box (top)
rect(slide, Inches(0.3), Inches(1.35), Inches(12.7), Inches(0.82), LIGHT_BLUE_BG)
bar = slide.shapes.add_shape(1, Inches(0.3), Inches(1.35), Inches(0.1), Inches(0.82))
bar.fill.solid(); bar.fill.fore_color.rgb = CISCO_TEAL; bar.line.fill.background()
tb(slide,
   "The baseline learns what is normal — but threshold guardrails, host group comparisons, "
   "and always-on threat intelligence ensure bad traffic still triggers alarms regardless of what the baseline has learned.",
   Inches(0.55), Inches(1.42), Inches(12.3), Inches(0.68),
   size=12, color=CISCO_DARK_GRAY, italic=True)

# ── Four guardrail cards
cards = [
    {
        "num": "1",
        "color": RED if False else CISCO_BLUE,
        "icon_color": CISCO_BLUE,
        "title": "Always-On Threshold Guardrails",
        "body": (
            "Every security event has a hard upper threshold that always fires an alarm "
            "regardless of the baseline — and a lower bound it will never alarm below. "
            "Certain behaviors (port scanning, large data transfers) will always alert "
            "no matter what the baseline says."
        ),
    },
    {
        "num": "2",
        "icon_color": CISCO_TEAL,
        "title": "Host Group Peer Comparison",
        "body": (
            "Each host is compared against the collective baseline of its Host Group peers. "
            "Even if one host's individual baseline drifts, it will still deviate from the group. "
            "A compromised host sticks out from its peers — correctly configured Host Groups "
            "are key to making this effective."
        ),
    },
    {
        "num": "3",
        "icon_color": ORANGE,
        "title": "Rolling Weighted Baseline — Not a Clean Reset",
        "body": (
            "The baseline is a weighted rolling average, heavily weighted on recent data. "
            "Bad traffic cannot instantly become 'normal' — it takes weeks of sustained, "
            "consistent behavior to shift the baseline, by which time alarms would have "
            "already fired repeatedly."
        ),
    },
    {
        "num": "4",
        "icon_color": GREEN,
        "title": "Threat Intelligence Always Active",
        "body": (
            "Security events matching known-bad indicators — C2 IPs, malicious domains, "
            "suspicious TLS certificates — fire independently of the baseline. "
            "These signature-based guardrails cannot be overridden by a learned baseline, "
            "ensuring zero-day and IOC-based detections remain active at all times."
        ),
    },
]

card_w = Inches(6.3)
card_h = Inches(2.28)
positions = [
    (Inches(0.3),  Inches(2.35)),
    (Inches(6.73), Inches(2.35)),
    (Inches(0.3),  Inches(4.72)),
    (Inches(6.73), Inches(4.72)),
]

colors = [CISCO_BLUE, CISCO_TEAL, ORANGE, GREEN]

for i, (card, (x, y), color) in enumerate(zip(cards, positions, colors)):
    # Card background
    box = slide.shapes.add_shape(1, x, y, card_w, card_h)
    box.fill.solid(); box.fill.fore_color.rgb = CISCO_LIGHT_GRAY
    box.line.color.rgb = color; box.line.width = Pt(1.5)

    # Header bar
    hdr = slide.shapes.add_shape(1, x, y, card_w, Inches(0.46))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = color; hdr.line.fill.background()

    # Number badge
    badge = slide.shapes.add_shape(9, x + Inches(0.12), y + Inches(0.07),
                                   Inches(0.32), Inches(0.32))
    badge.fill.solid(); badge.fill.fore_color.rgb = WHITE; badge.line.fill.background()
    tb(slide, card["num"], x + Inches(0.12), y + Inches(0.07),
       Inches(0.32), Inches(0.32), size=12, bold=True, color=color, align=PP_ALIGN.CENTER)

    # Title
    tb(slide, card["title"], x + Inches(0.55), y + Inches(0.07),
       card_w - Inches(0.65), Inches(0.35), size=13, bold=True, color=WHITE)

    # Body text
    tb(slide, card["body"], x + Inches(0.18), y + Inches(0.55),
       card_w - Inches(0.32), card_h - Inches(0.65),
       size=11, color=CISCO_DARK_GRAY)


output = "SNA_Baselining_Guardrails.pptx"
prs.save(output)
print(f"Saved: {output}")
