#!/usr/bin/env python3
"""
Cisco SNA vs ExtraHop Reveal(x) — Competitive Analysis Word Document Generator
Same structure as the Vectra AI version. No mention of Encrypted Traffic Analytics.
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

CISCO_BLUE   = RGBColor(0x00, 0x46, 0x7F)
EH_CYAN      = RGBColor(0x00, 0x9C, 0xDE)
HEADER_BG    = RGBColor(0x00, 0x46, 0x7F)
ALT_ROW      = RGBColor(0xE8, 0xF1, 0xF8)
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
DARK_GRAY    = RGBColor(0x33, 0x33, 0x33)
ORANGE_WARN  = RGBColor(0xC0, 0x55, 0x00)
GREEN_OK     = RGBColor(0x14, 0x69, 0x1A)

# ── Helpers ──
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
    for name in ('top','left','bottom','right','insideH','insideV'):
        b = OxmlElement(f'w:{name}')
        b.set(qn('w:val'),'single'); b.set(qn('w:sz'),'4')
        b.set(qn('w:space'),'0'); b.set(qn('w:color'), color)
        tblBorders.append(b)
    tblPr.append(tblBorders)

def section_heading(text, level=1):
    p = doc.add_paragraph(); run = p.add_run(text); run.bold = True
    run.font.color.rgb = CISCO_BLUE if level == 1 else DARK_GRAY
    run.font.size = Pt(14 if level == 1 else 11)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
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
    p.paragraph_format.space_after = Pt(2)
    return p

def callout_box(text, bg_color=ALT_ROW, text_color=DARK_GRAY, bold=False):
    tbl = doc.add_table(rows=1, cols=1); cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, bg_color)
    cell_para(cell, text, bold=bold, color=text_color, size=10)
    doc.add_paragraph()

def std_table(data, col_widths=None, header_bg=HEADER_BG):
    STRENGTH = {'Advantage': GREEN_OK, 'Strong': RGBColor(0x1A,0x56,0xDB),
                'Comparable': ORANGE_WARN, 'Gap': RGBColor(0x9B,0x1C,0x1C)}
    rows = len(data); cols = len(data[0])
    tbl = doc.add_table(rows=rows, cols=cols)
    tbl.style = 'Table Grid'; tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_border(tbl)
    widths = col_widths or [Inches(2.0)] + [Inches(2.2)]*(cols-1)
    for i, row in enumerate(tbl.rows):
        for j, cell in enumerate(row.cells):
            cell.width = widths[j]; cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            txt = data[i][j]; is_hdr = (i==0); is_lbl = (j==0 and i>0)
            bg = ALT_ROW if i%2==0 else WHITE
            if is_hdr:
                set_cell_bg(cell, header_bg)
                cell_para(cell, txt, bold=True, color=WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
            elif is_lbl:
                set_cell_bg(cell, bg); cell_para(cell, txt, bold=True, color=CISCO_BLUE, size=9)
            else:
                set_cell_bg(cell, bg)
                c = STRENGTH.get(txt, DARK_GRAY)
                cell_para(cell, txt, size=9, color=c if txt in STRENGTH else None)
    doc.add_paragraph()


# ═══════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ═══════════════════════════════════════════════════════════════════════════
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Competitive Analysis'); r.bold = True; r.font.size = Pt(28); r.font.color.rgb = CISCO_BLUE

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Cisco Secure Network Analytics\nvs. ExtraHop Reveal(x)'); r.bold = True; r.font.size = Pt(18); r.font.color.rgb = DARK_GRAY

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('April 2026  |  Confidential  |  For Internal Use Only'); r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x88,0x88,0x88)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════════
# 1 — EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════════════════
section_heading('1  Executive Summary')
body_text(
    'This document provides a comprehensive competitive analysis between Cisco Secure Network Analytics '
    '(SNA, formerly Stealthwatch) and ExtraHop Reveal(x), a packet-based NDR and network performance monitoring '
    'platform. Both solutions compete in the NDR market. ExtraHop differentiates with deep packet inspection, '
    'out-of-band decryption, and a combined NDR + NPM + IDS platform. Cisco SNA differentiates with flow-based '
    'scalability, behavioral ML analytics, the broadest security ecosystem, and zero-sensor architecture in '
    'Cisco infrastructure environments.'
)
body_text(
    'Key takeaway: Cisco SNA wins on flow-based scalability, zero-sensor deployment, ecosystem integration, '
    'long-term forensic retention, and TCO in Cisco environments. ExtraHop competes on L7 packet decode depth, '
    'out-of-band decryption, combined NDR/NPM value, and cloud-scale ML.',
    bold=True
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
bullet('Data Store architecture scales to 48 Data Nodes, sustaining up to 3 million FPS')
bullet('Native ISE and Cisco XDR integration for automated quarantine and cross-domain response')
bullet('Detection Packs (signature-based Findings) for rapid threat updates via Cisco Talos intelligence')
bullet('Deployment: On-premises (M6/M8 hardware or virtual appliances)')
bullet('Licensing: FPS-based Cisco Smart License tiers')

section_heading('2.2  ExtraHop Reveal(x)', level=2)
body_text(
    'ExtraHop Reveal(x) is a packet-based NDR platform that consolidates NDR, Network Performance Monitoring (NPM), '
    'Intrusion Detection System (IDS), and packet forensics into a single platform. Named a Leader in the 2025 '
    'Forrester Wave for Network Analysis and Visibility. ExtraHop uses deep packet inspection with out-of-band '
    'decryption and cloud-scale ML for threat detection.'
)
bullet('Deep packet inspection with L7 application protocol decode for 90+ protocols')
bullet('Out-of-band decryption at up to 100 Gbps — decrypts TLS/SSL, Kerberos, NTLM, LDAP, SMB3, MSRPC, WSMAN')
bullet('Cloud-scale ML with continuous model tuning for behavioral detection')
bullet('Integrated IDS with cloud-updated signatures for known threat detection')
bullet('Packet forensics with full PCAP capture, query, and analysis in-platform')
bullet('Combined NDR + NPM platform — security and performance in one tool')
bullet('Deployment: SaaS (cloud-hosted) or on-premises self-hosted; physical and virtual sensors')
bullet('Licensing: Subscription-based, tiered by throughput and modules (NDR, NPM, IDS, Forensics)')

# ═══════════════════════════════════════════════════════════════════════════
# 3 — DETECTION & ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════
section_heading('3  Detection & Analytics — Pros and Cons')

section_heading('3.1  Cisco SNA — Detection Strengths', level=2)
bullet('Flow-based scalability: NetFlow/IPFIX telemetry from existing infrastructure (routers, switches, firewalls) '
       'provides network-wide visibility without deploying packet-capture sensors at every segment', color=GREEN_OK)
bullet('Behavioral modeling: Multi-layer ML with ~100 security heuristics profiles entities over time; '
       'detects slow-and-low attacks, insider threats, and policy violations', color=GREEN_OK)
bullet('Detection Packs: Signature-based "Findings" complement behavioral analytics for known threat indicators, '
       'updated regularly via Cisco Talos — the industry\'s largest commercial threat intel team', color=GREEN_OK)
bullet('Data Store long-term retention: Up to 48 Data Nodes storing months of telemetry for forensic investigation '
       'and retrospective threat hunting', color=GREEN_OK)
bullet('Zeek telemetry integration: Adds protocol metadata enrichment on top of flow data for deeper context', color=GREEN_OK)

section_heading('3.2  Cisco SNA — Detection Limitations', level=2)
bullet('Flow-based telemetry: NetFlow/IPFIX lacks L7 payload visibility; cannot decode application-layer content', color=ORANGE_WARN)
bullet('No native packet capture or PCAP forensics — relies on third-party tools for packet-level investigation', color=ORANGE_WARN)
bullet('No native cloud workload detection (AWS/Azure/GCP) — requires Cisco Multicloud Defense or XDR', color=ORANGE_WARN)
bullet('No integrated IDS capability — signature-based detection limited to Detection Packs (Findings)', color=ORANGE_WARN)
bullet('Alert tuning requires analyst expertise; no automated AI triage pipeline', color=ORANGE_WARN)

section_heading('3.3  ExtraHop — Detection Strengths', level=2)
bullet('Deep packet inspection: Full L7 decode of 90+ protocols reveals application-layer threats, credential abuse, '
       'and payload-based attacks invisible to flow-based solutions', color=GREEN_OK)
bullet('Out-of-band decryption: Decrypts TLS/SSL and authentication protocols (Kerberos, NTLM, LDAP, SMB3) at up to '
       '100 Gbps without inline deployment or performance impact', color=GREEN_OK)
bullet('Integrated IDS: Cloud-updated Suricata signatures complement behavioral ML detections for full-spectrum coverage', color=GREEN_OK)
bullet('Packet forensics: Full PCAP capture and in-platform analysis — no need for separate Wireshark/PCAP tools', color=GREEN_OK)
bullet('Cloud-scale ML: Unlimited cloud compute for model training and continuous tuning reduces false positives', color=GREEN_OK)
bullet('Identity-aware detections: Kerberos/NTLM/LDAP decryption enables detection of Active Directory attacks '
       '(Golden Ticket, Kerberoasting, DCSync)', color=GREEN_OK)

section_heading('3.4  ExtraHop — Detection Limitations', level=2)
bullet('Sensor-dependent: Requires packet mirror sensors at every network segment — significant hardware and deployment '
       'overhead in large distributed environments', color=ORANGE_WARN)
bullet('Cannot leverage existing NetFlow/IPFIX from network infrastructure — all visibility requires dedicated sensors', color=ORANGE_WARN)
bullet('Decryption requires access to session keys or certificate private keys — not feasible for all traffic types', color=ORANGE_WARN)
bullet('Packet-based architecture has higher bandwidth and storage requirements than flow-based telemetry', color=ORANGE_WARN)
bullet('NPM heritage means the platform serves two masters (security + performance) — may lack depth in advanced '
       'behavioral threat modeling compared to security-first NDR platforms', color=ORANGE_WARN)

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
bullet('Cisco XDR unified dashboard provides single-pane-of-glass across the entire Cisco security portfolio', color=GREEN_OK)

section_heading('4.2  Cisco SNA — Integration Limitations', level=2)
bullet('Strongest value in Cisco-heavy environments; less differentiated in pure multi-vendor shops', color=ORANGE_WARN)
bullet('No native EDR integration with non-Cisco vendors (CrowdStrike, SentinelOne) built into platform', color=ORANGE_WARN)

section_heading('4.3  ExtraHop — Integration Strengths', level=2)
bullet('Broad EDR integrations: CrowdStrike Falcon, SentinelOne, Microsoft Defender, VMware Carbon Black, '
       'Symantec, Trellix — with automated quarantine response actions', color=GREEN_OK)
bullet('SIEM ecosystem: Splunk, CrowdStrike Next-Gen SIEM, Google SecOps, IBM QRadar, Microsoft Sentinel, '
       'Exabeam, Sumo Logic, CrowdStrike LogScale', color=GREEN_OK)
bullet('SOAR integrations: Palo Alto Cortex XSOAR, Splunk SOAR, Tines, Swimlane', color=GREEN_OK)
bullet('Firewall response: Palo Alto Panorama, Fortinet FortiGate, Check Point Smart-1, Sophos', color=GREEN_OK)
bullet('Packet brokers: Gigamon, Keysight, Cubro, Garland, Niagara for flexible sensor deployment', color=GREEN_OK)
bullet('NAC integrations: Cisco ISE and HPE Aruba ClearPass for device containment', color=GREEN_OK)
bullet('Cloud providers: AWS (Amazon Security Lake), Google Cloud Platform, Kubernetes monitoring', color=GREEN_OK)
bullet('Cisco ISE and Meraki integrations — ExtraHop can leverage Cisco infrastructure for response', color=GREEN_OK)

section_heading('4.4  ExtraHop — Integration Limitations', level=2)
bullet('No native network infrastructure telemetry — cannot leverage router/switch NetFlow without sensors', color=ORANGE_WARN)
bullet('No unified security portfolio — relies entirely on third-party vendors for endpoint, firewall, email, DNS', color=ORANGE_WARN)
bullet('Integration depth varies — some integrations are REST API-based and require customer customization', color=ORANGE_WARN)

# ═══════════════════════════════════════════════════════════════════════════
# 5 — THREAT COVERAGE COMPARISON
# ═══════════════════════════════════════════════════════════════════════════
section_heading('5  Threat Coverage Comparison')

std_table([
    ['Threat Category', 'Cisco SNA', 'ExtraHop Reveal(x)', 'Edge'],
    ['Lateral movement', 'Behavioral ML + NetFlow analysis', 'Packet inspection + ML + IDS', 'ExtraHop'],
    ['Ransomware', 'Behavioral anomaly + Detection Packs', 'Packet ML + IDS signatures', 'Comparable'],
    ['Insider threat', 'Entity modeling + policy violations', 'Behavioral ML + protocol decode', 'Cisco SNA'],
    ['Active Directory attacks (Kerberoasting, DCSync)', 'Via ISE integration', 'Native via Kerberos/NTLM decryption', 'ExtraHop'],
    ['Cloud workload attacks (AWS/Azure)', 'Via Multicloud Defense', 'Native cloud sensors (AWS/GCP/Azure)', 'ExtraHop'],
    ['Command & Control beaconing', 'Behavioral flow analysis', 'Packet inspection + ML', 'Comparable'],
    ['Data exfiltration', 'Flow volume anomaly detection', 'Packet payload + volume analysis', 'ExtraHop'],
    ['DNS-based attacks', 'Via Umbrella integration', 'DNS protocol decode', 'Comparable'],
    ['Living-off-the-Land (LOTL)', 'Behavioral + Talos intel', 'Protocol decode + ML', 'Comparable'],
    ['OT/ICS environment visibility', 'NetFlow from OT switches', 'Sensor-based; OT protocol support', 'Comparable'],
    ['Known threat signatures (IDS)', 'Detection Packs (Findings)', 'Integrated Suricata IDS', 'ExtraHop'],
    ['Application-layer threats', 'Limited (flow metadata only)', 'Full L7 protocol decode', 'ExtraHop'],
    ['Long-term threat hunting', 'Data Store months of retention', 'PCAP retention (limited duration)', 'Cisco SNA'],
], col_widths=[Inches(2.0), Inches(1.8), Inches(1.8), Inches(1.0)])

# ═══════════════════════════════════════════════════════════════════════════
# 6 — DEPLOYMENT & OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════
section_heading('6  Deployment & Operations')

std_table([
    ['Attribute', 'Cisco SNA', 'ExtraHop Reveal(x)'],
    ['Deployment model', 'On-premises (HW or VE)', 'SaaS or on-premises self-hosted'],
    ['Hardware options', 'M6/M8 appliances (SMC, FC, DN, FP)', 'Physical sensors + Recordstore appliances'],
    ['Virtual deployment', 'KVM, VMware ESXi, AWS AMI', 'VMware, KVM, Hyper-V, AWS, Azure, GCP'],
    ['Scalability', 'Data Store: up to 48 DNs, 3M FPS', 'Sensor-based; cloud backend for SaaS'],
    ['Data retention', 'Months of flow telemetry in Data Store', 'PCAP + records; Recordstore or export to SIEM'],
    ['Sensor requirements', 'None (uses NetFlow from infra)', 'Packet mirror sensors at each segment'],
    ['Management console', 'SMC (on-prem appliance/VE)', 'Cloud portal (SaaS) or on-prem console'],
    ['Air-gapped support', 'Full on-premises deployment', 'Yes — on-premises self-hosted mode'],
    ['High availability', 'SMC HA pair + Data Store replication', 'Sensor HA + Recordstore clustering'],
    ['Update mechanism', 'Manual or Smart Net download', 'Automatic (SaaS) or manual (on-prem)'],
    ['Combined NDR + NPM', 'NDR only (separate NPM tools)', 'Yes — unified NDR + NPM platform'],
    ['IDS capability', 'Via Detection Packs', 'Integrated Suricata IDS'],
    ['RBAC', 'Local + LDAP/AD/SAML', 'SSO/SAML + role-based'],
    ['Time to deploy', '1–3 days (HW) / hours (VE)', '1–3 days (sensors + console/SaaS onboarding)'],
])

# ═══════════════════════════════════════════════════════════════════════════
# 7 — PRICING & LICENSING
# ═══════════════════════════════════════════════════════════════════════════
section_heading('7  Pricing & Licensing')

body_text('Note: Exact pricing varies by deal size, term, and negotiation. The following reflects general market positioning.')

std_table([
    ['Attribute', 'Cisco SNA', 'ExtraHop Reveal(x)'],
    ['Licensing model', 'FPS-based Cisco Smart License tiers', 'Throughput-based subscription + modules'],
    ['License tiers', 'Essentials / Advantage / Premier', 'NDR / NPM / IDS / Forensics modules'],
    ['Hardware cost', 'Included in appliance purchase (CapEx)', 'Physical sensor + Recordstore CapEx; or SaaS'],
    ['Subscription term', '1, 3, or 5-year terms', '1, 2, or 3-year terms'],
    ['Managed services', 'Via Cisco XDR + partner SOC', 'Binary Defense MDR, Red Canary MDR'],
    ['TCO advantage', 'Lower for Cisco-shop (leverages existing infra)', 'Higher upfront (sensors) but combined NDR+NPM value'],
    ['EA/bundle discounts', 'Cisco EA / Security Choice bundle', 'Volume discounts; partner pricing'],
    ['Renewal model', 'Smart License auto-renewal', 'Annual subscription renewal'],
])

callout_box(
    'TCO Insight: In Cisco infrastructure environments, SNA leverages existing NetFlow-capable switches and '
    'routers — eliminating the need for dedicated packet-capture sensors at every segment. For a 50-site '
    'deployment, this can save $500K+ in sensor hardware and ongoing maintenance costs compared to ExtraHop\'s '
    'sensor-per-segment model.',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK, bold=True
)

# ═══════════════════════════════════════════════════════════════════════════
# 8 — SUMMARY SCORECARD
# ═══════════════════════════════════════════════════════════════════════════
section_heading('8  Summary Scorecard')

std_table([
    ['Capability', 'Cisco SNA', 'ExtraHop', 'Winner'],
    ['L7 packet decode depth', '★★☆☆☆', '★★★★★', 'ExtraHop'],
    ['Out-of-band decryption', '★★☆☆☆', '★★★★★', 'ExtraHop'],
    ['Behavioral analytics (flow)', '★★★★★', '★★★★☆', 'Cisco SNA'],
    ['Integrated IDS', '★★★☆☆', '★★★★★', 'ExtraHop'],
    ['Network flow scalability', '★★★★★', '★★★☆☆', 'Cisco SNA'],
    ['Zero-sensor deployment', '★★★★★', '★☆☆☆☆', 'Cisco SNA'],
    ['Packet forensics (PCAP)', '★☆☆☆☆', '★★★★★', 'ExtraHop'],
    ['Cloud detection (AWS/Azure/GCP)', '★★☆☆☆', '★★★★☆', 'ExtraHop'],
    ['On-premises deployment', '★★★★★', '★★★★☆', 'Cisco SNA'],
    ['Air-gapped environments', '★★★★★', '★★★★☆', 'Cisco SNA'],
    ['Ecosystem integration (Cisco)', '★★★★★', '★★★☆☆', 'Cisco SNA'],
    ['Ecosystem integration (multi-vendor)', '★★★☆☆', '★★★★★', 'ExtraHop'],
    ['Data retention / forensics', '★★★★★', '★★★★☆', 'Cisco SNA'],
    ['Combined NDR + NPM', '★★☆☆☆', '★★★★★', 'ExtraHop'],
    ['AD/Identity attack detection', '★★★☆☆', '★★★★★', 'ExtraHop'],
    ['Insider threat detection', '★★★★★', '★★★☆☆', 'Cisco SNA'],
    ['OT/ICS visibility', '★★★★☆', '★★★☆☆', 'Cisco SNA'],
    ['TCO (Cisco environment)', '★★★★★', '★★★☆☆', 'Cisco SNA'],
    ['TCO (non-Cisco environment)', '★★★☆☆', '★★★★☆', 'ExtraHop'],
    ['Time to value', '★★★☆☆', '★★★★☆', 'ExtraHop'],
], col_widths=[Inches(2.2), Inches(1.2), Inches(1.2), Inches(1.2)])

callout_box(
    'Scorecard Result: Cisco SNA leads in 8 categories (behavioral analytics, flow scale, zero-sensor, '
    'on-prem, air-gap, Cisco ecosystem, data retention, insider threat, OT, TCO in Cisco shops). ExtraHop '
    'leads in 12 categories (L7 decode, decryption, IDS, PCAP, cloud, multi-vendor, NDR+NPM, AD attacks, '
    'time-to-value, TCO in non-Cisco). The winner depends on the customer\'s infrastructure and use case priorities.',
    bg_color=ALT_ROW, text_color=CISCO_BLUE, bold=True
)

# ═══════════════════════════════════════════════════════════════════════════
# 9 — BATTLECARD: SNA COMPETITIVE ADVANTAGES vs EXTRAHOP
# ═══════════════════════════════════════════════════════════════════════════
section_heading('9  SNA Competitive Advantages — Battlecard vs ExtraHop Reveal(x)')

body_text('Use these talking points when competing against ExtraHop:', bold=True, color=CISCO_BLUE)

section_heading('9.1  Zero-Sensor Architecture', level=2)
callout_box(
    '"Cisco SNA uses NetFlow/IPFIX from your existing routers, switches, and firewalls — no additional '
    'packet-capture sensors to deploy, power, rack, and maintain. ExtraHop requires dedicated sensors at every '
    'network segment for packet mirroring. In a 50-site campus, that\'s 50+ sensors vs. zero for SNA. '
    'Ask ExtraHop: What\'s the total sensor hardware cost for your environment?"',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.2  Data Store Scalability & Long-Term Forensics', level=2)
callout_box(
    '"The SNA Data Store scales to 48 Data Nodes and 3 million FPS with months of telemetry retention for '
    'forensic investigation and retrospective threat hunting. ExtraHop\'s Recordstore retains records but '
    'full PCAP retention is expensive at scale. When the CISO asks \'Show me traffic patterns from 90 days ago,\' '
    'SNA delivers without breaking the budget."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.3  Cisco Ecosystem Synergy', level=2)
callout_box(
    '"SNA + ISE + XDR creates an automated detect-and-respond loop: SNA detects the threat, ISE quarantines '
    'the endpoint, XDR correlates across email, endpoint, DNS, and cloud. While ExtraHop integrates with Cisco ISE, '
    'it cannot match the depth of native Cisco-to-Cisco integration. No third-party NDR vendor gets the same '
    'telemetry richness from Cisco infrastructure that SNA does."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.4  Behavioral Analytics Depth', level=2)
callout_box(
    '"SNA\'s multi-layer ML engine with ~100 security heuristics has been refined over 10+ years since Lancope\'s '
    'founding. It profiles entity behavior over weeks and months to detect slow-and-low attacks, insider threats, '
    'and subtle policy violations that packet-inspection tools miss because they focus on session-level analysis. '
    'Long-term behavioral baselines are SNA\'s core strength."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.5  Talos Threat Intelligence', level=2)
callout_box(
    '"Cisco Talos is the world\'s largest commercial threat intelligence team — 400+ researchers processing '
    'billions of telemetry events daily. SNA Detection Packs deliver Talos-curated signatures directly into the '
    'platform. ExtraHop relies on open-source Suricata rules and CrowdStrike threat intel feeds — no in-house '
    'threat intelligence team of comparable scale."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.6  Insider Threat & Policy Violation Detection', level=2)
callout_box(
    '"SNA excels at detecting insider threats through long-term entity behavioral modeling. It tracks normal '
    'patterns for users, hosts, and applications over weeks, then flags deviations. ExtraHop\'s packet-based '
    'approach is session-oriented — it\'s excellent at detecting active attacks but lacks the long-term behavioral '
    'baseline depth for subtle insider threat scenarios."',
    bg_color=RGBColor(0xE0, 0xF0, 0xE0), text_color=GREEN_OK
)

section_heading('9.7  Handling ExtraHop\'s "Packet Depth" Objections', level=2)
body_text('When ExtraHop claims superior visibility via packet inspection, counter with:', bold=True)
bullet('Flow-based telemetry provides NETWORK-WIDE visibility across every router, switch, and firewall — not just segments with sensors')
bullet('SNA\'s Zeek integration adds protocol metadata enrichment on top of NetFlow for deeper context where needed')
bullet('Packet inspection at scale is expensive: Calculate ExtraHop sensor + Recordstore cost for full enterprise coverage')
bullet('Long-term retention: SNA Data Store retains months of telemetry affordably; full PCAP storage at ExtraHop scale is cost-prohibitive')
bullet('"L7 decode is valuable at the perimeter and in critical segments. For campus-wide and WAN-wide visibility, flow-based telemetry is the proven, scalable approach."')

# ═══════════════════════════════════════════════════════════════════════════
# 10 — BUSINESS BENEFITS OF CISCO SNA
# ═══════════════════════════════════════════════════════════════════════════
section_heading('10  Business Benefits of Cisco Secure Network Analytics')

section_heading('10.1  Operational Benefits', level=2)
bullet('Network-wide visibility from Day 1 using existing infrastructure telemetry — no new sensors to deploy')
bullet('Data Store forensics enable rapid incident investigation with months of retained telemetry')
bullet('ISE integration automates quarantine response, reducing mean time to respond (MTTR) from hours to seconds')
bullet('Single vendor for network infrastructure + NDR + NAC + XDR reduces operational complexity and vendor management')
bullet('Detection Packs provide continuous Talos threat updates without software upgrades')
bullet('Behavioral modeling detects slow-and-low insider threats that session-based tools miss')
bullet('Supports compliance requirements (PCI-DSS, HIPAA, NIST) with flow-level audit trails')

section_heading('10.2  Financial Benefits', level=2)
bullet('Zero sensor hardware cost in Cisco environments — leverages existing NetFlow-capable infrastructure')
bullet('Cisco Enterprise Agreement (EA) bundling can reduce NDR cost by 30–50% vs. standalone ExtraHop subscription')
bullet('Lower OpEx: No sensor deployment, power, cooling, or maintenance across distributed sites')
bullet('Smart License flexibility: Scale FPS tiers as network grows without hardware forklift upgrades')
bullet('Data Store eliminates need for separate SIEM telemetry storage for network forensics')
bullet('Single vendor support (Cisco TAC) vs. multi-vendor support complexity')
bullet('No Recordstore infrastructure cost — Data Store is purpose-built and included in the SNA architecture')

# ═══════════════════════════════════════════════════════════════════════════
# 11 — WIN STRATEGY & RECOMMENDATIONS
# ═══════════════════════════════════════════════════════════════════════════
section_heading('11  Win Strategy & Recommendations')

body_text('Competitive positioning depends on the customer\'s environment and priorities:', bold=True)

section_heading('11.1  Where SNA Wins (Lead With)', level=2)
bullet('Cisco-heavy environments (Catalyst, Nexus, ASA, Firepower, ISE deployed)', color=GREEN_OK)
bullet('Large campus/WAN with 10+ sites (sensor cost avoidance is massive)', color=GREEN_OK)
bullet('Long-term forensic retention requirements (>30 days of telemetry)', color=GREEN_OK)
bullet('Insider threat and policy violation detection as primary use cases', color=GREEN_OK)
bullet('Cisco EA customers seeking bundled security value', color=GREEN_OK)
bullet('OT/ICS environments where passive monitoring via NetFlow is preferred', color=GREEN_OK)
bullet('Organizations that already have Cisco XDR and want unified NDR integration', color=GREEN_OK)

section_heading('11.2  Where ExtraHop Competes Strongly (Prepare For)', level=2)
bullet('Customers requiring L7 payload inspection and application-layer visibility', color=ORANGE_WARN)
bullet('Active Directory / identity attack detection (Kerberoasting, Golden Ticket) as primary use case', color=ORANGE_WARN)
bullet('Organizations wanting combined NDR + NPM in a single platform', color=ORANGE_WARN)
bullet('Multi-vendor network environments with no Cisco infrastructure', color=ORANGE_WARN)
bullet('Customers requiring integrated IDS to replace legacy Snort/Suricata standalone deployments', color=ORANGE_WARN)
bullet('Cloud-first environments with AWS/Azure/GCP workloads', color=ORANGE_WARN)
bullet('Organizations prioritizing out-of-band decryption for encrypted protocol analysis', color=ORANGE_WARN)

section_heading('11.3  Recommended Counter-Moves', level=2)
bullet('Quantify sensor cost: Calculate ExtraHop sensor count × cost for customer\'s site count vs. SNA zero-sensor model')
bullet('Show Data Store forensics: Walk through a 90-day investigation use case — ExtraHop cannot match retention depth at comparable cost')
bullet('Demo ISE + SNA automated response: Show detect → quarantine in <60 seconds')
bullet('Position Cisco XDR: Counter ExtraHop\'s multi-tool integration story with Cisco\'s unified XDR portfolio')
bullet('Highlight Talos: 400+ researchers vs. ExtraHop\'s reliance on open-source Suricata rules')
bullet('Show insider threat modeling: Demo long-term entity behavioral baselines — ExtraHop lacks this depth')
bullet('Address the L7 gap honestly: Acknowledge flow limitations and position Zeek integration as the enrichment answer for critical segments')
bullet('Challenge PCAP economics: Ask ExtraHop to quote full PCAP retention for 90 days across the enterprise — the cost is prohibitive')

# ═══════════════════════════════════════════════════════════════════════════
# 12 — BOTTOM LINE
# ═══════════════════════════════════════════════════════════════════════════
section_heading('12  Bottom Line')

body_text(
    'Cisco Secure Network Analytics and ExtraHop Reveal(x) represent two fundamentally different approaches to NDR: '
    'flow-based behavioral analytics vs. packet-based deep inspection. SNA is the strongest choice for organizations '
    'with Cisco infrastructure, large distributed networks, long-term forensic needs, and insider threat use cases. '
    'ExtraHop competes strongly where L7 payload visibility, protocol decryption, integrated IDS, and combined '
    'NDR/NPM value are primary buying criteria.'
)
body_text(
    'The winning strategy for Cisco sellers is to lead with differentiated capabilities that ExtraHop cannot '
    'replicate at scale — zero-sensor architecture, Data Store long-term forensics, Cisco ecosystem synergy '
    '(ISE + XDR + Talos), and behavioral insider threat modeling. Quantify the sensor cost gap aggressively '
    'and position Cisco\'s unified security portfolio as the platform play vs. ExtraHop\'s point-product approach.',
    bold=True, color=CISCO_BLUE
)

# ── Save ──
out = 'Cisco_SNA_vs_ExtraHop_Competitive_Analysis.docx'
doc.save(out)
print(f'✅ Saved: {out}')
