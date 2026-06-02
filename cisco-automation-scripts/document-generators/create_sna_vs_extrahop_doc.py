#!/usr/bin/env python3
"""
Cisco SNA vs ExtraHop Reveal(x) — Competitive Analysis Word Document Generator
Includes Huawei switch environment considerations and SNA competitive battlecard.
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for sec in doc.sections:
    sec.top_margin    = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin   = Cm(2.5)
    sec.right_margin  = Cm(2.5)

# ── Colour palette ────────────────────────────────────────────────────────────
CISCO_BLUE   = RGBColor(0x00, 0x46, 0x7F)
EH_TEAL      = RGBColor(0x00, 0x7A, 0x8A)   # ExtraHop teal
HEADER_BG    = RGBColor(0x00, 0x46, 0x7F)
ALT_ROW      = RGBColor(0xE8, 0xF1, 0xF8)
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY   = RGBColor(0xF5, 0xF5, 0xF5)
DARK_GRAY    = RGBColor(0x33, 0x33, 0x33)
ORANGE_WARN  = RGBColor(0xC0, 0x55, 0x00)
GREEN_OK     = RGBColor(0x14, 0x69, 0x1A)
HUAWEI_RED   = RGBColor(0xCF, 0x10, 0x2D)   # Huawei red for callout

# ── Helpers ───────────────────────────────────────────────────────────────────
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

def numbered(text, color=None):
    p   = doc.add_paragraph(style='List Number')
    run = p.add_run(text)
    run.font.size = Pt(10)
    if color:
        run.font.color.rgb = color
    p.paragraph_format.space_after = Pt(2)
    return p

def callout_box(text, bg_color=ALT_ROW, text_color=DARK_GRAY, bold=False):
    """Single-cell table used as a callout/highlight box."""
    tbl  = doc.add_table(rows=1, cols=1)
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, bg_color)
    cell_para(cell, text, bold=bold, color=text_color, size=10,
              align=WD_ALIGN_PARAGRAPH.LEFT)
    doc.add_paragraph()

def std_table(data, col_widths=None, header_bg=HEADER_BG,
              strength_col=None):
    """
    Renders a list-of-lists as a formatted table.
    Row 0 = header. Col 0 = label column (bold, blue).
    strength_col: column index to apply STRENGTH_COLORS mapping.
    """
    STRENGTH_COLORS = {
        'Excellent':                GREEN_OK,
        'Excellent (ETA)':          GREEN_OK,
        'Excellent (L7 decode)':    GREEN_OK,
        'Strong':                   RGBColor(0x1A, 0x56, 0xDB),
        'Good':                     RGBColor(0x07, 0x6C, 0x72),
        'Good (SNA Cloud)':         RGBColor(0x07, 0x6C, 0x72),
        'Moderate':                 ORANGE_WARN,
        'Limited':                  RGBColor(0x9B, 0x1C, 0x1C),
        'Partial':                  ORANGE_WARN,
        'Full':                     GREEN_OK,
        'None':                     RGBColor(0x9B, 0x1C, 0x1C),
        'Not applicable':           DARK_GRAY,
    }

    rows = len(data)
    cols = len(data[0])
    tbl  = doc.add_table(rows=rows, cols=cols)
    tbl.style     = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_border(tbl)

    default_widths = [Inches(1.8)] + [Inches(2.4)] * (cols - 1)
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
                if strength_col and j == strength_col:
                    c = STRENGTH_COLORS.get(txt, DARK_GRAY)
                    b = txt.startswith('Excellent')
                    cell_para(cell, txt, bold=b, color=c, size=9,
                              align=WD_ALIGN_PARAGRAPH.CENTER)
                else:
                    cell_para(cell, txt, size=9)
    doc.add_paragraph()


# ═════════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ═════════════════════════════════════════════════════════════════════════════
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Competitive Analysis')
r.bold = True
r.font.size = Pt(28)
r.font.color.rgb = CISCO_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Cisco Secure Network Analytics vs. ExtraHop Reveal(x)')
r.bold = True
r.font.size = Pt(18)
r.font.color.rgb = DARK_GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('March 2026  |  Confidential  |  For Internal Use Only')
r.font.size = Pt(11)
r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_paragraph()

callout_box(
    'IMPORTANT — This account includes Huawei switches due to political/procurement '
    'constraints. Key compatibility considerations and mitigation strategies are '
    'highlighted throughout this document and in Section 6.',
    bg_color=RGBColor(0xFF, 0xF0, 0xE0),
    text_color=ORANGE_WARN,
    bold=True
)

# ═════════════════════════════════════════════════════════════════════════════
# 1. SOLUTION OVERVIEW
# ═════════════════════════════════════════════════════════════════════════════
section_heading('1. Solution Overview')

std_table([
    ['',                   'Cisco Secure Network Analytics (SNA)', 'ExtraHop Reveal(x)'],
    ['Formerly Known As',  'Cisco Stealthwatch',                   'ExtraHop (no rebrand)'],
    ['Core Technology',    'NetFlow/IPFIX behavioral analytics + ML','Wire data (full packet) analytics + ML'],
    ['Data Source',        'Flow metadata (L3/L4)',                 'Packets / wire data (L2–L7)'],
    ['Detection Engine',   'Cognitive analytics + Cisco Talos TI', 'Unsupervised ML on real-time wire data'],
    ['Deployment Model',   'On-prem, virtual, SaaS (SNA Cloud)',   'On-prem (Enterprise) + Cloud (Reveal(x) 360)'],
    ['Target Market',      'Mid-to-large enterprise',              'Mid-to-large enterprise'],
    ['Vendor Ownership',   'Cisco Systems (public)',               'Bain Capital / Vista Equity (private, since 2021)'],
    ['Threat Intelligence','Cisco Talos (world-class, proprietary)','Third-party TI feeds (no proprietary TI)'],
    ['Huawei Compatibility','Partial (see Section 6)',             'Full (tap/SPAN-based, vendor-agnostic)'],
],
col_widths=[Inches(1.9), Inches(2.6), Inches(2.6)])

# ═════════════════════════════════════════════════════════════════════════════
# 2. DETECTION & ANALYTICS — PROS & CONS
# ═════════════════════════════════════════════════════════════════════════════
section_heading('2. Detection & Analytics — Pros & Cons')

section_heading('Cisco Secure Network Analytics', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Deep NetFlow/IPFIX behavioral analysis — leverages existing flow infrastructure already in most enterprise networks',
    'Cisco Talos threat intelligence (1M+ global sensors) feeds directly into detections — dramatically reduces false positives',
    'Entity modeling baselines behavior for users, hosts, applications, and subnets — strong insider threat detection',
    'Excellent east-west lateral movement detection at scale',
    'SNA Cloud extends identical policy and alerts natively to AWS, Azure, GCP VPC flow logs',
    'Cognitive analytics engine continuously refines behavioral baselines — less analyst tuning over time',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RGBColor(0x9B, 0x1C, 0x1C))
for item in [
    'Flow metadata only — no application payload visibility; limited Layer-7 protocol decode',
    'Detection accuracy degrades if network devices export incomplete or low-quality flows',
    'Threat hunting interface is less intuitive compared to ExtraHop Reveal(x)',
    'Novel/zero-day attack detection is moderate — less effective than packet-based tools for unknown attack patterns',
]:
    bullet(item)

doc.add_paragraph()
section_heading('ExtraHop Reveal(x)', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Wire data depth — full L2–L7 protocol decode; sees DNS queries, HTTP methods, database queries, SMB operations, and application payloads',
    'Vendor-agnostic — works with ANY network infrastructure (Cisco, Huawei, Juniper, Arista, Palo Alto) via SPAN/TAP; no device reconfiguration required',
    'Passive SSL/TLS decryption — with key material, can inspect encrypted sessions in full',
    'Real-time packet analysis enables very low time-to-detection',
    'Dual-purpose platform: security NDR AND network/application performance monitoring (NPM/APM) on one system',
    'Strong at detecting novel/zero-day attacks due to full payload visibility',
    'Excellent application-layer exfiltration detection — sees actual data being sent',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RGBColor(0x9B, 0x1C, 0x1C))
for item in [
    'No proprietary threat intelligence — relies entirely on third-party TI feeds; no equivalent to Cisco Talos',
    'Packet storage/retention is expensive at scale — full PCAP costs escalate rapidly with traffic volume',
    'Requires physical SPAN ports or network TAPs — complex physical deployment at scale, especially in distributed environments',
    'Private equity ownership (Bain Capital/Vista, 2021) — long-term roadmap and support continuity uncertain',
    'Detection-only platform — no native enforcement plane; response requires separate SOAR/SIEM integration',
    'Can generate high volumes of detections without careful tuning; alert fatigue risk',
    'SSL decryption requires key material deployment — operational overhead and potential privacy/legal considerations',
]:
    bullet(item)

# ═════════════════════════════════════════════════════════════════════════════
# 3. INTEGRATION & ECOSYSTEM
# ═════════════════════════════════════════════════════════════════════════════
section_heading('3. Integration & Ecosystem')

section_heading('Cisco Secure Network Analytics', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Native pxGrid integration with Cisco ISE — automatic quarantine/segmentation enforcement within seconds of detection',
    'Cisco XDR provides unified correlation across endpoint (Secure Endpoint), network (SNA), cloud (Umbrella), and identity (Duo)',
    'Deep native integration: Firepower/FTD, Secure Endpoint, Umbrella, Duo, SecureX',
    'Strong SIEM connectors — Splunk, Microsoft Sentinel, IBM QRadar (pre-built, supported)',
    'Available in Cisco Enterprise Agreements (EA) — dramatic cost advantage if customer has existing EA',
    'pxGrid ecosystem allows third-party security tools to participate in automated enforcement',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RGBColor(0x9B, 0x1C, 0x1C))
for item in [
    'Integration ROI is highest in all-Cisco environments — mixed environments (e.g. Huawei) reduce integration depth',
    'Cisco XDR platform is still maturing vs. established XDR players',
]:
    bullet(item)

doc.add_paragraph()
section_heading('ExtraHop Reveal(x)', level=2)
body_text('Pros:', bold=True, color=GREEN_OK)
for item in [
    'Vendor-agnostic SIEM/SOAR integration via syslog, REST API, and community connectors',
    'Strong CrowdStrike Falcon integration (joint GTM solution) for combined EDR + NDR',
    'Works equally well regardless of network vendor — no differentiation between Cisco and Huawei segments',
]:
    bullet(item)

body_text('Cons:', bold=True, color=RGBColor(0x9B, 0x1C, 0x1C))
for item in [
    'No enforcement plane — detection only; every response action requires a separate tool',
    'No equivalent to Cisco pxGrid automated quarantine — manual or SOAR-mediated response only',
    'Ecosystem is comparatively shallow — fewer out-of-the-box platform integrations',
    'Private equity ownership creates procurement, support, and long-term partnership risk',
]:
    bullet(item)

# ═════════════════════════════════════════════════════════════════════════════
# 4. THREAT COVERAGE
# ═════════════════════════════════════════════════════════════════════════════
section_heading('4. Threat Coverage Comparison')

std_table([
    ['Threat Type',                   'Cisco SNA',                  'ExtraHop Reveal(x)'],
    ['Lateral Movement',              'Strong',                      'Strong'],
    ['Encrypted Threats (TLS)',       'Strong',                      'Strong'],
    ['C2 Beaconing',                  'Strong',                      'Strong'],
    ['Insider Threat',                'Strong',                      'Strong'],
    ['Zero-Day / Novel Attacks',      'Moderate',                    'Strong'],
    ['Ransomware',                    'Strong',                      'Strong'],
    ['Data Exfiltration',             'Strong',                      'Excellent (L7 decode)'],
    ['DNS Tunneling',                 'Strong',                      'Excellent (L7 decode)'],
    ['Application-Layer Attacks',     'Moderate',                    'Excellent (L7 decode)'],
    ['Cloud / SaaS',                  'Good (SNA Cloud)',            'Good'],
    ['OT / ICS',                      'Limited',                     'Moderate'],
    ['East-West (Internal) Traffic',  'Strong',                      'Strong'],
],
col_widths=[Inches(2.2), Inches(2.1), Inches(2.1)],
strength_col=1)


# ═════════════════════════════════════════════════════════════════════════════
# 5. DEPLOYMENT & OPERATIONS
# ═════════════════════════════════════════════════════════════════════════════
section_heading('5. Deployment & Operations')

std_table([
    ['Category',                  'Cisco SNA',                                         'ExtraHop Reveal(x)'],
    ['Deployment Method',         'Flow export config on network devices',              'Passive SPAN/TAP — no device reconfiguration'],
    ['Time to Value',             'Days–weeks (faster in Cisco environments)',          '1–3 days once taps are physically in place'],
    ['Huawei Compatibility',      'Partial — see Section 6 for full details',          'Full — tap-based; vendor-agnostic'],
    ['Maintenance Overhead',      'Moderate — flow infrastructure management',         'Moderate — SPAN/TAP port upkeep at scale'],
    ['Scalability',               'Excellent — DS cluster scales to millions of fps',  'Good — packet processing is hardware-intensive'],
    ['Storage Cost at Scale',     'Low — flow metadata is compact',                    'High — packet storage costs scale rapidly'],
    ['On-Prem Hardware',          'SMC + Flow Collector + Data Store (virtual OK)',     'Sensors + Command Appliance (or cloud)'],
    ['Autonomous Response',       'Yes — via ISE pxGrid (quarantine/segment)',         'No — detection only; SOAR required for response'],
    ['Compliance Reporting',      'Strong (PCI-DSS, HIPAA, SOX, GDPR templates)',      'Limited — primarily security-focused dashboards'],
],
col_widths=[Inches(2.0), Inches(2.5), Inches(2.5)])

# ═════════════════════════════════════════════════════════════════════════════
# 6. HUAWEI SWITCH ENVIRONMENT — CRITICAL CONSIDERATIONS
# ═════════════════════════════════════════════════════════════════════════════
section_heading('6. Huawei Switch Environment — Critical Considerations')

callout_box(
    'This section is specific to the strategic account. The customer has Huawei switches '
    'in place for political/procurement reasons. The analysis below addresses how each '
    'solution performs in this mixed-vendor environment and provides SNA mitigation strategies.',
    bg_color=RGBColor(0xFF, 0xF0, 0xE0),
    text_color=ORANGE_WARN,
    bold=False
)

std_table([
    ['Consideration',                       'Cisco SNA',                                                    'ExtraHop Reveal(x)'],
    ['NetFlow/IPFIX export support',        'Huawei VRP supports NFv9 & IPFIX — SNA CAN ingest these',      'Not applicable — tap-based; no flow dependency'],
    ['Coverage quality from Huawei',        'Huawei flows may be less rich — some behavioral models degrade','No degradation — sees all wire data regardless'],
    ['Cisco Telemetry Broker (CTB)',        'CTB normalizes Huawei flows before SNA ingestion',              'Not applicable'],
    ['Flow Sensor workaround',              'Deploy Cisco Flow Sensors on Huawei segments — generates synthetic flow independently', 'Not needed'],
    ['SPAN/mirror from Huawei',             'Huawei switches support SPAN — Flow Sensors can consume this',  'Huawei SPAN feeds directly to ExtraHop sensors'],
    ['Net coverage verdict',               'Achievable with proper architecture via Flow Sensor + CTB',       'Full coverage — no gaps'],
],
col_widths=[Inches(2.1), Inches(2.45), Inches(2.45)])

section_heading('SNA Mitigation Architecture for Huawei Segments', level=2)
body_text('Recommended approach to close coverage gaps on Huawei switches:')

for i, item in enumerate([
    'Deploy Cisco Flow Sensors (hardware or virtual) on network segments containing Huawei switches — sensors generate NetFlow independently of the switch, removing dependency on Huawei flow export quality.',
    'Use Cisco Telemetry Broker (CTB) as a normalization and enrichment layer — CTB accepts flows from Huawei, Cisco, and third-party sources, normalizes them to a consistent format, and forwards to SNA Flow Collectors.',
    'Configure Huawei SPAN/mirroring to direct a copy of east-west traffic to Flow Sensors — this gives SNA full visibility without requiring Huawei to produce high-quality NetFlow.',
    'Position SNA\'s Talos threat intelligence and behavioral analytics as the primary detection controls on Huawei segments.',
], 1):
    numbered(item)

callout_box(
    'Talking Point — Address Huawei proactively: Do not let ExtraHop raise Huawei compatibility '
    'as a surprise objection. Lead with the mitigation architecture above, demonstrate that SNA '
    'covers Huawei environments via Flow Sensors + CTB. '
    'Customers respect transparency and a well-reasoned architecture more than hand-waving.',
    bg_color=RGBColor(0xE8, 0xF4, 0xFF),
    text_color=CISCO_BLUE
)

# ═════════════════════════════════════════════════════════════════════════════
# 7. PRICING & LICENSING
# ═════════════════════════════════════════════════════════════════════════════
section_heading('7. Pricing & Licensing')

std_table([
    ['Category',        'Cisco SNA',                                        'ExtraHop Reveal(x)'],
    ['License Model',   'Per-device or per-flow; EA-based bundling',        'Node-based (per managed device)'],
    ['Cost Level',      'Mid-to-high (EA reduces cost significantly)',       'High — premium pricing, especially at scale'],
    ['Enterprise Agreement', 'SNA included in Cisco Security EA — potentially zero incremental cost if EA already exists', 'No equivalent EA bundling available'],
    ['Storage TCO',     'Low — flow metadata is compact; DS storage is inexpensive', 'High — packet storage scales expensively with traffic volume'],
    ['Scaling Cost',    'Predictable flow-based scaling',                    'Packet storage + sensor licensing escalates rapidly'],
    ['Vendor Stability','Cisco (public company, clear roadmap)',             'Private equity (Bain/Vista) — exit strategy unknown'],
],
col_widths=[Inches(1.9), Inches(2.55), Inches(2.55)])

callout_box(
    'Commercial Advantage: If the customer has a Cisco Enterprise Agreement, SNA may be available '
    'at minimal or zero incremental cost. Engage the Cisco commercial team early to quantify this '
    'advantage. At scale (>10,000 monitored devices), ExtraHop\'s per-node packet storage costs '
    'can be 3–5× higher than SNA\'s total cost of ownership.',
    bg_color=RGBColor(0xE8, 0xF8, 0xEC),
    text_color=GREEN_OK
)

# ═════════════════════════════════════════════════════════════════════════════
# 8. SUMMARY SCORECARD
# ═════════════════════════════════════════════════════════════════════════════
section_heading('8. Summary Scorecard')

std_table([
    ['Category',                       'Cisco SNA',   'ExtraHop Reveal(x)'],
    ['Detection Accuracy',             '4 / 5',       '4 / 5'],
    ['Novel / Zero-Day Threat Detection','3 / 5',     '4 / 5'],
    ['Integration Ecosystem',          '5 / 5 *',     '3 / 5'],
    ['Autonomous Response',            '4 / 5',       '2 / 5 (detection only)'],
    ['Ease of Use / SOC UX',           '3 / 5',       '4 / 5'],
    ['Value for Money',                '5 / 5 *',     '3 / 5'],
    ['OT / IoT Coverage',              '2 / 5',       '3 / 5'],
    ['Cloud Coverage',                 '4 / 5',       '3 / 5'],
    ['Huawei Environment',             '3 / 5 **',    '5 / 5'],
    ['Compliance Reporting',           '4 / 5',       '2 / 5'],
    ['Vendor Stability',               '5 / 5',       '3 / 5'],
],
col_widths=[Inches(2.4), Inches(2.0), Inches(2.0)])

p = doc.add_paragraph()
r = p.add_run('* In environments with existing Cisco infrastructure or Cisco Enterprise Agreement')
r.font.size = Pt(8); r.italic = True; r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

p = doc.add_paragraph()
r = p.add_run('** With Flow Sensor + CTB mitigation architecture deployed on Huawei segments')
r.font.size = Pt(8); r.italic = True; r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 9. COMPETITIVE ADVANTAGES — SNA BATTLECARD
# ═════════════════════════════════════════════════════════════════════════════
section_heading('9. SNA Competitive Advantages — Battlecard vs ExtraHop')

battlecard = [
    ['#', 'SNA Advantage', 'Why It Wins vs ExtraHop'],
    ['1', 'Cisco Talos Threat Intelligence',
     '1M+ global sensors; feeds directly into SNA detections. ExtraHop has NO proprietary threat intelligence — relies on third-party feeds. Talos means fewer false positives and faster detection of known threats.'],
    ['2', 'Cisco ISE / pxGrid Automated Enforcement',
     'SNA can quarantine a compromised host via ISE in seconds — automatically, without human intervention. ExtraHop is detection-only; response always requires a separate tool and human approval.'],
    ['3', 'Cisco XDR Unified Platform',
     'Correlates SNA network alerts with endpoint (Secure Endpoint), cloud (Umbrella), and identity (Duo) in a single XDR platform. ExtraHop covers network only — no cross-domain correlation.'],
    ['4', 'Enterprise Agreement / EA Pricing',
     'If the customer has a Cisco EA, SNA is dramatically cheaper or included at no incremental cost. ExtraHop has no equivalent commercial bundling.'],
    ['5', 'Flow Storage vs Packet Storage TCO',
     'Flow metadata is orders of magnitude smaller than full packet capture. At scale, ExtraHop packet storage costs can be 3–5× SNA\'s total cost — a major CapEx/OpEx risk for the customer.'],
    ['6', 'Compliance & Audit Reporting',
     'SNA has pre-built report templates for PCI-DSS, HIPAA, SOX, and GDPR. ExtraHop has minimal compliance reporting — customers must build custom reports manually.'],
    ['7', 'Vendor Stability & Roadmap Certainty',
     'Cisco is a public company with a clear, publicly-stated security roadmap. ExtraHop was acquired by Bain Capital/Vista in 2021 — PE-owned companies are sold, restructured, or wound down. This is a legitimate procurement risk.'],
    ['8', 'SNA Cloud (Multi-Cloud Native)',
     'SNA Cloud ingests AWS VPC Flow Logs, Azure NSG Flow Logs, and GCP flow logs natively with the same policies as on-prem. Reveal(x) 360 is a separate cloud product with separate licensing and policy management.'],
    ['9', 'Huawei Segment Mitigation',
     'Cisco Flow Sensors + CTB provide full SNA coverage on Huawei segments without requiring Huawei reconfiguration. The architecture is documented and supported by Cisco TAC. ExtraHop\'s advantage here is deployment simplicity, not functionality.'],
]

tbl = doc.add_table(rows=len(battlecard), cols=3)
tbl.style     = 'Table Grid'
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl)

col_widths_bc = [Inches(0.35), Inches(1.8), Inches(5.0)]
for i, row in enumerate(tbl.rows):
    for j, cell in enumerate(row.cells):
        cell.width = col_widths_bc[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt = battlecard[i][j]
        if i == 0:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10,
                      align=WD_ALIGN_PARAGRAPH.CENTER)
        else:
            bg = ALT_ROW if i % 2 == 0 else WHITE
            set_cell_bg(cell, bg)
            is_num = (j == 0)
            is_adv = (j == 1)
            cell_para(cell, txt, bold=(is_num or is_adv),
                      color=CISCO_BLUE if is_adv else DARK_GRAY,
                      size=9 if j == 2 else 10,
                      align=WD_ALIGN_PARAGRAPH.CENTER if is_num else WD_ALIGN_PARAGRAPH.LEFT)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 10. BUSINESS BENEFITS OF SNA
# ═════════════════════════════════════════════════════════════════════════════
section_heading('10. Business Benefits of Cisco Secure Network Analytics')

section_heading('Operational Benefits', level=2)
for item in [
    'Reduces Mean Time to Detect (MTTD): Behavioral baselining and Talos-backed detections enable SOC teams to surface real threats faster — customers report 70–80% reduction in investigation time.',
    'Single tool for security + compliance: SNA provides both network threat detection AND pre-built compliance reports (PCI-DSS, HIPAA, SOX, GDPR) — reducing the number of tools the SOC must manage.',
    'Automated response via ISE: Removes the human bottleneck in containment — compromised hosts are quarantined automatically, reducing dwell time.',
    'Scales without architecture changes: The Data Store cluster scales to millions of flows per second without redesigning the collection infrastructure.',
]:
    bullet(item)

section_heading('Financial Benefits', level=2)
for item in [
    'Enterprise Agreement leverage: Customers with a Cisco EA can add SNA at minimal incremental cost — potentially displacing a six-figure ExtraHop investment.',
    'Lower TCO at scale: Flow-based storage is orders of magnitude cheaper than packet capture at enterprise scale. A 500K fps deployment costs significantly less in storage than the equivalent ExtraHop full-PCAP deployment.',
    'Reduced analyst hours: Fewer false positives (Talos intel) and automated containment (ISE) reduce the SOC analyst hours required per incident — measurable OPEX reduction.',
    'Avoid duplicate tooling: SNA covers network security, compliance reporting, and (via XDR) cross-domain correlation — reducing the need for separate compliance and analytics tools.',
]:
    bullet(item)

section_heading('Strategic Benefits', level=2)
for item in [
    'Cisco Security Cloud roadmap: SNA is a core component of Cisco\'s converging XDR/Security Cloud platform. Investment in SNA is investment in the broader Cisco security architecture — not a point product.',
    'Regulatory risk reduction: Pre-built compliance reports and audit trails reduce the risk of regulatory findings during PCI, HIPAA, or GDPR audits.',
    'Vendor consolidation: Buying SNA within an existing Cisco EA reduces the number of security vendors the customer manages — reducing procurement overhead and improving support quality.',
]:
    bullet(item)

# ═════════════════════════════════════════════════════════════════════════════
# 11. WIN STRATEGY & RECOMMENDATIONS
# ═════════════════════════════════════════════════════════════════════════════
section_heading('11. Win Strategy & Recommendations')

section_heading('Choose Cisco SNA when:', level=2)
for item in [
    'The customer has or is considering a Cisco Enterprise Agreement',
    'Automated enforcement and containment (via ISE) is required',
    'Compliance reporting (PCI-DSS, HIPAA, SOX, GDPR) is a key driver',
    'The customer wants a unified XDR platform (network + endpoint + cloud + identity)',
    'TCO at scale is a budget constraint (flow storage vs. packet storage)',
    'Long-term vendor stability is a procurement concern',
]:
    bullet(item)

section_heading('ExtraHop has the edge when:', level=2)
for item in [
    'The network is fully non-Cisco (no flow export capability) and physical TAPs are already in place',
    'Deep application-layer (L7) protocol visibility is more important than enforcement',
    'SSL/TLS decryption is technically and legally feasible and the customer wants payload inspection',
    'The primary use case includes application performance monitoring alongside security',
    'The SOC team prioritizes a highly visual, analyst-friendly interface',
]:
    bullet(item)

doc.add_paragraph()

callout_box(
    'Bottom Line: Cisco SNA wins on integration depth, automated enforcement, Talos threat '
    'intelligence, compliance reporting, and TCO at scale. '
    'In this account, the Huawei switch presence is a surmountable challenge — not a '
    'disqualifier. Lead with Flow Sensors + CTB as the mitigation architecture, lead with '
    'Talos as the key differentiator, and lead with the EA commercial argument. '
    'ExtraHop\'s advantages (L7 visibility, deployment simplicity, Huawei compatibility) '
    'are real but narrow. Their PE ownership and lack of proprietary threat intelligence '
    'are legitimate strategic risks to raise with the customer.',
    bg_color=RGBColor(0x00, 0x46, 0x7F),
    text_color=WHITE,
    bold=True
)

# ── Save ──────────────────────────────────────────────────────────────────────
out_path = '/path/to/workspace/Cisco_SNA_vs_ExtraHop_Competitive_Analysis.docx'
doc.save(out_path)
print(f'Saved: {out_path}')
