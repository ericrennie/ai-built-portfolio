#!/usr/bin/env python3
"""
Creates a PowerPoint presentation for the webinar:
"Unlock Smarter Security: Upgrade to Cisco Secure Network Analytics 7.6.0"

Covers the evolution from SNA 7.4.1 → 7.6.0, highlighting features per version
with use cases to encourage customers to upgrade.

Webinar date: 27 May 2026  |  Duration: 1 hour max
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Cisco brand colors ──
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
LIGHT_GREEN_BG   = RGBColor(0xE8, 0xFA, 0xF0)
LIGHT_ORANGE_BG  = RGBColor(0xFF, 0xF3, 0xE8)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

# ── Version data ──
VERSIONS = [
    {
        "version": "7.4.1",
        "date": "September 2022",
        "codename": "",
        "headline": "Behavioral Analytics Foundation",
        "color": RGBColor(0x6B, 0x7B, 0x8D),
        "features": [
            {
                "category": "Analytics",
                "name": "SCA Engine Integration",
                "detail": "Cloud-based ML detection engine adds a second analytics layer beyond the on-prem BDE",
                "use_case": "Detect sophisticated threats that require cloud-scale ML models — e.g., slow-and-low C2 beaconing",
            },
            {
                "category": "Analytics",
                "name": "Detection Packs Introduced",
                "detail": "Cisco-distributed rule packs with new/updated detections — downloadable and installable",
                "use_case": "Stay current with emerging threats without waiting for a full software upgrade",
            },
            {
                "category": "Analytics",
                "name": "Custom Security Events Enhancements",
                "detail": "Broader flexibility to create organization-specific detection logic",
                "use_case": "Create tailored alerts for compliance policies unique to your environment (e.g., PCI zones)",
            },
            {
                "category": "Platform",
                "name": "XDR Integration Improvements",
                "detail": "Correlate SNA alerts with other Cisco security products via SecureX/XDR",
                "use_case": "Unified incident response — one click from SNA alert to full XDR investigation",
            },
        ],
    },
    {
        "version": "7.4.2",
        "date": "April 2023",
        "codename": "",
        "headline": "Hardware Modernization & Stability",
        "color": RGBColor(0x5A, 0x6F, 0x8A),
        "features": [
            {
                "category": "Platform",
                "name": "x3xx Series (M6) Hardware Support",
                "detail": "Next-gen UCS M6 hardware with improved performance, density, and power efficiency",
                "use_case": "Refresh aging M4/M5 appliances with 2x performance per watt — extend deployment lifespan",
            },
            {
                "category": "Data Store",
                "name": "Data Store Performance Improvements",
                "detail": "Better ingest rates and query performance for large-scale deployments",
                "use_case": "Run forensic queries across weeks of data in seconds instead of minutes",
            },
            {
                "category": "Security",
                "name": "Critical CVE Remediation",
                "detail": "Security vulnerability patches addressing multiple CVEs",
                "use_case": "Eliminate known vulnerabilities — required for compliance audits (PCI-DSS, HIPAA)",
            },
            {
                "category": "UI",
                "name": "Audit Log & SIEM Integration",
                "detail": "Improved audit logging and syslog export capabilities",
                "use_case": "Feed SNA activity logs to Splunk/QRadar for unified SOC monitoring",
            },
        ],
    },
    {
        "version": "7.5.0",
        "date": "January 2024",
        "codename": "",
        "headline": "Data Store Backup & NDR Engine",
        "color": CISCO_TEAL,
        "features": [
            {
                "category": "Data Store",
                "name": "Data Store Backup",
                "detail": "First-ever native backup capability for the Data Store cluster",
                "use_case": "Disaster recovery — restore telemetry data after hardware failure without data loss",
            },
            {
                "category": "Analytics",
                "name": "NVM on Data Store",
                "detail": "Endpoint telemetry (AnyConnect NVM) now stored and queried via Data Store",
                "use_case": "Investigate remote worker activity with months of retention and 10x faster queries",
            },
            {
                "category": "Analytics",
                "name": "Zeek Detections (NDR Engine)",
                "detail": "New NDR detection engine on Flow Collectors processes Zeek log telemetry",
                "use_case": "Detect protocol-level anomalies (DNS tunneling, TLS cert abuse) beyond traditional NetFlow",
            },
            {
                "category": "Analytics",
                "name": "Firewall Log Ingestion",
                "detail": "Ingest and analyze firewall syslogs directly for detection correlation",
                "use_case": "Correlate firewall deny events with behavioral anomalies for higher-fidelity alerts",
            },
        ],
    },
    {
        "version": "7.5.1",
        "date": "July 2024",
        "codename": "",
        "headline": "Automation & Reporting",
        "color": RGBColor(0x00, 0x8A, 0xC8),
        "features": [
            {
                "category": "Data Store",
                "name": "FC VE Storage Increase",
                "detail": "Virtual Flow Collectors get increased local storage capacity",
                "use_case": "Support larger VE deployments without adding physical hardware",
            },
            {
                "category": "UI/UX",
                "name": "Report Scheduling",
                "detail": "Automate recurring report generation and delivery",
                "use_case": "Deliver weekly executive security posture reports to stakeholders automatically",
            },
            {
                "category": "Platform",
                "name": "M4 End of Support Announced",
                "detail": "M4 hardware no longer receives patches — migration to M5/M6 required",
                "use_case": "Plan hardware refresh now to maintain support coverage and security updates",
            },
        ],
    },
    {
        "version": "7.5.2",
        "date": "February 2025",
        "codename": "",
        "headline": "Certificate Management & Zeek Expansion",
        "color": RGBColor(0x00, 0x78, 0xB8),
        "features": [
            {
                "category": "Security",
                "name": "Data Store Certificate Management",
                "detail": "Manage DS database certs from Central Management UI",
                "use_case": "Simplify cert rotation across all Data Nodes — reduce operational overhead from hours to minutes",
            },
            {
                "category": "Analytics",
                "name": "Zeek Telemetry Enhancements",
                "detail": "Expanded Zeek-based detection coverage and improved telemetry fidelity",
                "use_case": "Detect more protocol-level attacks (SMB exploitation, Kerberoasting indicators)",
            },
            {
                "category": "UI/UX",
                "name": "Alerts View in Analytics",
                "detail": "New consolidated alerts view — all detection alerts in one place",
                "use_case": "SOC analysts see all alerts on one screen vs. navigating multiple views — faster triage",
            },
        ],
    },
    {
        "version": "7.5.3",
        "date": "August 2025",
        "codename": "",
        "headline": "Federal Compliance & Data-in-Transit Security",
        "color": RGBColor(0x00, 0x64, 0xA4),
        "features": [
            {
                "category": "Security",
                "name": "Inter-Data Node Encryption",
                "detail": "All Data Node communication encrypted in transit",
                "use_case": "Meet FIPS 140-2 and DoDIN requirements — mandatory for federal/gov deployments",
            },
            {
                "category": "Security",
                "name": "DS Database Password Policy",
                "detail": "Enforced password complexity and rotation for Data Store credentials",
                "use_case": "Pass compliance audits requiring credential hardening (NIST 800-53, CIS Benchmarks)",
            },
            {
                "category": "Security",
                "name": "SSH Streamlined for Data Nodes",
                "detail": "Simplified SSH key management across Data Nodes",
                "use_case": "Reduce admin time maintaining SSH keys across large Data Store clusters (12+ nodes)",
            },
            {
                "category": "Federal",
                "name": "DoDIN DTR & CC Certification",
                "detail": "DoDIN Approved Products List certification achieved; CC near completion",
                "use_case": "Deploy SNA in DoD/IC networks with full authorization — no waiver required",
            },
        ],
    },
    {
        "version": "7.6.0",
        "date": "March 2026",
        "codename": "Batwoman",
        "headline": "Webex Integration & Platform Enhancements",
        "color": GREEN,
        "features": [
            {
                "category": "Platform",
                "name": "M8 Hardware Support",
                "detail": "New-gen UCS (SMC2400/C225, DN6400/C245, FC4400/C225, TB2400) — major perf gains",
                "use_case": "2-3x performance over M6 — support higher FPS rates with fewer appliances",
            },
            {
                "category": "Analytics",
                "name": "Cisco Webex Webhook Response Management",
                "detail": "New RM action type (Alarm & Alert variants) — push alerts directly to Webex spaces",
                "use_case": "SOC team gets real-time alert notifications in their collaboration space — immediate awareness",
            },
            {
                "category": "Analytics",
                "name": "Detection Pack Findings → Alerts & Observations",
                "detail": "NDR detections appear in full UI, XDR, and SIEM (Analytics Alerts + Observations)",
                "use_case": "Operationalize the NDR engine — detections trigger XDR incidents and SIEM correlation",
            },
            {
                "category": "UI/UX",
                "name": "Dashboard Pinning & Scheduling",
                "detail": "Pin dashboards to Home page; schedule dashboard generation via Actions → Schedule",
                "use_case": "Personalized SOC workspace — critical dashboards always one click away, auto-delivered",
            },
            {
                "category": "Security",
                "name": "Enhanced DS Cert Mgmt + IPv6 Data Nodes",
                "detail": "Upload custom/self-signed certs; full IPv6 support for Data Nodes (dual stack)",
                "use_case": "Deploy Data Store in IPv6-only or dual-stack environments — required for federal networks",
            },
            {
                "category": "Security",
                "name": "SNMP Agent Improvements",
                "detail": "Underscore character now supported in Username, SysName, SysLocation, SysDescription",
                "use_case": "Integrate SNA with enterprise SNMP monitoring tools that use underscores in naming conventions",
            },
        ],
    },
]


# ── Helper functions ──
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


def add_multiline_box(slide, lines, l, t, w, h, font_size=11,
                      color=CISCO_DARK_GRAY, bullet=True, spacing=4):
    txBox = slide.shapes.add_textbox(l, t, w, h)
    txBox.word_wrap = True
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(spacing)
        run = p.add_run()
        run.text = f"\u2022  {line}" if bullet else line
        run.font.size = Pt(font_size)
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


def add_card(slide, title, bullets, l, t, w, h, title_color=CISCO_BLUE,
             bg=CISCO_LIGHT_GRAY):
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


def add_version_badge(slide, version, date, l, t, color):
    badge = slide.shapes.add_shape(1, l, t, Inches(1.6), Inches(0.65))
    badge.fill.solid()
    badge.fill.fore_color.rgb = color
    badge.line.fill.background()
    add_text_box(slide, version, l + Inches(0.1), t + Inches(0.02),
                 Inches(1.4), Inches(0.35), font_size=16, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER)
    add_text_box(slide, date, l + Inches(0.1), t + Inches(0.38),
                 Inches(1.4), Inches(0.25), font_size=8, color=WHITE,
                 align=PP_ALIGN.CENTER)


# ── Build Presentation ──
prs = Presentation()
prs.slide_width = SLIDE_W
prs.slide_height = SLIDE_H
blank = prs.slide_layouts[6]


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 1 — Title Slide
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, CISCO_BLUE)
add_rect(slide, 0, Inches(6.3), SLIDE_W, Inches(1.2), CISCO_DARK_GRAY)
add_rect(slide, 0, Inches(6.25), SLIDE_W, Inches(0.07), CISCO_TEAL)

add_text_box(slide, "Cisco Secure Network Analytics",
             Inches(0.8), Inches(1.2), Inches(11.5), Inches(0.6),
             font_size=20, color=CISCO_TEAL)
add_text_box(slide, "Unlock Smarter Security:\nUpgrade to SNA 7.6.0",
             Inches(0.8), Inches(1.9), Inches(11.5), Inches(2.0),
             font_size=44, bold=True, color=WHITE)
add_text_box(slide, "The Evolution from 7.4.1 to 7.6.0 — Features, Use Cases & Why Upgrade Now",
             Inches(0.8), Inches(3.9), Inches(11.5), Inches(0.55),
             font_size=18, color=RGBColor(0xCC, 0xDD, 0xFF), italic=True)
add_text_box(slide, "27 May 2026  |  TME Webinar",
             Inches(0.8), Inches(4.7), Inches(11.5), Inches(0.4),
             font_size=14, color=RGBColor(0xAA, 0xCC, 0xFF))
add_text_box(slide, "Cisco Systems  |  Security Business Group",
             Inches(0.8), Inches(6.4), Inches(8), Inches(0.38),
             font_size=12, color=RGBColor(0xAA, 0xAA, 0xAA))


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 2 — Agenda
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Agenda")
add_footer(slide)

agenda_items = [
    "Why Upgrade? — The case for staying current",
    "Release Timeline Overview (7.4.1 → 7.6.0)",
    "Version 7.4.1 — Behavioral Analytics Foundation",
    "Version 7.4.2 — Hardware Modernization & Stability",
    "Version 7.5.0 — Data Store Backup & NDR Engine",
    "Version 7.5.1 — Automation & Reporting",
    "Version 7.5.2 — Certificate Management & Zeek Expansion",
    "Version 7.5.3 — Federal Compliance & Data-in-Transit Security",
    "Version 7.6.0 — Webex Integration & Platform Enhancements",
    "Demo — Dashboard & Reporting in 7.6.0",
    "Upgrade Path & Resources",
    "Q&A",
]
add_multiline_box(slide, agenda_items, Inches(0.8), Inches(1.4), Inches(11), Inches(5.5),
                  font_size=16, color=CISCO_DARK_GRAY, spacing=8)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 3 — Why Upgrade?
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Why Upgrade?",
                 "Staying on 7.4.1 means missing 3+ years of innovation")
add_footer(slide)

reasons = [
    ("Security Posture", CISCO_BLUE, [
        "Critical CVE patches only available in newer releases",
        "Inter-Data Node encryption (7.5.3+) required for compliance",
        "Enhanced certificate management reduces attack surface",
    ]),
    ("Detection Capability", CISCO_TEAL, [
        "NDR Engine with Zeek detections (7.5.0+)",
        "Detection Pack findings operationalized to XDR/SIEM (7.6.0)",
        "Webex webhook alerts for real-time SOC collaboration",
    ]),
    ("Operational Efficiency", GREEN, [
        "Report scheduling & dashboard pinning save analyst time",
        "10x faster queries with Data Store improvements",
        "Automated cert management vs. manual per-node rotation",
    ]),
    ("Hardware & Support", ORANGE, [
        "M4 End of Support — no patches available",
        "M8 hardware (7.6.0) delivers 2-3x performance gains",
        "Federal certs (DoDIN, CC) only on 7.5.3+",
    ]),
]

for i, (title, color, bullets) in enumerate(reasons):
    col = i % 2
    row = i // 2
    x = Inches(0.3) + col * Inches(6.5)
    y = Inches(1.35) + row * Inches(2.8)
    add_card(slide, title, bullets, x, y, Inches(6.2), Inches(2.55), title_color=color)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 4 — Release Timeline Overview
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Release Timeline: 7.4.1 → 7.6.0",
                 "4 years of continuous innovation — you're ~7 versions behind")
add_footer(slide)

# Timeline bar
add_rect(slide, Inches(0.5), Inches(3.6), Inches(12.3), Inches(0.08), CISCO_MID_GRAY)

# Version badges along timeline
positions = [0.3, 2.0, 3.7, 5.4, 7.1, 8.8, 10.7]
for i, ver in enumerate(VERSIONS):
    x = Inches(positions[i])
    # Badge
    add_version_badge(slide, ver["version"], ver["date"], x, Inches(2.7), ver["color"])
    # Connector dot
    dot = slide.shapes.add_shape(9, x + Inches(0.7), Inches(3.5), Inches(0.2), Inches(0.2))  # oval
    dot.fill.solid()
    dot.fill.fore_color.rgb = ver["color"]
    dot.line.fill.background()
    # Headline below
    add_text_box(slide, ver["headline"], x - Inches(0.1), Inches(3.9),
                 Inches(1.9), Inches(1.2), font_size=9, color=CISCO_DARK_GRAY,
                 align=PP_ALIGN.CENTER)

# Arrow annotation
add_text_box(slide, "YOU ARE HERE →", Inches(0.2), Inches(1.9), Inches(2.0), Inches(0.4),
             font_size=11, bold=True, color=RED)
add_text_box(slide, "← TARGET", Inches(10.8), Inches(1.9), Inches(2.0), Inches(0.4),
             font_size=11, bold=True, color=GREEN, align=PP_ALIGN.RIGHT)

# Summary stats
add_rect(slide, Inches(0.5), Inches(5.2), Inches(12.3), Inches(1.6), LIGHT_BLUE_BG)
stats = [
    "30+ new features across 7 releases",
    "6 major security & compliance enhancements",
    "3 hardware generations supported (M5 → M6 → M8)",
    "NDR Engine, Webex integration, IPv6, Dashboard improvements",
]
add_multiline_box(slide, stats, Inches(0.8), Inches(5.3), Inches(11.5), Inches(1.4),
                  font_size=13, color=CISCO_DARK_GRAY, spacing=6)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDES 5-11 — One slide per version
# ═══════════════════════════════════════════════════════════════════════════
for ver in VERSIONS:
    slide = prs.slides.add_slide(blank)
    add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)

    # Version header with color accent
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.1), ver["color"])
    add_rect(slide, 0, Inches(1.1), SLIDE_W, Inches(0.05), CISCO_TEAL)
    title_str = f"Version {ver['version']} — {ver['headline']}"
    add_text_box(slide, title_str,
                 Inches(0.4), Inches(0.12), Inches(10), Inches(0.72),
                 font_size=26, bold=True, color=WHITE)
    date_str = f"Released: {ver['date']}"
    if ver["codename"]:
        date_str += f"  |  Codename: {ver['codename']}"
    add_text_box(slide, date_str,
                 Inches(0.4), Inches(0.78), Inches(10), Inches(0.3),
                 font_size=12, color=RGBColor(0xDD, 0xEE, 0xFF))
    add_footer(slide)

    # Features as cards (2-column layout)
    features = ver["features"]
    cols = 2
    card_w = Inches(6.2)
    card_h = Inches(2.55) if len(features) <= 4 else Inches(2.2)
    x_start = Inches(0.3)
    y_start = Inches(1.35)
    x_gap = Inches(6.5)
    y_gap = card_h + Inches(0.2)

    for idx, feat in enumerate(features):
        col = idx % cols
        row = idx // cols
        x = x_start + col * x_gap
        y = y_start + row * y_gap

        # Feature card
        box = slide.shapes.add_shape(1, x, y, card_w, card_h)
        box.fill.solid()
        box.fill.fore_color.rgb = CISCO_LIGHT_GRAY
        box.line.color.rgb = ver["color"]
        box.line.width = Pt(1.5)

        # Category badge
        cat_box = slide.shapes.add_shape(1, x, y, Inches(1.4), Inches(0.35))
        cat_box.fill.solid()
        cat_box.fill.fore_color.rgb = ver["color"]
        cat_box.line.fill.background()
        add_text_box(slide, feat["category"], x + Inches(0.08), y + Inches(0.03),
                     Inches(1.3), Inches(0.3), font_size=9, bold=True, color=WHITE)

        # Feature name
        add_text_box(slide, feat["name"], x + Inches(1.5), y + Inches(0.03),
                     card_w - Inches(1.7), Inches(0.35),
                     font_size=13, bold=True, color=CISCO_DARK_GRAY)

        # Detail
        add_text_box(slide, feat["detail"], x + Inches(0.15), y + Inches(0.45),
                     card_w - Inches(0.3), Inches(0.8),
                     font_size=11, color=CISCO_MID_GRAY)

        # Use case
        uc_y = y + Inches(1.2) if card_h > Inches(2.3) else y + Inches(1.1)
        add_rect(slide, x + Inches(0.15), uc_y, card_w - Inches(0.3), Inches(0.05), ver["color"])
        add_text_box(slide, "USE CASE:", x + Inches(0.15), uc_y + Inches(0.1),
                     Inches(1.2), Inches(0.3), font_size=9, bold=True, color=ver["color"])
        add_text_box(slide, feat["use_case"], x + Inches(1.3), uc_y + Inches(0.1),
                     card_w - Inches(1.5), Inches(1.0),
                     font_size=10, color=CISCO_DARK_GRAY, italic=True)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 12 — Demo Slide
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, CISCO_BLUE)
add_rect(slide, 0, Inches(6.3), SLIDE_W, Inches(1.2), CISCO_DARK_GRAY)
add_rect(slide, 0, Inches(6.25), SLIDE_W, Inches(0.07), CISCO_TEAL)

add_text_box(slide, "LIVE DEMO",
             Inches(0.8), Inches(1.5), Inches(11.5), Inches(1.0),
             font_size=48, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text_box(slide, "Enhanced Reporting & Dashboards in SNA 7.6.0",
             Inches(0.8), Inches(2.8), Inches(11.5), Inches(0.6),
             font_size=24, color=CISCO_TEAL, align=PP_ALIGN.CENTER)

demo_items = [
    "Dashboard Pinning — pin critical dashboards to Home page",
    "Dashboard Scheduling — automate dashboard delivery",
    "Webex Webhook alerts — real-time SOC notifications",
    "Detection Pack Findings in Analytics Alerts & Observations",
    "Report Builder — customizable visualizations & data export",
]
add_multiline_box(slide, demo_items, Inches(2.5), Inches(3.6), Inches(8.5), Inches(2.5),
                  font_size=15, color=RGBColor(0xCC, 0xDD, 0xFF), spacing=10)

add_text_box(slide, "Cisco Systems  |  Security Business Group",
             Inches(0.8), Inches(6.4), Inches(8), Inches(0.38),
             font_size=12, color=RGBColor(0xAA, 0xAA, 0xAA))


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 13 — Upgrade Path
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Upgrade Path & Resources",
                 "Direct upgrade paths available — plan your upgrade today")
add_footer(slide)

# Upgrade path table
paths = [
    ("7.4.1", "→ 7.4.2 → 7.5.x → 7.6.0", "Step upgrade via 7.4.2 required first"),
    ("7.4.2", "→ 7.5.x → 7.6.0", "Step upgrade via any 7.5.x version"),
    ("7.5.0 / 7.5.1 / 7.5.2 / 7.5.3", "→ 7.6.0", "Direct upgrade supported"),
]

y = Inches(1.5)
for source, path, note in paths:
    add_rect(slide, Inches(0.4), y, Inches(12.5), Inches(0.8), LIGHT_BLUE_BG)
    add_text_box(slide, source, Inches(0.6), y + Inches(0.05),
                 Inches(3.5), Inches(0.35), font_size=14, bold=True, color=CISCO_BLUE)
    add_text_box(slide, path, Inches(4.2), y + Inches(0.05),
                 Inches(4.0), Inches(0.35), font_size=14, bold=True, color=GREEN)
    add_text_box(slide, note, Inches(0.6), y + Inches(0.42),
                 Inches(11.5), Inches(0.3), font_size=11, color=CISCO_MID_GRAY, italic=True)
    y += Inches(1.0)

# Resources
add_text_box(slide, "Resources:", Inches(0.5), Inches(4.8),
             Inches(3), Inches(0.4), font_size=16, bold=True, color=CISCO_BLUE)
resources = [
    "Release Notes: cisco.com/c/en/us/support/security/stealthwatch/products-release-notes-list.html",
    "Upgrade Guides: cisco.com/c/en/us/support/security/stealthwatch/products-installation-guides-list.html",
    "Release Timeline: learnsecureanalytics.cisco.com (requires login)",
    "TAC Support: mycase.cloudapps.cisco.com/case",
    "Upgrade Best Practices: Search 'Upgrade SNA Best Practices' on cisco.com",
]
add_multiline_box(slide, resources, Inches(0.5), Inches(5.2), Inches(12), Inches(1.8),
                  font_size=11, color=CISCO_DARK_GRAY, spacing=5)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 14 — Summary / Key Takeaways
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, WHITE)
add_slide_header(slide, "Key Takeaways")
add_footer(slide)

takeaways = [
    ("Don't Stay Behind", RED,
     "Staying on 7.4.1 means no security patches, no M8 support, and missing critical detection capabilities."),
    ("Detection Innovation", CISCO_TEAL,
     "The NDR Engine, Zeek detections, and Webex webhooks in 7.5.0–7.6.0 represent a "
     "generational leap in threat detection and SOC workflow integration."),
    ("Compliance Ready", CISCO_BLUE,
     "Inter-DN encryption, IPv6, cert management, and DoDIN/CC certifications "
     "make 7.5.3+ mandatory for regulated environments."),
    ("Performance Gains", GREEN,
     "M8 hardware support in 7.6.0 delivers 2-3x performance — handle more FPS with fewer appliances."),
]

for i, (title, color, desc) in enumerate(takeaways):
    y = Inches(1.4) + i * Inches(1.4)
    # Color bar
    add_rect(slide, Inches(0.4), y, Inches(0.1), Inches(1.1), color)
    add_text_box(slide, title, Inches(0.7), y + Inches(0.02),
                 Inches(4), Inches(0.4), font_size=15, bold=True, color=color)
    add_text_box(slide, desc, Inches(0.7), y + Inches(0.4),
                 Inches(12), Inches(0.7), font_size=12, color=CISCO_DARK_GRAY)


# ═══════════════════════════════════════════════════════════════════════════
# SLIDE 15 — Q&A
# ═══════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank)
add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, CISCO_BLUE)
add_rect(slide, 0, Inches(6.3), SLIDE_W, Inches(1.2), CISCO_DARK_GRAY)
add_rect(slide, 0, Inches(6.25), SLIDE_W, Inches(0.07), CISCO_TEAL)

add_text_box(slide, "Questions?",
             Inches(0.8), Inches(2.5), Inches(11.5), Inches(1.0),
             font_size=54, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text_box(slide, "Thank you for attending!",
             Inches(0.8), Inches(4.0), Inches(11.5), Inches(0.6),
             font_size=22, color=CISCO_TEAL, align=PP_ALIGN.CENTER)
add_text_box(slide, "Cisco Systems  |  Security Business Group",
             Inches(0.8), Inches(6.4), Inches(8), Inches(0.38),
             font_size=12, color=RGBColor(0xAA, 0xAA, 0xAA))


# ── Save ──
OUTPUT = "SNA_Upgrade_Webinar_7.4.1_to_7.6.0.pptx"
prs.save(OUTPUT)
print(f"✅ Created: {OUTPUT}")
print(f"   Slides: {len(prs.slides)}")
print(f"   Versions covered: {', '.join(v['version'] for v in VERSIONS)}")
