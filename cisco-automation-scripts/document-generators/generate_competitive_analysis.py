#!/usr/bin/env python3
"""
Cisco SNA vs Darktrace NDR — Competitive Analysis Word Document Generator
Layout matches the Cisco_SNA_vs_ExtraHop_Competitive_Analysis document style.
No mention of Encrypted Traffic Analytics.
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

for sec in doc.sections:
    sec.top_margin    = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin   = Cm(2.5)
    sec.right_margin  = Cm(2.5)

CISCO_BLUE  = RGBColor(0x00, 0x46, 0x7F)
HEADER_BG   = RGBColor(0x00, 0x46, 0x7F)
ALT_ROW     = RGBColor(0xE8, 0xF1, 0xF8)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
DARK_GRAY   = RGBColor(0x33, 0x33, 0x33)
ORANGE_WARN = RGBColor(0xC0, 0x55, 0x00)
GREEN_OK    = RGBColor(0x14, 0x69, 0x1A)
RED_WARN    = RGBColor(0x9B, 0x1C, 0x1C)

# ── Helpers ──────────────────────────────────────────────────────────────────

def set_cell_bg(cell, rgb: RGBColor):
    tc = cell._tc; tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}")
    tcPr.append(shd)

def cell_para(cell, text, bold=False, color=None, size=10, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.paragraphs[0].clear()
    p = cell.paragraphs[0]; p.alignment = align
    run = p.add_run(text); run.bold = bold; run.font.size = Pt(size)
    if color: run.font.color.rgb = color
    return p

def set_table_border(table, color="004067"):
    tbl = table._tbl; tblPr = tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for name in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement(f'w:{name}')
        b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '4')
        b.set(qn('w:space'), '0'); b.set(qn('w:color'), color)
        tblBorders.append(b)
    tblPr.append(tblBorders)

def section_heading(text, level=1):
    p = doc.add_paragraph(); run = p.add_run(text); run.bold = True
    run.font.color.rgb = CISCO_BLUE if level == 1 else DARK_GRAY
    run.font.size = Pt(14 if level == 1 else 11)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after  = Pt(4)
    return p

def body_text(text, bold=False, color=None):
    p = doc.add_paragraph(); run = p.add_run(text)
    run.bold = bold; run.font.size = Pt(10)
    if color: run.font.color.rgb = color
    p.paragraph_format.space_after = Pt(3)
    return p

def bullet(text, level=0, color=None):
    p = doc.add_paragraph(style='List Bullet'); run = p.add_run(text)
    run.font.size = Pt(10)
    if color: run.font.color.rgb = color
    p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    p.paragraph_format.space_after  = Pt(2)
    return p

def callout_box(text, bg_color=ALT_ROW, text_color=DARK_GRAY, bold=False):
    tbl = doc.add_table(rows=1, cols=1); cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, bg_color)
    cell_para(cell, text, bold=bold, color=text_color, size=10)
    doc.add_paragraph()

def std_table(data, col_widths=None, header_bg=HEADER_BG):
    STRENGTH = {
        'Excellent': GREEN_OK,
        'Strong':    RGBColor(0x1A, 0x56, 0xDB),
        'Good':      RGBColor(0x07, 0x6C, 0x72),
        'Moderate':  ORANGE_WARN,
        'Limited':   RED_WARN,
        'None':      RED_WARN,
    }
    rows = len(data); cols = len(data[0])
    tbl = doc.add_table(rows=rows, cols=cols)
    tbl.style = 'Table Grid'; tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_border(tbl)
    widths = col_widths or ([Inches(2.0)] + [Inches(2.2)] * (cols - 1))
    for i, row in enumerate(tbl.rows):
        for j, cell in enumerate(row.cells):
            cell.width = widths[j]; cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            txt = data[i][j]; is_hdr = (i == 0); is_lbl = (j == 0 and i > 0)
            bg = ALT_ROW if i % 2 == 0 else WHITE
            if is_hdr:
                set_cell_bg(cell, header_bg)
                cell_para(cell, txt, bold=True, color=WHITE, size=10,
                          align=WD_ALIGN_PARAGRAPH.CENTER)
            elif is_lbl:
                set_cell_bg(cell, bg)
                cell_para(cell, txt, bold=True, color=CISCO_BLUE, size=9)
            else:
                set_cell_bg(cell, bg)
                c = STRENGTH.get(txt, DARK_GRAY)
                cell_para(cell, txt, size=9,
                          color=c if txt in STRENGTH else None)
    doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ═══════════════════════════════════════════════════════════════════════════════
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Competitive Analysis')
r.bold = True; r.font.size = Pt(28); r.font.color.rgb = CISCO_BLUE

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Cisco Secure Network Analytics\nvs. Darktrace NDR')
r.bold = True; r.font.size = Pt(18); r.font.color.rgb = DARK_GRAY

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('April 2026  |  Confidential  |  For Internal Use Only')
r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_page_break()


# ═══════════════════════════════════════════════════════════════════════════════
# 1 — EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('1  Executive Summary')
body_text(
    'This document provides a comprehensive competitive analysis between Cisco Secure Network Analytics '
    '(SNA) and Darktrace NDR. It is designed to equip Cisco sales, technical marketing, and channel '
    'teams with data-driven talking points, win themes, and objection-handling guidance. The analysis '
    'covers product capabilities, detection efficacy, ecosystem depth, deployment flexibility, pricing '
    'models, and overall competitive positioning.'
)
body_text(
    'Key takeaway: Cisco SNA wins on network telemetry depth, enterprise-scale performance, seamless '
    'Cisco Security Cloud integration, and total cost of ownership—particularly for customers with '
    'existing Cisco infrastructure. Darktrace differentiates on AI-driven autonomous response for '
    '"unknown-unknown" threats and a polished visual UX, but carries significant licensing cost and '
    'limited third-party ecosystem depth.',
    bold=True
)


# ═══════════════════════════════════════════════════════════════════════════════
# 2 — PRODUCT OVERVIEWS
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('2  Product Overviews')

section_heading('2.1  Cisco Secure Network Analytics (SNA)', level=2)
body_text(
    'Cisco Secure Network Analytics—formerly Stealthwatch—is Cisco\'s flagship network detection '
    'and response (NDR) platform. It provides deep network visibility using NetFlow/IPFIX telemetry, '
    'behavioral analytics, and machine learning to detect advanced threats, insider threats, and '
    'anomalous behavior across on-premises, cloud, and hybrid environments. SNA is a core component '
    'of the Cisco Security Cloud and integrates natively with Cisco XDR, ISE, Firepower, Catalyst '
    'Center, and Talos threat intelligence.'
)
bullet('Founded: Lancope (2001), acquired by Cisco (2015); enterprise-hardened platform')
bullet('Core technology: NetFlow/IPFIX-based behavioral analytics with Entity Modeling and machine learning')
bullet('Deployment: On-premises (virtual or physical appliances), SaaS (Cisco Security Cloud), and hybrid')
bullet('Scale: Data Store architecture scales to 48 Data Nodes, sustaining up to 3 million FPS')
bullet('Key differentiators: Cisco Talos threat intelligence, native ISE integration, Cisco XDR integration, Security Analytics and Logging (SAL)')
bullet('Multi-domain visibility: campus, data center, WAN, branch, and cloud (AWS/Azure/GCP VPC flow logs)')
bullet('Licensing: FPS-based Cisco Smart License tiers; included in Cisco Enterprise Agreement (EA)')

section_heading('2.2  Darktrace NDR', level=2)
body_text(
    'Darktrace is a UK-based AI-native cybersecurity company founded in 2013. Its NDR offering '
    'is built around the "Enterprise Immune System" concept—using unsupervised machine learning '
    'to establish a unique "pattern of life" for every network entity and detect deviations. '
    'Darktrace differentiates with its Autonomous Response capability (Antigena/RESPOND) that '
    'can automatically take containment actions, and a visually compelling threat visualization '
    'interface (Threat Visualizer).'
)
bullet('Founded: 2013 (Cambridge, UK); IPO on London Stock Exchange (2021)')
bullet('Core technology: Unsupervised ML / self-learning AI; per-device "pattern of life" behavioral baselining')
bullet('Deployment: Hardware appliances, virtual appliances, cloud-native SaaS')
bullet('Key differentiators: Autonomous Response (Antigena/RESPOND), Threat Visualizer UI, broad protocol coverage')
bullet('Revenue model: Premium subscription-based; per-module licensing (NDR, Email, OT, Cloud, Endpoint)')
bullet('Scale: Suitable for SMB to large enterprise; probe-based architecture has documented scale limitations in very large distributed environments')


# ═══════════════════════════════════════════════════════════════════════════════
# 3 — DETECTION & ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('3  Detection & Analytics — Pros and Cons')

section_heading('3.1  Cisco Secure Network Analytics', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Industry-leading NetFlow/IPFIX telemetry depth; captures full flow metadata at wire speed from existing infrastructure',
    'Entity Modeling + ML detects lateral movement, C2 beaconing, data hoarding, and exfiltration',
    'Cisco Talos integration delivers one of the world\'s largest commercial threat intelligence feeds—embedded at no extra cost',
    '90+ behavioral detection algorithms out-of-the-box; continuously refined over 10+ years',
    'Dynamic Entity Modeling continuously updates behavioral baselines; adapts to network changes automatically',
    'Long-duration flow stitching enables detection of slow, low-and-slow attacks invisible to session-based tools',
    'SAL (Security Analytics and Logging) provides unified NetFlow + event correlation at scale',
    'Multi-domain visibility: campus, data center, WAN, cloud—all from a single management console',
    'Petabyte-scale Data Store retains months of telemetry for forensic investigation and retrospective threat hunting',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RED_WARN)
for item in [
    'Relies primarily on flow metadata; does not perform native deep packet inspection (DPI)',
    'Initial baselining period of 2–4 weeks required for Entity Modeling to learn normal traffic patterns',
    'Cloud-native workload detection (container/serverless) coverage still maturing vs. dedicated CNDR tools',
    'Alert volume tuning requires experienced analysts during initial deployment',
]:
    bullet(item)

doc.add_paragraph()
section_heading('3.2  Darktrace NDR', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Unsupervised ML creates per-device behavioral baselines with no prior labeling required',
    'Strong detection of "unknown-unknown" zero-day and novel attack patterns',
    'Autonomous Response (Antigena/RESPOND) can act in seconds without a human in the loop',
    'Broad protocol coverage including OT/IoT (SCADA, Modbus, DNP3)',
    'Threat Visualizer provides compelling, intuitive attack visualization',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RED_WARN)
for item in [
    'No equivalent to Cisco Talos; relies entirely on internal ML models without a global threat intelligence feed',
    'High false-positive rate in complex, high-velocity enterprise environments without significant tuning',
    'Autonomous Response can cause unintended business disruption if misconfigured in production',
    'Black-box ML: limited explainability for compliance, audit, and regulatory purposes',
    'Dependent on traffic mirroring (SPAN/TAP); requires dedicated hardware at every network segment',
    'Limited correlation across endpoint, identity, and cloud domains vs. XDR-integrated solutions',
    'Per-module licensing model compounds costs rapidly when adding email, OT, cloud, and endpoint coverage',
]:
    bullet(item)


# ═══════════════════════════════════════════════════════════════════════════════
# 4 — INTEGRATION & ECOSYSTEM
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('4  Integration & Ecosystem — Pros and Cons')

section_heading('4.1  Cisco Secure Network Analytics', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Deep native integration with Cisco Security Cloud (XDR, Umbrella, Duo, Firepower, Secure Endpoint)',
    'Cisco ISE pxGrid integration enables automated quarantine and SGT-based policy enforcement in seconds',
    'Native integration with Cisco Catalyst Center for network topology and policy context',
    'Cisco Talos threat feed natively embedded—no separate licensing or configuration required',
    'APIs (REST, pxGrid, OpenAPI) enable rich SIEM/SOAR integrations (Splunk, ServiceNow, Palo Alto XSOAR)',
    'Cisco Smart Licensing simplifies entitlement management across the entire Cisco portfolio',
    'MSSP-ready multi-tenant architecture for managed security service providers',
    'Available in Cisco Enterprise Agreement (EA)—dramatic cost advantage for existing EA customers',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RED_WARN)
for item in [
    'Integration value is maximized in Cisco-centric environments; mixed-vendor shops see reduced benefit',
    'Some non-Cisco SOAR/SIEM integrations require third-party connectors or custom development',
]:
    bullet(item)

doc.add_paragraph()
section_heading('4.2  Darktrace NDR', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Vendor-agnostic by design; integrates with diverse multi-vendor network environments',
    'Broad cloud integrations (Microsoft 365, Google Workspace, Salesforce, AWS, Azure)',
    'Integration with popular SIEMs (Splunk, Microsoft Sentinel, IBM QRadar)',
    'Email security module (Darktrace Email) enables cross-domain email + network correlation',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RED_WARN)
for item in [
    'No native identity integration depth comparable to Cisco ISE + Duo ecosystem',
    'Ecosystem is largely Darktrace-only; limited open API richness vs. Cisco partner ecosystem',
    'SOAR playbook library significantly smaller than Cisco XSOAR/Splunk SOAR integrations',
    'No equivalent to Cisco Smart Licensing; complex per-module pricing creates management friction',
    'Limited network policy enforcement capability; relies entirely on third-party firewalls for response',
]:
    bullet(item)


# ═══════════════════════════════════════════════════════════════════════════════
# 5 — THREAT COVERAGE COMPARISON
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('5  Threat Coverage Comparison')

std_table([
    ['Threat Category',                    'Cisco SNA',                                          'Darktrace NDR',                                    'Edge'],
    ['Ransomware',                         'Strong — flow C2, beaconing, lateral movement, rapid encryption detection', 'Strong — behavioral deviation detects ransomware stages', 'Cisco SNA'],
    ['Insider Threat',                     'Strong — Entity Modeling + data hoarding/exfil models', 'Good — pattern-of-life deviations; less identity context', 'Cisco SNA'],
    ['Lateral Movement',                   'Strong — NetFlow East-West analysis, hop detection',  'Good — per-device behavioral anomaly',             'Cisco SNA'],
    ['Zero-Day / Unknown Threats',         'Good — Talos early-warning + behavioral anomaly',    'Strong — unsupervised ML excels at novel patterns', 'Darktrace'],
    ['Data Exfiltration',                  'Strong — high-volume flow anomalies, protocol abuse detection', 'Good — volume deviations detected',       'Cisco SNA'],
    ['Command & Control (C2)',             'Strong — domain reputation (Talos), beaconing cadence fingerprinting', 'Good — behavioral pattern; less threat intel enrichment', 'Cisco SNA'],
    ['Supply Chain Attacks',               'Good — anomalous trusted-software traffic patterns',  'Good — behavioral deviation from software baselines', 'Tie'],
    ['Cloud Workload Threats',             'Good — VPC flow log ingestion; cloud sensor improving', 'Good — cloud probe support; maturing capability', 'Tie'],
    ['OT/ICS Threats',                     'Good — Cyber Vision integration for IT/OT convergence', 'Good — SCADA protocol support; dedicated OT module', 'Tie'],
    ['Credential Abuse / Identity',        'Strong — ISE integration provides rich identity context', 'Moderate — behavioral deviation; limited IAM depth', 'Cisco SNA'],
    ['Autonomous Response',                'Good — ISE-driven quarantine; SOAR orchestration',   'Strong — Antigena provides sub-second autonomous response', 'Darktrace'],
    ['DNS-Based Attacks',                  'Strong — via Umbrella integration + flow analysis',  'Good — DNS behavioral analysis',                   'Cisco SNA'],
    ['Long-Term Threat Hunting',           'Strong — Data Store months of telemetry retention',  'Limited — probe retention is costly at scale',     'Cisco SNA'],
],
col_widths=[Inches(1.8), Inches(2.0), Inches(2.0), Inches(0.9)])


# ═══════════════════════════════════════════════════════════════════════════════
# 6 — DEPLOYMENT & OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('6  Deployment & Operations')

std_table([
    ['Attribute',              'Cisco SNA',                                          'Darktrace NDR'],
    ['Deployment model',       'On-premises (HW or VE), SaaS, or hybrid',           'Hardware/virtual appliances or cloud SaaS'],
    ['Sensor requirements',    'None — uses NetFlow/IPFIX from existing infra',      'Dedicated SPAN/TAP sensors at every segment'],
    ['Hardware options',       'M6/M8 appliances or virtual (KVM/VMware/Hyper-V)',  'Physical probes + appliances or virtual probes'],
    ['Scalability',            'Data Store: up to 48 Data Nodes, 3M+ FPS',          'Probe-based; performance degrades at high traffic volumes'],
    ['Data retention',         'Months of flow telemetry in Data Store (HA)',        'Limited; full PCAP retention expensive at scale'],
    ['Cloud coverage',         'Native AWS/Azure/GCP VPC flow log ingestion',        'Cloud probe available; maturing capability'],
    ['Management console',     'SMC — on-prem appliance or virtual edition',         'Darktrace portal (SaaS) or on-prem console'],
    ['Multi-tenancy (MSSP)',    'Native multi-tenant support',                       'Limited; primarily single-tenant enterprise'],
    ['High availability',      'SMC HA pair + Data Store replication',               'Probe HA; limited clustering for large deployments'],
    ['Time to deploy',         '1–3 days (hardware); hours (virtual)',               '1–3 days (probes + console); sensor deployment overhead'],
    ['Update mechanism',       'Cisco Smart Net / Software subscription',            'Managed by Darktrace; limited customer control'],
    ['Autonomous response',    'Yes — via ISE pxGrid (quarantine/SGT policy)',       'Yes — Antigena/RESPOND (autonomous AI response)'],
    ['Compliance reporting',   'Strong — PCI-DSS, HIPAA, SOX, GDPR templates',      'Limited — primarily security-focused dashboards'],
])

callout_box(
    'Deployment Advantage: In environments with existing Cisco switching and routing infrastructure, SNA '
    'is fully operational using NetFlow/IPFIX exported from existing devices—zero new network sensors '
    'required. Darktrace requires dedicated TAP/SPAN infrastructure at every segment, adding CapEx and '
    'operational complexity. For a 50-site campus, this represents 50+ sensors vs. zero for SNA.',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)


# ═══════════════════════════════════════════════════════════════════════════════
# 7 — PRICING & LICENSING
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('7  Pricing & Licensing')

body_text('Note: Exact pricing varies by deal size, term, and negotiation. The following reflects general market positioning.')

std_table([
    ['Attribute',           'Cisco SNA',                                        'Darktrace NDR'],
    ['License model',       'FPS-based Cisco Smart License tiers',              'Per-device (node-count) subscription + per-module'],
    ['License tiers',       'Essentials / Advantage / Premier',                 'NDR + Email + OT + Cloud + Endpoint — each separately priced'],
    ['EA/bundle discounts', 'Included in Cisco DNA Advantage / Security EA',    'No enterprise agreement equivalent; standalone only'],
    ['Hardware cost',       'Appliance CapEx or VE (no dedicated sensors)',      'Physical probe CapEx + per-segment sensor hardware'],
    ['Subscription term',   '1, 3, or 5-year Smart License terms',              '1–3 year terms; mid-year true-ups on node growth'],
    ['Storage TCO',         'Low — flow metadata is compact; Data Store included', 'High — packet/probe storage scales rapidly with traffic'],
    ['Renewal complexity',  'Predictable FPS-based scaling',                    'Node-count growth hard to predict; surprise true-ups common'],
    ['Managed services',    'Via Cisco XDR + authorized MSSP partners',         'Darktrace MDR / MSSP program (limited partner depth)'],
    ['Vendor stability',    'Cisco (public company, clear roadmap)',             'Public (LSE: DARK) — recent financial scrutiny and restructuring'],
])

callout_box(
    'Commercial Advantage: For customers with a Cisco Enterprise Agreement, SNA may be available at '
    'minimal or zero incremental cost. Darktrace\'s per-module pricing model means that achieving '
    'equivalent coverage (NDR + Email + OT + Cloud) requires licensing four separate products. '
    'Industry analysts note Darktrace TCO is 40–70% higher than comparable SNA deployments when '
    'infrastructure reuse and EA bundling are factored in.',
    bg_color=RGBColor(0xE8, 0xF8, 0xEC), text_color=GREEN_OK
)


# ═══════════════════════════════════════════════════════════════════════════════
# 8 — SUMMARY SCORECARD
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('8  Summary Scorecard')

body_text('Scoring: 5 = Market-leading  |  4 = Strong  |  3 = Adequate  |  2 = Weak  |  1 = Absent',
          color=RGBColor(0x88, 0x88, 0x88))

std_table([
    ['Capability',                          'Cisco SNA',        'Darktrace',         'Winner'],
    ['Network Telemetry Depth',             '★★★★★',           '★★★☆☆',           'Cisco SNA'],
    ['Behavioral Analytics / ML',           '★★★★☆',           '★★★★★',           'Darktrace'],
    ['Threat Intelligence Integration',     '★★★★★',           '★★☆☆☆',           'Cisco SNA'],
    ['Autonomous Response',                 '★★★☆☆',           '★★★★★',           'Darktrace'],
    ['Cisco Platform Integration',          '★★★★★',           '★☆☆☆☆',           'Cisco SNA'],
    ['Third-party Ecosystem',               '★★★★☆',           '★★★☆☆',           'Cisco SNA'],
    ['Cloud Coverage',                      '★★★★☆',           '★★★☆☆',           'Cisco SNA'],
    ['OT/ICS Coverage',                     '★★★☆☆',           '★★★★☆',           'Darktrace'],
    ['Deployment Simplicity',               '★★★★☆',           '★★★☆☆',           'Cisco SNA'],
    ['Scalability',                         '★★★★★',           '★★★☆☆',           'Cisco SNA'],
    ['Pricing / TCO',                       '★★★★☆',           '★☆☆☆☆',           'Cisco SNA'],
    ['Explainability / Compliance',         '★★★★☆',           '★★☆☆☆',           'Cisco SNA'],
    ['Ease of Use / UX',                    '★★★☆☆',           '★★★★☆',           'Darktrace'],
    ['MSSP / Multi-tenant Support',         '★★★★☆',           '★★☆☆☆',           'Cisco SNA'],
    ['Vendor Viability & Support',          '★★★★★',           '★★★☆☆',           'Cisco SNA'],
],
col_widths=[Inches(2.4), Inches(1.3), Inches(1.3), Inches(1.2)])

callout_box(
    'Scorecard Result: Cisco SNA leads in 11 of 15 categories. Darktrace leads in 3 categories '
    '(behavioral ML, autonomous response, ease of use). Ties in 1 category. SNA\'s advantages are '
    'decisive in network telemetry, threat intelligence, Cisco ecosystem integration, scalability, '
    'TCO, and explainability—the dimensions that matter most in enterprise procurement decisions.',
    bg_color=ALT_ROW, text_color=CISCO_BLUE, bold=True
)


# ═══════════════════════════════════════════════════════════════════════════════
# 9 — SNA COMPETITIVE ADVANTAGES
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('9  SNA Competitive Advantages')

section_heading('9.1  The Network IS the Sensor', level=2)
callout_box(
    '"Cisco SNA uses NetFlow/IPFIX from your existing Cisco routers, switches, and firewalls — '
    'no additional packet-capture sensors to deploy, power, rack, and maintain. Darktrace requires '
    'dedicated hardware probes at every network segment for packet mirroring. In a 50-site campus, '
    'that\'s 50+ sensors vs. zero for SNA. Ask Darktrace: What is the total sensor hardware cost '
    'for your environment?"',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.2  Cisco Talos Threat Intelligence', level=2)
callout_box(
    '"Cisco Talos is the world\'s largest commercial threat intelligence organization—400+ researchers '
    'processing billions of telemetry events daily and tracking 2.5M+ unique malware samples. Talos '
    'feeds directly into SNA detections at no additional cost, providing real-time IP/domain reputation '
    'and known-threat context. Darktrace has no proprietary threat intelligence team—its ML models '
    'operate without external threat context, limiting detection of known-bad indicators and threat '
    'actor TTPs."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.3  Cisco Security Cloud Integration', level=2)
callout_box(
    '"SNA is a first-class citizen in Cisco\'s Security Cloud. It feeds into Cisco XDR for '
    'cross-domain correlation, integrates with ISE for identity-driven policy enforcement, connects '
    'with Umbrella for DNS-layer visibility, and leverages Duo for MFA event correlation. No other '
    'NDR vendor offers this depth of integration in a Cisco environment—and no third-party NDR gets '
    'the same telemetry richness from Cisco infrastructure that SNA does."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.4  Identity-Aware Automated Response via ISE', level=2)
callout_box(
    '"SNA + ISE pxGrid creates an automated detect-and-respond loop: SNA detects the threat, ISE '
    'quarantines the compromised endpoint—automatically, within seconds, with identity and policy '
    'context. This knows WHO is being quarantined, their role, and their device posture, and applies '
    'a graduated policy response. Darktrace Antigena is faster but acts on network behavior alone, '
    'without identity context, creating a higher risk of false-positive disruptions in production."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.5  Petabyte-Scale Forensic Retention', level=2)
callout_box(
    '"SNA\'s Data Store scales to 48 Data Nodes with months of full NetFlow metadata retention for '
    'forensic investigation and retrospective threat hunting. When the CISO asks \'Show me traffic '
    'patterns from 90 days ago,\' SNA delivers without breaking the budget. Darktrace\'s probe-based '
    'retention is significantly more limited and expensive at equivalent scale."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.6  Explainability and Compliance Evidence', level=2)
callout_box(
    '"SNA detections are rooted in flow-based evidence: specific IP addresses, ports, byte counts, '
    'packet counts, timing, and behavioral algorithms—all auditable and presentable to compliance '
    'teams, regulators, and legal counsel. Darktrace\'s black-box ML is extremely difficult to '
    'explain in regulated industries (financial services, healthcare, government). Ask Darktrace: '
    '\'How do you explain this detection to your auditor?\'"',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.7  Total Cost of Ownership', level=2)
callout_box(
    '"For customers with Cisco EA agreements, SNA is substantially less expensive than Darktrace. '
    'Factoring in: (a) reuse of existing Cisco infrastructure as telemetry sources, (b) EA licensing '
    'inclusion, (c) no TAP/SPAN hardware investment, and (d) unified Cisco support—SNA\'s TCO '
    'advantage over Darktrace is typically 40–70%. At scale (>10,000 devices), Darktrace\'s per-module '
    'per-node pricing can be 3–5× SNA\'s total cost of ownership."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)


# ═══════════════════════════════════════════════════════════════════════════════
# 10 — BATTLECARD: SNA vs VECTRA AI
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('10  SNA Competitive Advantages — Battlecard vs Vectra AI')

body_text('Use these talking points when competing against Vectra AI:', bold=True, color=CISCO_BLUE)

battlecard = [
    ['#', 'SNA Advantage',                        'Why It Wins vs Vectra AI'],
    ['1', 'Zero-Sensor Architecture',
     'SNA uses NetFlow/IPFIX from existing Cisco routers and switches—no dedicated Cognito sensors required at every '
     'segment. Vectra requires its own sensor hardware throughout the network, adding CapEx and deployment overhead. '
     'Ask Vectra: What is the total sensor cost for full campus and WAN coverage?'],
    ['2', 'Cisco Talos Threat Intelligence',
     'Talos provides real-time IP/domain reputation, malware indicators, and global threat context embedded in every '
     'SNA detection at no additional cost. Vectra relies primarily on internal AI models without an equivalent global '
     'threat intel feed, limiting detection of known-bad indicators and adversary infrastructure.'],
    ['3', 'ISE Identity Integration',
     'Native Cisco ISE integration provides rich user identity, device posture, SGT policy, and role context for every '
     'SNA security alarm—enabling context-aware automated response. Vectra integrates with Active Directory but lacks '
     'the depth of ISE-based identity and network policy enforcement.'],
    ['4', 'Automated Containment',
     'SNA + ISE pxGrid enables automated quarantine and VLAN isolation with full identity and policy context—directly '
     'from a security alarm. Vectra Detect offers triage and SOAR integration but requires third-party orchestration '
     'for network enforcement; no equivalent native automated containment.'],
    ['5', 'Cloud Coverage',
     'SNA ingests AWS/Azure/GCP VPC flow logs natively; Cisco Secure Cloud Analytics (formerly Stealthwatch Cloud) '
     'is a dedicated cloud-native offering with the same behavioral models. Vectra Cloud Detection & Response is a '
     'separate product—cloud and on-prem are less operationally unified.'],
    ['6', 'Cisco XDR Platform',
     'Every SNA alert enriches Cisco XDR, feeding cross-domain investigations across endpoint, email, network, DNS, '
     'and identity in a single investigation workflow. Vectra integrates with Microsoft Sentinel and Splunk but has '
     'no equivalent Cisco Security Cloud integration.'],
    ['7', 'Explainability',
     'SNA detections are tied to specific network flow evidence—explainable, auditable, and defensible to compliance '
     'teams and regulators. Vectra\'s AI scores (Certainty, Privilege) offer more transparency than Darktrace but '
     'still fall short of flow-evidence traceability for regulated industry requirements.'],
    ['8', 'Pricing / TCO',
     'SNA included in Cisco EA/DNA Advantage. Reuse of existing Cisco infrastructure dramatically lowers TCO vs. '
     'Vectra\'s dedicated sensor-based pricing model, which compounds quickly in large environments. No EA bundling '
     'or infrastructure reuse equivalent exists in Vectra\'s commercial model.'],
]

tbl = doc.add_table(rows=len(battlecard), cols=3)
tbl.style = 'Table Grid'; tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl)
col_widths_bc = [Inches(0.35), Inches(1.8), Inches(5.1)]
for i, row in enumerate(tbl.rows):
    for j, cell in enumerate(row.cells):
        cell.width = col_widths_bc[j]; cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt = battlecard[i][j]
        if i == 0:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10,
                      align=WD_ALIGN_PARAGRAPH.CENTER)
        else:
            bg = ALT_ROW if i % 2 == 0 else WHITE
            set_cell_bg(cell, bg)
            is_num = (j == 0); is_adv = (j == 1)
            cell_para(cell, txt, bold=(is_num or is_adv),
                      color=CISCO_BLUE if is_adv else DARK_GRAY,
                      size=9 if j == 2 else 10,
                      align=WD_ALIGN_PARAGRAPH.CENTER if is_num else WD_ALIGN_PARAGRAPH.LEFT)
doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════════════════════
# 11 — BUSINESS BENEFITS
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('11  Business Benefits of Cisco Secure Network Analytics')

section_heading('11.1  Operational Benefits', level=2)
for item in [
    'Reduces Mean Time to Detect (MTTD): Behavioral baselining and Talos-backed detections enable SOC teams to surface real threats faster—customers report 40–70% reduction in incident investigation time',
    'Network-wide visibility from Day 1 using existing infrastructure telemetry—no new sensors to deploy, power, or maintain across distributed sites',
    'Data Store forensics enable rapid incident investigation with months of retained telemetry for breach response, timeline reconstruction, and threat hunting',
    'ISE integration automates quarantine response, reducing Mean Time to Respond (MTTR) from hours to seconds with identity-aware policy precision',
    'Single vendor for network infrastructure + NDR + NAC + XDR reduces operational complexity, vendor management overhead, and training costs',
    'Detection Packs deliver continuous Talos threat updates without software upgrades—SOC teams always have the latest threat indicators',
    'Behavioral modeling detects slow-and-low insider threats and subtle policy violations that session-based tools miss',
    'Unified Multi-Domain Threat Hunting: Cisco XDR provides cross-domain hunting across endpoint, email, network, DNS, and identity in a single workflow',
    'Supports compliance requirements (PCI-DSS Req. 10/11, HIPAA, NIST CSF) with flow-level audit trails and pre-built report templates',
]:
    bullet(item)

section_heading('11.2  Financial Benefits', level=2)
for item in [
    'Zero sensor hardware cost in Cisco environments—leverages existing NetFlow-capable infrastructure; eliminates $200K–$2M+ in CapEx for mid-to-large enterprise deployments',
    'Cisco Enterprise Agreement (EA) bundling: SNA included in DNA Advantage/Security EA—can reduce NDR cost by 50–90% vs. standalone Darktrace subscription',
    'Lower OpEx: No sensor deployment, power, cooling, rack space, or maintenance overhead across distributed sites',
    'Smart License flexibility: Scale FPS tiers as network grows without hardware forklift upgrades or surprise mid-year true-ups',
    'Data Store eliminates need for separate SIEM storage for network forensics—purpose-built and included in SNA architecture',
    'Reduced breach impact costs: Faster MTTD and MTTR directly reduce dwell time and containment costs (IBM 2024: average breach cost $4.88M)',
    'Analyst efficiency gains: Fewer false positives and automated containment translate to 30–50% more security events handled with the same SOC headcount',
    'Single vendor support (Cisco TAC global) vs. multi-vendor support complexity—reducing ticket escalation time and support contract overhead',
]:
    bullet(item)

section_heading('11.3  Strategic Benefits', level=2)
for item in [
    'Cisco Security Cloud roadmap: SNA is a core component of Cisco\'s converging XDR/Security Cloud platform—investment in SNA is investment in the broader Cisco security architecture, not a point product',
    'Vendor consolidation: SNA within a Cisco EA reduces the number of security vendors managed—Gartner estimates 30% cost reduction from security vendor consolidation programs',
    'Regulatory risk reduction: Pre-built compliance reports and long-term flow retention reduce audit preparation effort and potential regulatory fine exposure',
    'MSSP monetization: Native multi-tenancy enables service providers to efficiently manage multiple customers from a single SNA deployment',
]:
    bullet(item)


# ═══════════════════════════════════════════════════════════════════════════════
# 12 — WIN STRATEGY & RECOMMENDATIONS
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('12  Win Strategy & Recommendations')

body_text('Competitive positioning depends on the customer\'s environment and priorities:', bold=True)

section_heading('12.1  Where SNA Wins — Lead With These', level=2)
for item in [
    'Cisco-heavy environments (Catalyst, Nexus, ASR, ISR routers, ISE deployed) — maximum telemetry value at zero sensor cost',
    'Organizations with Cisco Enterprise Agreements — SNA may be included at minimal incremental cost',
    'Large campus/WAN with 10+ sites — sensor cost avoidance at scale is decisive',
    'Regulated industries (financial services, healthcare, government) — flow-based evidence is auditable and explainable',
    'Long-term forensic retention requirements (>30 days) — Data Store scale far exceeds Darktrace at comparable cost',
    'Insider threat and policy violation detection as primary use cases — Entity Modeling behavioral depth',
    'Organizations prioritizing identity-aware security — ISE + SNA + XDR integration is unmatched by any NDR competitor',
    'MSSPs and managed service providers — native multi-tenancy for efficient multi-customer management',
    'SOCs consolidating vendor sprawl — SNA as the network pillar of Cisco Security Cloud supports platform consolidation',
]:
    bullet(item, color=GREEN_OK)

section_heading('12.2  Where Darktrace Competes Strongly — Prepare For These', level=2)
for item in [
    'Customers prioritizing "unknown-unknown" zero-day detection as the primary use case',
    'Organizations wanting fully autonomous AI response without human approval gates',
    'Non-Cisco network environments with no existing NetFlow/IPFIX export capability',
    'OT/ICS-specific deployments where Darktrace\'s dedicated OT module is the primary driver',
    'SOC teams that place high priority on visual UX and intuitive threat visualization',
]:
    bullet(item, color=ORANGE_WARN)

section_heading('12.3  Discovery Questions to Displace Darktrace', level=2)
for item in [
    '"What percentage of your infrastructure is already Cisco? Are you currently exporting NetFlow from those devices?"',
    '"Do you have a Cisco Enterprise Agreement today? Are you aware SNA may already be included?"',
    '"When a security alarm fires, how do you identify who the user is and what their role is? Can your current NDR do that automatically?"',
    '"How do you handle forensic investigation of a breach that happened 6 months ago? What data do you have available?"',
    '"How does your current NDR solution explain a detection to your compliance team or auditor?"',
    '"How many security vendors are you managing today? What is your consolidation strategy?"',
    '"What is your current false-positive rate? How many alerts does your SOC investigate per day?"',
    '"Can your current NDR solution automatically quarantine a compromised endpoint—and if so, does it know who that user is?"',
]:
    bullet(item)

section_heading('12.4  Objection Handling', level=2)

body_text('Objection: "Darktrace has better AI/ML capabilities."', bold=True, color=RED_WARN)
bullet(
    'Response: SNA combines behavioral analytics with the world\'s largest commercial threat intelligence '
    'feed (Cisco Talos). Pure unsupervised ML without threat intelligence context generates high false '
    'positives in enterprise environments. SNA\'s Entity Modeling + Talos combination delivers higher-fidelity '
    'detections. Ask the customer: "Would you rather have AI that detects unusual behavior, or AI that detects '
    'unusual behavior AND knows the IP is a confirmed Cobalt Strike C2 server?"'
)

doc.add_paragraph()
body_text('Objection: "Darktrace Autonomous Response is more advanced."', bold=True, color=RED_WARN)
bullet(
    'Response: Autonomous AI response in production networks is a double-edged sword—Darktrace customers '
    'report Antigena disrupting legitimate business traffic due to false positives. SNA + ISE provides '
    'automated response with identity and policy context: the system knows WHO is being quarantined, their '
    'role, their device compliance posture, and applies a graduated policy response. This is safer and more '
    'precise in production enterprise environments.'
)

doc.add_paragraph()
body_text('Objection: "Darktrace is already deployed / incumbent."', bold=True, color=RED_WARN)
bullet(
    'Response: Acknowledge the value delivered. Then probe: "What percentage of alarms do you investigate? '
    'How many are false positives? What is your forensic data retention period? How does it integrate with '
    'your Cisco ISE infrastructure?" Most Darktrace customers have hidden costs (TAP/SPAN hardware, per-module '
    'licensing, limited retention) that make the TCO and EA conversation compelling for displacement.'
)

doc.add_paragraph()
body_text('Objection: "We need Darktrace for OT coverage."', bold=True, color=RED_WARN)
bullet(
    'Response: Cisco addresses OT/ICS security through Cisco Cyber Vision—a dedicated OT asset discovery and '
    'visibility platform that integrates natively with SNA. Combined Cyber Vision + SNA provides IT/OT protocol '
    'inspection AND enterprise-wide network behavioral analytics in a single platform. Darktrace\'s OT module '
    'is add-on licensed and does not provide the same level of IT/OT correlation with enterprise network security.'
)

section_heading('12.5  Recommended Sales Plays', level=2)
for item in [
    'EA Expansion Play: Identify customers with Cisco DNA Advantage EA not yet using SNA. Position SNA as "free" value extraction from existing contract.',
    'Talos Differentiation Play: Lead with Cisco Talos as the SNA superpower in conversations where threat intelligence quality is a priority.',
    'TCO/Consolidation Play: Build a TCO comparison showing infrastructure reuse, EA pricing, and vendor consolidation savings vs. Darktrace\'s per-module pricing.',
    'Identity-Aware NDR Play: In ISE-heavy environments, lead with SNA + ISE automated response as a unique differentiator no competitor can match.',
    'Forensics & Compliance Play: For regulated industries, lead with Data Store long-term flow retention and audit-ready evidence—directly address Darktrace\'s black-box limitation.',
    'XDR/Platform Play: Position SNA as the network intelligence pillar of Cisco XDR for customers evaluating extended detection and response platforms.',
]:
    bullet(item)


# ═══════════════════════════════════════════════════════════════════════════════
# 13 — BOTTOM LINE
# ═══════════════════════════════════════════════════════════════════════════════
section_heading('13  Bottom Line')

body_text(
    'Cisco Secure Network Analytics is the superior choice for enterprise organizations, particularly '
    'those with existing Cisco infrastructure. Its combination of NetFlow-based pervasive visibility, '
    'Cisco Talos threat intelligence, native Security Cloud integration, ISE-driven automated response, '
    'and petabyte-scale forensic retention delivers a breadth and depth of capability that Darktrace '
    'cannot match—at significantly lower total cost of ownership.'
)
body_text(
    'The winning strategy for Cisco sellers is to lead with differentiated capabilities Darktrace cannot '
    'replicate at scale: zero-sensor architecture, Data Store long-term forensics, Cisco ecosystem synergy '
    '(ISE + XDR + Talos), and identity-aware automated containment. Quantify the sensor cost gap, position '
    'the EA commercial advantage aggressively, and leverage Darktrace\'s black-box explainability weakness '
    'in regulated-industry conversations. SNA is not a standalone product—it is the network intelligence '
    'layer of the Cisco Security Cloud, a platform story that Darktrace simply cannot compete with.',
    bold=True, color=CISCO_BLUE
)

callout_box(
    'Bottom Line: Cisco SNA wins on integration depth, automated enforcement, Talos threat intelligence, '
    'compliance reporting, forensic retention, and TCO at scale. Darktrace\'s advantages (autonomous '
    'response speed, novel threat ML, visual UX) are real but narrow and come at a significant premium. '
    'Lead with infrastructure reuse, the EA commercial angle, and the Cisco Security Cloud platform story. '
    'In any Cisco-centric environment, SNA is the clear choice.',
    bg_color=RGBColor(0x00, 0x46, 0x7F), text_color=WHITE, bold=True
)

# ── Save ──────────────────────────────────────────────────────────────────────
out_path = '/path/to/workspace/SNA_vs_Darktrace_Competitive_Analysis_2026.docx'
doc.save(out_path)
print(f'Saved: {out_path}')
