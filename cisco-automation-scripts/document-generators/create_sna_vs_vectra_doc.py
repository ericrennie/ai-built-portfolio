#!/usr/bin/env python3
"""
Cisco SNA vs Vectra AI NDR — Competitive Analysis Word Document Generator
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page margins ──
for sec in doc.sections:
    sec.top_margin    = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin   = Cm(2.5)
    sec.right_margin  = Cm(2.5)

# ── Colour palette ──
CISCO_BLUE   = RGBColor(0x00, 0x46, 0x7F)
VECTRA_GREEN = RGBColor(0x00, 0x96, 0x6C)
HEADER_BG    = RGBColor(0x00, 0x46, 0x7F)
ALT_ROW      = RGBColor(0xE8, 0xF1, 0xF8)
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
DARK_GRAY    = RGBColor(0x33, 0x33, 0x33)
ORANGE_WARN  = RGBColor(0xC0, 0x55, 0x00)
GREEN_OK     = RGBColor(0x14, 0x69, 0x1A)

# ── Helpers ──
def set_cell_bg(cell, rgb: RGBColor):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    hex_color = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    tcPr.append(shd)

def cell_para(cell, text, bold=False, color=None, size=10,
              align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.paragraphs[0].clear()
    p   = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(text)
    run.bold      = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return p

def set_table_border(table, color="004067"):
    tbl    = table._tbl
    tblPr  = tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for name in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement(f'w:{name}')
        b.set(qn('w:val'),   'single')
        b.set(qn('w:sz'),    '4')
        b.set(qn('w:space'), '0')
        b.set(qn('w:color'), color)
        tblBorders.append(b)
    tblPr.append(tblBorders)

def section_heading(text, level=1):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.color.rgb = CISCO_BLUE if level == 1 else DARK_GRAY
    run.font.size = Pt(14 if level == 1 else 11)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after  = Pt(4)
    return p

def body_text(text, bold=False, color=None):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.bold      = bold
    run.font.size = Pt(10)
    if color:
        run.font.color.rgb = color
    p.paragraph_format.space_after = Pt(3)
    return p

def bullet(text, level=0, color=None):
    p   = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(10)
    if color:
        run.font.color.rgb = color
    p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    p.paragraph_format.space_after = Pt(2)
    return p

def callout_box(text, bg_color=ALT_ROW, text_color=DARK_GRAY, bold=False):
    tbl  = doc.add_table(rows=1, cols=1)
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, bg_color)
    cell_para(cell, text, bold=bold, color=text_color, size=10,
              align=WD_ALIGN_PARAGRAPH.LEFT)
    doc.add_paragraph()

def std_table(data, col_widths=None, header_bg=HEADER_BG):
    STRENGTH_COLORS = {
        'Advantage':  GREEN_OK,
        'Strong':     RGBColor(0x1A, 0x56, 0xDB),
        'Comparable': ORANGE_WARN,
        'Gap':        RGBColor(0x9B, 0x1C, 0x1C),
    }
    rows = len(data)
    cols = len(data[0])
    tbl  = doc.add_table(rows=rows, cols=cols)
    tbl.style     = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_border(tbl)
    default_widths = [Inches(2.0)] + [Inches(2.2)] * (cols - 1)
    widths = col_widths or default_widths

    for i, row in enumerate(tbl.rows):
        for j, cell in enumerate(row.cells):
            cell.width = widths[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            txt = data[i][j]
            is_hdr = (i == 0)
            is_lbl = (j == 0 and i > 0)
            bg     = ALT_ROW if i % 2 == 0 else WHITE

            if is_hdr:
                set_cell_bg(cell, header_bg)
                cell_para(cell, txt, bold=True, color=WHITE, size=10,
                          align=WD_ALIGN_PARAGRAPH.CENTER)
            elif is_lbl:
                set_cell_bg(cell, bg)
                cell_para(cell, txt, bold=True, color=CISCO_BLUE, size=9)
            else:
                set_cell_bg(cell, bg)
                c = STRENGTH_COLORS.get(txt, DARK_GRAY)
                cell_para(cell, txt, size=9, color=c if txt in STRENGTH_COLORS else None)
    doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ═══════════════════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Competitive Analysis')
r.bold = True; r.font.size = Pt(28); r.font.color.rgb = CISCO_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Cisco Secure Network Analytics\nvs. Vectra AI NDR')
r.bold = True; r.font.size = Pt(18); r.font.color.rgb = DARK_GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('April 2026  |  Confidential  |  For Internal Use Only')
r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# 1 — EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════════════════
section_heading('1  Executive Summary')
body_text(
    'This document provides a comprehensive competitive analysis between Cisco Secure Network Analytics '
    '(SNA, formerly Stealthwatch) and Vectra AI\'s Network Detection and Response (NDR) platform. '
    'Both solutions compete in the NDR market, which Gartner estimates will reach $3.3B by 2027. '
    'While Vectra AI has built its brand around AI-first cloud-native NDR, Cisco SNA offers deep '
    'network telemetry analytics backed by the broadest security ecosystem in the industry.'
)
body_text(
    'Key takeaway: Cisco SNA wins on-premises visibility depth, flow-based scalability, encrypted '
    'traffic analytics, and ecosystem integration within Cisco environments. Vectra AI competes on '
    'AI-driven alert reduction, cloud/identity coverage breadth, and SaaS delivery simplicity.'
)

# ═══════════════════════════════════════════════════════════════════════════
# 2 — PRODUCT OVERVIEWS
# ═══════════════════════════════════════════════════════════════════════════
section_heading('2  Product Overviews')

section_heading('2.1  Cisco Secure Network Analytics (SNA)', level=2)
body_text(
    'Cisco Secure Network Analytics is an enterprise-class NDR platform that leverages NetFlow/IPFIX, '
    'sFlow, NVM, Zeek, and syslog telemetry to provide comprehensive network visibility, behavioral '
    'analytics, and threat detection. Version 7.6.0 (latest) introduces M8 hardware support, '
    'IPv6 for Data Nodes, and enhanced certificate management.'
)
bullet('Multi-layer ML engine with ~100 security heuristics for behavioral modeling')
bullet('Encrypted Traffic Analytics (ETA) — unique ability to detect threats inside encrypted flows without decryption')
bullet('Data Store architecture scales to 48 Data Nodes, sustaining up to 3 million FPS')
bullet('Native ISE and Cisco XDR integration for automated quarantine and cross-domain response')
bullet('Detection Packs (signature-based Findings) for rapid threat updates')
bullet('Deployment: On-premises (M6/M8 hardware or virtual appliances)')
bullet('Licensing: FPS-based Cisco Smart License tiers')

section_heading('2.2  Vectra AI NDR', level=2)
body_text(
    'Vectra AI is a cloud-native, AI-first NDR platform that covers network, identity, cloud (AWS/Azure), '
    'and SaaS (M365/Copilot) attack surfaces. Named a Leader in the 2025 Gartner Magic Quadrant for NDR. '
    'Founded in 2012, Vectra holds 36 AI/ML patents and claims 2,000+ customers.'
)
bullet('150+ AI/ML models with Attack Signal Intelligence™ for behavioral threat detection')
bullet('AI Triage → AI Stitching → AI Prioritization pipeline reduces 150K events to ~5 actionable alerts')
bullet('Covers network, identity (AD/Entra ID), cloud (AWS/Azure), and SaaS (M365) in one platform')
bullet('>90% coverage of relevant MITRE ATT&CK techniques')
bullet('MXDR managed services available for outsourced detection and response')
bullet('Deployment: SaaS-delivered platform with on-premises sensors')
bullet('Licensing: Subscription-based (per entity/IP), tiered packages')

# ═══════════════════════════════════════════════════════════════════════════
# 3 — DETECTION & ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════
section_heading('3  Detection & Analytics — Pros and Cons')

section_heading('3.1  Cisco SNA — Detection Strengths', level=2)
bullet('Encrypted Traffic Analytics (ETA): Detects malware, C2, and data exfiltration inside TLS/SSL '
       'without decryption — a unique Cisco-only capability leveraging IDP, SPLT, and byte distribution metadata', color=GREEN_OK)
bullet('Flow-based scalability: NetFlow/IPFIX telemetry from existing infrastructure (routers, switches, firewalls) '
       'provides network-wide visibility without deploying packet-capture sensors at every segment', color=GREEN_OK)
bullet('Behavioral modeling: Multi-layer ML with ~100 security heuristics profiles entities over time; '
       'detects slow-and-low attacks, insider threats, and policy violations', color=GREEN_OK)
bullet('Detection Packs: Signature-based "Findings" complement behavioral analytics for known threat indicators, '
       'updated regularly via Cisco Talos intelligence', color=GREEN_OK)
bullet('Data Store long-term retention: Up to 48 Data Nodes storing months of telemetry for forensic investigation', color=GREEN_OK)

section_heading('3.2  Cisco SNA — Detection Limitations', level=2)
bullet('No native cloud workload detection (AWS/Azure/GCP) — requires Cisco Multicloud Defense or XDR for cloud coverage', color=ORANGE_WARN)
bullet('No native identity/SaaS detection (Entra ID, M365) — relies on ISE and XDR ecosystem', color=ORANGE_WARN)
bullet('Alert tuning requires analyst expertise; no "AI triage" auto-suppression like Vectra', color=ORANGE_WARN)
bullet('L7 application decoding limited compared to full packet inspection solutions', color=ORANGE_WARN)

section_heading('3.3  Vectra AI — Detection Strengths', level=2)
bullet('AI-first alert reduction: 150K events → 50K (AI Triage) → 1K (AI Stitching) → 5 alerts (AI Prioritization) — '
       'dramatically reduces SOC analyst fatigue', color=GREEN_OK)
bullet('Cross-domain correlation: Stitches behaviors across network + identity + cloud + SaaS into unified attack narratives', color=GREEN_OK)
bullet('Identity threat detection: Monitors Active Directory, Entra ID, and M365 for credential abuse, privilege escalation', color=GREEN_OK)
bullet('Cloud-native coverage: AWS, Azure, M365, and Copilot for M365 detections built-in', color=GREEN_OK)
bullet('100+ behavioral detections mapped to MITRE ATT&CK with >90% technique coverage', color=GREEN_OK)

section_heading('3.4  Vectra AI — Detection Limitations', level=2)
bullet('No encrypted traffic analytics — cannot inspect TLS/SSL without decryption or proxy', color=ORANGE_WARN)
bullet('Requires packet mirroring sensors; cannot leverage existing NetFlow/IPFIX from infrastructure', color=ORANGE_WARN)
bullet('Limited flow-based scalability — sensor-dependent architecture constrains large campus/WAN deployments', color=ORANGE_WARN)
bullet('SaaS dependency — on-premises-only environments cannot use the platform without cloud connectivity', color=ORANGE_WARN)
bullet('No Data Store-equivalent long-term telemetry retention for forensics', color=ORANGE_WARN)

# ═══════════════════════════════════════════════════════════════════════════
# 4 — INTEGRATION & ECOSYSTEM
# ═══════════════════════════════════════════════════════════════════════════
section_heading('4  Integration & Ecosystem — Pros and Cons')

section_heading('4.1  Cisco SNA — Integration Strengths', level=2)
bullet('ISE pxGrid integration: Automated quarantine, SGT assignment, and user/device context enrichment', color=GREEN_OK)
bullet('Cisco XDR: Native cross-domain correlation with Secure Endpoint, Umbrella, Firepower, Email Security', color=GREEN_OK)
bullet('Infrastructure telemetry: Leverages telemetry from Cisco and third-party routers/switches/firewalls — '
       'no additional sensor hardware needed in Cisco-shop environments', color=GREEN_OK)
bullet('SIEM/SOAR: Syslog, eStreamer API, and REST API integrations with Splunk, IBM QRadar, ServiceNow', color=GREEN_OK)
bullet('Cisco SecureX (legacy) and XDR unified dashboard provide single-pane-of-glass across Cisco portfolio', color=GREEN_OK)

section_heading('4.2  Cisco SNA — Integration Limitations', level=2)
bullet('Strongest value in Cisco-heavy environments; less differentiated in multi-vendor shops without Cisco switches/routers', color=ORANGE_WARN)
bullet('No native EDR/XDR from non-Cisco vendors (CrowdStrike, SentinelOne) built into the platform', color=ORANGE_WARN)

section_heading('4.3  Vectra AI — Integration Strengths', level=2)
bullet('Broad third-party ecosystem: CrowdStrike, SentinelOne, Microsoft Defender, Palo Alto Cortex XSOAR, '
       'Fortinet, Check Point, Juniper firewalls', color=GREEN_OK)
bullet('SIEM integrations: Splunk, CrowdStrike Falcon Next-Gen SIEM, Google SecOps, Elastic, IBM QRadar, Microsoft Sentinel', color=GREEN_OK)
bullet('EDR response actions: Isolate hosts via CrowdStrike/SentinelOne/Microsoft Defender directly from Vectra console', color=GREEN_OK)
bullet('Packet broker support: Gigamon, Endace, Keysight, cPacket for flexible sensor deployment', color=GREEN_OK)

section_heading('4.4  Vectra AI — Integration Limitations', level=2)
bullet('No native network infrastructure telemetry — cannot leverage router/switch NetFlow without additional sensors', color=ORANGE_WARN)
bullet('No equivalent to ISE/pxGrid for network access control automation', color=ORANGE_WARN)
bullet('Vendor-agnostic but lacks the depth of a unified security portfolio (no firewall, endpoint, email, DNS in-house)', color=ORANGE_WARN)

# ═══════════════════════════════════════════════════════════════════════════
# 5 — THREAT COVERAGE COMPARISON
# ═══════════════════════════════════════════════════════════════════════════
section_heading('5  Threat Coverage Comparison')

std_table([
    ['Threat Category', 'Cisco SNA', 'Vectra AI', 'Edge'],
    ['Encrypted traffic threats (C2, exfil in TLS)', 'ETA — detects without decryption', 'Requires decryption/proxy', 'Cisco SNA'],
    ['Lateral movement', 'Behavioral ML + NetFlow analysis', 'AI detections + identity stitching', 'Comparable'],
    ['Ransomware', 'Behavioral anomaly + Detection Packs', 'AI behavioral detections', 'Comparable'],
    ['Insider threat', 'Entity modeling + policy violations', 'AI behavioral detections', 'Cisco SNA'],
    ['Identity-based attacks (Kerberoasting, Golden Ticket)', 'Via ISE integration', 'Native identity detections', 'Vectra AI'],
    ['Cloud workload attacks (AWS/Azure)', 'Via Multicloud Defense', 'Native cloud detections', 'Vectra AI'],
    ['SaaS attacks (M365, Copilot abuse)', 'Not covered natively', 'Native SaaS detections', 'Vectra AI'],
    ['Command & Control beaconing', 'ETA + behavioral analysis', 'AI behavioral detections', 'Cisco SNA'],
    ['Data exfiltration', 'Flow volume anomaly + ETA', 'AI behavioral detections', 'Cisco SNA'],
    ['DNS-based attacks', 'Via Umbrella integration', 'Network packet analysis', 'Comparable'],
    ['Supply chain / Living-off-the-Land', 'Behavioral + Talos intel', 'AI behavioral detections', 'Comparable'],
    ['OT/ICS environment visibility', 'NetFlow from OT switches', 'Sensor-based but limited OT focus', 'Cisco SNA'],
], col_widths=[Inches(2.0), Inches(2.0), Inches(1.8), Inches(1.0)])

# ═══════════════════════════════════════════════════════════════════════════
# 6 — DEPLOYMENT & OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════
section_heading('6  Deployment & Operations')

std_table([
    ['Attribute', 'Cisco SNA', 'Vectra AI'],
    ['Deployment model', 'On-premises (HW or VE)', 'SaaS + on-prem sensors'],
    ['Hardware options', 'M6/M8 appliances (SMC, FC, DN, FP)', 'Virtual sensors only'],
    ['Virtual deployment', 'KVM, VMware ESXi, AWS AMI', 'KVM, VMware, Hyper-V, AWS/Azure'],
    ['Scalability', 'Data Store: up to 48 DNs, 3M FPS', 'Sensor-based; vendor-managed cloud backend'],
    ['Data retention', 'Months of flow telemetry in Data Store', 'Limited on-platform; export to SIEM'],
    ['Sensor requirements', 'None (uses NetFlow from infra)', 'Packet mirror sensors at each segment'],
    ['Management console', 'SMC (on-prem appliance/VE)', 'Cloud-hosted SaaS dashboard'],
    ['Air-gapped support', 'Full on-premises deployment', 'Not supported (requires cloud)'],
    ['High availability', 'SMC HA pair + Data Store replication', 'Cloud-native HA'],
    ['Update mechanism', 'Manual or Smart Net download', 'Automatic SaaS updates'],
    ['RBAC', 'Local + LDAP/AD/SAML', 'SSO/SAML + role-based'],
    ['Time to deploy', '1–3 days (HW) / hours (VE)', 'Hours (sensor) + SaaS onboarding'],
])

# ═══════════════════════════════════════════════════════════════════════════
# 7 — PRICING & LICENSING
# ═══════════════════════════════════════════════════════════════════════════
section_heading('7  Pricing & Licensing')

body_text(
    'Note: Exact pricing varies by deal size, term, and negotiation. The following reflects general '
    'market positioning and publicly available guidance.'
)

std_table([
    ['Attribute', 'Cisco SNA', 'Vectra AI'],
    ['Licensing model', 'FPS-based Cisco Smart License tiers', 'Subscription per entity/IP count'],
    ['License tiers', 'Essentials / Advantage / Premier', 'Essentials / Premium / Premium Plus'],
    ['Hardware cost', 'Included in appliance purchase (CapEx)', 'No hardware (SaaS); sensor VE only'],
    ['Subscription term', '1, 3, or 5-year terms', '1, 2, or 3-year terms'],
    ['MXDR/managed services', 'Via Cisco XDR + partner SOC', 'Vectra MXDR (included in Premium Plus)'],
    ['TCO advantage', 'Lower for Cisco-shop (leverages existing infra)', 'Lower initial cost; higher at scale'],
    ['EA/bundle discounts', 'Cisco EA / Security Choice bundle', 'Volume discounts; partner pricing'],
    ['Renewal model', 'Smart License auto-renewal', 'Annual subscription renewal'],
])

callout_box(
    'TCO Insight: In Cisco infrastructure environments, SNA leverages existing NetFlow-capable switches and '
    'routers — eliminating the need for dedicated packet-capture sensors at every segment. This can reduce '
    'sensor hardware/OpEx costs by 40–60% compared to Vectra\'s sensor-dependent model.',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK, bold=True
)

# ═══════════════════════════════════════════════════════════════════════════
# 8 — SUMMARY SCORECARD
# ═══════════════════════════════════════════════════════════════════════════
section_heading('8  Summary Scorecard')

std_table([
    ['Capability', 'Cisco SNA', 'Vectra AI', 'Winner'],
    ['Encrypted traffic detection', '★★★★★', '★★☆☆☆', 'Cisco SNA'],
    ['Behavioral analytics', '★★★★☆', '★★★★★', 'Vectra AI'],
    ['AI-driven alert reduction', '★★★☆☆', '★★★★★', 'Vectra AI'],
    ['Network flow scalability', '★★★★★', '★★★☆☆', 'Cisco SNA'],
    ['Cloud detection (AWS/Azure)', '★★☆☆☆', '★★★★★', 'Vectra AI'],
    ['Identity/SaaS detection', '★★☆☆☆', '★★★★★', 'Vectra AI'],
    ['On-premises deployment', '★★★★★', '★★★☆☆', 'Cisco SNA'],
    ['Air-gapped environments', '★★★★★', '★☆☆☆☆', 'Cisco SNA'],
    ['Ecosystem integration (Cisco)', '★★★★★', '★★☆☆☆', 'Cisco SNA'],
    ['Ecosystem integration (multi-vendor)', '★★★☆☆', '★★★★★', 'Vectra AI'],
    ['Data retention / forensics', '★★★★★', '★★☆☆☆', 'Cisco SNA'],
    ['Time to value', '★★★☆☆', '★★★★★', 'Vectra AI'],
    ['MITRE ATT&CK coverage', '★★★★☆', '★★★★★', 'Vectra AI'],
    ['OT/ICS visibility', '★★★★☆', '★★☆☆☆', 'Cisco SNA'],
    ['TCO (Cisco environment)', '★★★★★', '★★★☆☆', 'Cisco SNA'],
    ['TCO (non-Cisco environment)', '★★★☆☆', '★★★★☆', 'Vectra AI'],
    ['Managed detection (MXDR)', '★★★☆☆', '★★★★☆', 'Vectra AI'],
], col_widths=[Inches(2.2), Inches(1.2), Inches(1.2), Inches(1.2)])

callout_box(
    'Scorecard Result: Cisco SNA leads in 8 categories (encrypted traffic, flow scale, on-prem, air-gap, '
    'Cisco ecosystem, forensics, OT, TCO in Cisco shops). Vectra AI leads in 10 categories (AI analytics, '
    'alert reduction, cloud, identity/SaaS, multi-vendor, time-to-value, MITRE, TCO in non-Cisco, MXDR). '
    'The winner depends heavily on the customer\'s infrastructure composition.',
    bg_color=ALT_ROW, text_color=CISCO_BLUE, bold=True
)

# ═══════════════════════════════════════════════════════════════════════════
# 9 — BATTLECARD: SNA COMPETITIVE ADVANTAGES vs VECTRA AI
# ═══════════════════════════════════════════════════════════════════════════
section_heading('9  SNA Competitive Advantages — Battlecard vs Vectra AI')

body_text('Use these talking points when competing against Vectra AI NDR:', bold=True, color=CISCO_BLUE)

section_heading('9.1  Encrypted Traffic Analytics (ETA)', level=2)
callout_box(
    '"Only Cisco can detect threats INSIDE encrypted traffic without decryption. '
    'Vectra requires you to either decrypt traffic (adding latency and privacy risk) or remain blind to encrypted threats. '
    'With 90%+ of enterprise traffic now encrypted, this is not optional."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.2  Zero-Sensor Architecture', level=2)
callout_box(
    '"Cisco SNA uses NetFlow/IPFIX from your existing routers, switches, and firewalls — no additional '
    'packet-capture sensors to deploy, power, rack, and maintain. Vectra requires dedicated sensors at every '
    'network segment. In a 50-site campus, that\'s 50+ sensors vs. zero for SNA."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.3  Data Store Scalability & Forensics', level=2)
callout_box(
    '"The SNA Data Store scales to 48 Data Nodes and 3 million FPS with months of telemetry retention. '
    'Vectra has no equivalent long-term storage — they rely on exporting to your SIEM, adding cost and complexity. '
    'When the CISO asks \'Show me what happened 90 days ago,\' SNA delivers."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.4  Cisco Ecosystem Synergy', level=2)
callout_box(
    '"SNA + ISE + XDR creates an automated detect-and-respond loop: SNA detects the threat, ISE quarantines '
    'the endpoint, XDR correlates across email, endpoint, DNS, and cloud. No other NDR vendor can match this '
    'depth of integration with network access control."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.5  Air-Gapped & Sovereign Environments', level=2)
callout_box(
    '"Vectra requires cloud connectivity — full stop. For defense, government, critical infrastructure, '
    'and regulated industries that mandate air-gapped or on-premises-only deployments, Vectra is not an option. '
    'SNA deploys fully on-premises with zero cloud dependency."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.6  OT/ICS Visibility', level=2)
callout_box(
    '"SNA monitors OT/ICS networks using NetFlow from existing OT switches. Vectra has limited OT focus '
    'and requires deploying sensors into sensitive OT segments. In manufacturing, utilities, and critical '
    'infrastructure, SNA provides visibility without adding attack surface to the OT network."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.7  Handling Vectra\'s "AI" Objections', level=2)
body_text('When Vectra claims superior AI, counter with:', bold=True)
bullet('SNA\'s ML engine has been refined over 10+ years (since Lancope founding in 2000); Cisco acquired and scaled it in 2015')
bullet('SNA uses multi-layer ML with ~100 security heuristics — not just anomaly detection but contextual behavioral analysis')
bullet('ETA itself IS AI/ML — it uses supervised ML models trained on millions of flow samples to classify encrypted traffic')
bullet('Detection Packs (Findings) add signature-based detections from Talos, the industry\'s largest threat intelligence team')
bullet('"AI model count" is a vanity metric. What matters is detection efficacy, false positive rate, and time to detection."')

# ═══════════════════════════════════════════════════════════════════════════
# 10 — BUSINESS BENEFITS OF CISCO SNA
# ═══════════════════════════════════════════════════════════════════════════
section_heading('10  Business Benefits of Cisco Secure Network Analytics')

section_heading('10.1  Operational Benefits', level=2)
bullet('Network-wide visibility from Day 1 using existing infrastructure telemetry — no new sensors')
bullet('Faster mean time to detect (MTTD) for encrypted threats that other NDR solutions miss entirely')
bullet('Data Store forensics enable rapid incident investigation with months of retained telemetry')
bullet('ISE integration automates quarantine response, reducing mean time to respond (MTTR) from hours to seconds')
bullet('Single vendor for network infrastructure + NDR + NAC + XDR reduces operational complexity')
bullet('Detection Packs provide continuous threat updates without software upgrades')
bullet('Supports compliance requirements (PCI-DSS, HIPAA, NIST) with flow-level audit trails')

section_heading('10.2  Financial Benefits', level=2)
bullet('Zero sensor hardware cost in Cisco environments — leverages existing NetFlow-capable infrastructure')
bullet('Cisco Enterprise Agreement (EA) bundling can reduce NDR cost by 30–50% vs. standalone Vectra subscription')
bullet('Lower OpEx: No sensor deployment, power, cooling, or maintenance across distributed sites')
bullet('Smart License flexibility: Scale FPS tiers as network grows without hardware forklift upgrades')
bullet('Data Store eliminates need for separate SIEM telemetry storage for network forensics')
bullet('Single vendor support (Cisco TAC) vs. multi-vendor support complexity with Vectra + EDR + SIEM')

# ═══════════════════════════════════════════════════════════════════════════
# 11 — WIN STRATEGY & RECOMMENDATIONS
# ═══════════════════════════════════════════════════════════════════════════
section_heading('11  Win Strategy & Recommendations')

body_text('Competitive positioning depends on the customer\'s environment:', bold=True)

section_heading('11.1  Where SNA Wins (Lead With)', level=2)
bullet('Cisco-heavy environments (Catalyst, Nexus, ASA, Firepower, ISE deployed)', color=GREEN_OK)
bullet('On-premises / air-gapped / sovereign requirements', color=GREEN_OK)
bullet('Large campus/WAN with 10+ sites (sensor cost avoidance)', color=GREEN_OK)
bullet('Encrypted traffic visibility as a primary use case', color=GREEN_OK)
bullet('Long-term forensic retention requirements (>30 days)', color=GREEN_OK)
bullet('OT/ICS environments where passive monitoring via NetFlow is preferred', color=GREEN_OK)
bullet('Cisco EA customers seeking bundled security value', color=GREEN_OK)

section_heading('11.2  Where Vectra Competes Strongly (Prepare For)', level=2)
bullet('Cloud-first / hybrid environments with heavy AWS/Azure/M365', color=ORANGE_WARN)
bullet('Customers prioritizing AI-driven alert reduction / SOC efficiency', color=ORANGE_WARN)
bullet('Multi-vendor network environments with no Cisco infrastructure', color=ORANGE_WARN)
bullet('Organizations seeking identity threat detection (AD/Entra ID)', color=ORANGE_WARN)
bullet('Customers wanting SaaS-delivered NDR with minimal on-prem footprint', color=ORANGE_WARN)

section_heading('11.3  Recommended Counter-Moves', level=2)
bullet('Lead with ETA demo: Show threat detection in encrypted traffic — Vectra cannot match this')
bullet('Quantify sensor cost: Calculate Vectra sensor count × cost for customer\'s site count vs. SNA zero-sensor model')
bullet('Show Data Store forensics: Walk through a 90-day investigation use case')
bullet('Demo ISE + SNA automated response: Show detect → quarantine in <60 seconds')
bullet('Position Cisco XDR: Counter Vectra\'s cross-domain story with Cisco\'s unified XDR portfolio')
bullet('Address the cloud gap honestly: Acknowledge cloud/identity gaps and position Cisco Multicloud Defense + XDR as the roadmap answer')
bullet('Bring Talos: Reference Talos threat intelligence depth (400+ researchers, largest commercial threat intel team)')

# ═══════════════════════════════════════════════════════════════════════════
# 12 — BOTTOM LINE
# ═══════════════════════════════════════════════════════════════════════════
section_heading('12  Bottom Line')

body_text(
    'Cisco Secure Network Analytics and Vectra AI NDR serve overlapping but distinct market segments. '
    'SNA is the strongest choice for organizations with Cisco infrastructure, on-premises requirements, '
    'encrypted traffic visibility needs, and large-scale distributed networks. Vectra AI is a formidable '
    'competitor in cloud-first, multi-vendor environments where AI-driven SOC efficiency and identity/SaaS '
    'detection are primary buying criteria.'
)
body_text(
    'The winning strategy for Cisco sellers is to lead with differentiated capabilities that Vectra cannot '
    'replicate — Encrypted Traffic Analytics, zero-sensor architecture, Data Store forensics, and the Cisco '
    'ecosystem flywheel (ISE + XDR + Talos). Address cloud/identity gaps transparently by positioning the '
    'broader Cisco Security portfolio. In Cisco-heavy environments, SNA\'s TCO advantage and ecosystem '
    'integration make it the clear winner.',
    bold=True, color=CISCO_BLUE
)

# ── Save ──
out = 'Cisco_SNA_vs_Vectra_AI_Competitive_Analysis.docx'
doc.save(out)
print(f'✅ Saved: {out}')
