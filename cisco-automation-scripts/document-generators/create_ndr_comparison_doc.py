from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)

# ── Colour palette ────────────────────────────────────────────────────────────
CISCO_BLUE   = RGBColor(0x00, 0x52, 0x73)   # Cisco dark blue
DT_PURPLE    = RGBColor(0x6B, 0x21, 0xA8)   # Darktrace purple
HEADER_BG    = RGBColor(0x00, 0x52, 0x73)
ALT_ROW      = RGBColor(0xE8, 0xF1, 0xF8)
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY   = RGBColor(0xF5, 0xF5, 0xF5)
DARK_GRAY    = RGBColor(0x33, 0x33, 0x33)

# ── Helper: set cell background ───────────────────────────────────────────────
def set_cell_bg(cell, rgb: RGBColor):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    hex_color = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    tcPr.append(shd)

# ── Helper: add paragraph to cell ─────────────────────────────────────────────
def cell_para(cell, text, bold=False, color=None, size=10, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.paragraphs[0].clear()
    p   = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(text)
    run.bold      = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return p

# ── Helper: style table borders ───────────────────────────────────────────────
def set_table_border(table):
    tbl  = table._tbl
    tblPr = tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for border_name in ('top','left','bottom','right','insideH','insideV'):
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'),   'single')
        border.set(qn('w:sz'),    '4')
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), '00527300' if 'inside' in border_name else '005273')
        tblBorders.append(border)
    tblPr.append(tblBorders)

# ═════════════════════════════════════════════════════════════════════════════
# TITLE PAGE
# ═════════════════════════════════════════════════════════════════════════════
title_para = doc.add_paragraph()
title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_run = title_para.add_run('Competitive Analysis')
title_run.bold = True
title_run.font.size = Pt(28)
title_run.font.color.rgb = CISCO_BLUE

sub_para = doc.add_paragraph()
sub_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub_run = sub_para.add_run('Cisco Secure Network Analytics vs. Darktrace NDR')
sub_run.bold = True
sub_run.font.size = Pt(18)
sub_run.font.color.rgb = DARK_GRAY

date_para = doc.add_paragraph()
date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
date_run = date_para.add_run('March 2026  |  Confidential')
date_run.font.size = Pt(11)
date_run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# SECTION HELPER
# ═════════════════════════════════════════════════════════════════════════════
def section_heading(text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.color.rgb = CISCO_BLUE if level == 1 else DARK_GRAY
    run.font.size = Pt(14 if level == 1 else 12)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(4)
    return p

def body_text(text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    return p

def bullet(text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(10)
    p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    p.paragraph_format.space_after = Pt(2)
    return p

# ═════════════════════════════════════════════════════════════════════════════
# 1. SOLUTION OVERVIEW TABLE
# ═════════════════════════════════════════════════════════════════════════════
section_heading('1. Solution Overview')

overview_data = [
    ['',                    'Cisco Secure Network Analytics (SNA)',   'Darktrace NDR'],
    ['Formerly Known As',   'Stealthwatch',                           'Darktrace Enterprise / DETECT'],
    ['Core Technology',     'NetFlow/IPFIX behavioral analytics + ML','Self-Learning AI (unsupervised ML)'],
    ['Detection Approach',  'Baseline + policy + threat intelligence','Pattern of Life anomaly detection'],
    ['Deployment Model',    'On-prem, virtual, cloud (SaaS option)',  'On-prem, cloud, hybrid'],
    ['Target Market',       'Mid-enterprise to large enterprise',     'Mid-enterprise to large enterprise'],
]

tbl = doc.add_table(rows=len(overview_data), cols=3)
tbl.style = 'Table Grid'
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl)

col_widths = [Inches(1.8), Inches(2.7), Inches(2.7)]
for i, row in enumerate(tbl.rows):
    for j, cell in enumerate(row.cells):
        cell.width = col_widths[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt  = overview_data[i][j]
        is_header_row = (i == 0)
        is_label_col  = (j == 0 and i > 0)
        if is_header_row:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif is_label_col:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, bold=True, color=CISCO_BLUE, size=9)
        else:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, size=9)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 2. DETECTION & ANALYTICS
# ═════════════════════════════════════════════════════════════════════════════
section_heading('2. Detection & Analytics')

section_heading('Cisco Secure Network Analytics', level=2)
body_text('Pros:', bold=True)
for item in [
    'Deep NetFlow/IPFIX analysis — leverages existing Cisco network infrastructure',
    'Cognitive analytics engine with behavioral modeling at scale',
    'Strong encrypted traffic analytics (ETA) — detects threats in TLS without decryption',
    'Integrates with Cisco Talos threat intelligence for known IOCs',
    'Entity modeling for users, hosts, and applications',
    'StealthWatch Cloud extends visibility to AWS, Azure, GCP',
]:
    bullet(item)

body_text('Cons:', bold=True)
for item in [
    'Relies heavily on NetFlow — gaps if non-Cisco infrastructure is used',
    'Detection accuracy depends on quality/completeness of flow data',
    'Less effective without Cisco network hardware in the environment',
    'Threat hunting interface less intuitive than competitors',
]:
    bullet(item)

section_heading('Darktrace NDR', level=2)
body_text('Pros:', bold=True)
for item in [
    'Unsupervised ML learns "normal" without requiring predefined rules or signatures',
    'Detects novel/zero-day threats with no prior knowledge required',
    'Covers diverse environments (OT/ICS, IoT, cloud, SaaS, email)',
    'RESPOND module provides autonomous response (self-healing)',
    'Threat Visualizer UI is highly intuitive for SOC analysts',
    'Vendor-agnostic — works with any network infrastructure',
]:
    bullet(item)

body_text('Cons:', bold=True)
for item in [
    'High false positive rate, especially during the initial learning period (weeks to months)',
    '"Black box" AI — limited explainability on why something was flagged',
    'Prone to alert fatigue without significant tuning',
    'No native threat intelligence feed comparable to Cisco Talos',
]:
    bullet(item)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 3. INTEGRATION & ECOSYSTEM
# ═════════════════════════════════════════════════════════════════════════════
section_heading('3. Integration & Ecosystem')

section_heading('Cisco Secure Network Analytics', level=2)
body_text('Pros:', bold=True)
for item in [
    'Native integration with the full Cisco security stack (ISE, Firepower/FTD, SecureX/XDR, Umbrella, Duo)',
    'pxGrid integration for automatic policy enforcement via ISE',
    'Strong SIEM integration (Splunk, IBM QRadar, Microsoft Sentinel)',
    'Cisco XDR provides unified correlation across endpoint, network, and cloud',
]:
    bullet(item)
body_text('Cons:', bold=True)
for item in [
    'Best value realized in all-Cisco environments — mixed environments lose integration benefits',
    'SecureX/XDR platform still maturing compared to established XDR players',
]:
    bullet(item)

section_heading('Darktrace NDR', level=2)
body_text('Pros:', bold=True)
for item in [
    'Vendor-agnostic integration via syslog, API, and SIEM connectors',
    'Darktrace PREVENT/DETECT/RESPOND form a broader AI security platform',
    'Integrates with major SIEM/SOAR platforms',
    'Expanding into email security, OT, and cloud',
]:
    bullet(item)
body_text('Cons:', bold=True)
for item in [
    'Less native integration depth compared to Cisco in Cisco-heavy environments',
    'SOAR integrations require more manual configuration',
    'Ecosystem is largely Darktrace-proprietary; less open',
]:
    bullet(item)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 4. DEPLOYMENT & OPERATIONS TABLE
# ═════════════════════════════════════════════════════════════════════════════
section_heading('4. Deployment & Operations')

deploy_data = [
    ['Category',                'Cisco SNA',                                    'Darktrace'],
    ['Deployment Complexity',   'Moderate — requires flow infrastructure planning','Low-to-Moderate — passive network tap/SPAN'],
    ['Time to Value',           'Days to weeks (faster if Cisco infra exists)', '2–4 weeks (AI learning period required)'],
    ['Maintenance Overhead',    'Moderate',                                     'Low (self-tuning, but needs oversight)'],
    ['Scalability',             'Excellent for large enterprise',               'Good, but licensing costs scale quickly'],
    ['On-Prem Hardware',        'SMC appliance or virtual manager',             'Darktrace probes + master instance'],
]

tbl2 = doc.add_table(rows=len(deploy_data), cols=3)
tbl2.style = 'Table Grid'
tbl2.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl2)

for i, row in enumerate(tbl2.rows):
    for j, cell in enumerate(row.cells):
        cell.width = col_widths[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt = deploy_data[i][j]
        if i == 0:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif j == 0:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, bold=True, color=CISCO_BLUE, size=9)
        else:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, size=9)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 5. THREAT COVERAGE TABLE
# ═════════════════════════════════════════════════════════════════════════════
section_heading('5. Threat Coverage')

threat_data = [
    ['Threat Type',               'Cisco SNA',    'Darktrace'],
    ['Lateral Movement',          'Strong',        'Strong'],
    ['Encrypted Threats (TLS)',   'Excellent (ETA)','Good'],
    ['C2 Beaconing',              'Strong',        'Strong'],
    ['Insider Threat',            'Strong',        'Strong'],
    ['Zero-Day / Novel Attacks',  'Moderate',      'Excellent'],
    ['OT / ICS',                  'Limited',       'Strong'],
    ['Cloud / SaaS',              'Good (SNA Cloud)','Strong'],
    ['Ransomware',                'Strong',        'Strong'],
    ['Data Exfiltration',         'Strong',        'Strong'],
]

STRENGTH_COLORS = {
    'Excellent':       RGBColor(0x14, 0x69, 0x1A),
    'Excellent (ETA)': RGBColor(0x14, 0x69, 0x1A),
    'Strong':          RGBColor(0x1A, 0x56, 0xDB),
    'Good':            RGBColor(0x07, 0x6C, 0x72),
    'Good (SNA Cloud)':RGBColor(0x07, 0x6C, 0x72),
    'Moderate':        RGBColor(0xB4, 0x5A, 0x09),
    'Limited':         RGBColor(0x9B, 0x1C, 0x1C),
}

tbl3 = doc.add_table(rows=len(threat_data), cols=3)
tbl3.style = 'Table Grid'
tbl3.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl3)

for i, row in enumerate(tbl3.rows):
    for j, cell in enumerate(row.cells):
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt = threat_data[i][j]
        if i == 0:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif j == 0:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, bold=True, color=DARK_GRAY, size=9)
        else:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            color = STRENGTH_COLORS.get(txt, DARK_GRAY)
            bold  = txt in ('Excellent', 'Excellent (ETA)')
            cell_para(cell, txt, bold=bold, color=color, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 6. AUTONOMOUS RESPONSE
# ═════════════════════════════════════════════════════════════════════════════
section_heading('6. Autonomous Response')

response_data = [
    ['Category',          'Cisco SNA',                                              'Darktrace'],
    ['Response Capability','Via ISE policy enforcement (quarantine/segment)',        'Darktrace RESPOND — autonomous micro-actions'],
    ['Speed',             'Near real-time (pxGrid)',                                'Real-time (seconds)'],
    ['Granularity',       'Block/quarantine at network level',                      'Fine-grained (block connections, slow traffic, enforce MFA)'],
    ['Risk of Disruption','Moderate',                                               'Higher — autonomous actions can impact production'],
]

tbl4 = doc.add_table(rows=len(response_data), cols=3)
tbl4.style = 'Table Grid'
tbl4.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl4)

for i, row in enumerate(tbl4.rows):
    for j, cell in enumerate(row.cells):
        cell.width = col_widths[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt = response_data[i][j]
        if i == 0:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif j == 0:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, bold=True, color=CISCO_BLUE, size=9)
        else:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, size=9)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 7. PRICING & LICENSING
# ═════════════════════════════════════════════════════════════════════════════
section_heading('7. Pricing & Licensing')

pricing_data = [
    ['Category',    'Cisco SNA',                           'Darktrace'],
    ['Model',       'Per-device or per-flow license',      'Per-device (node-based)'],
    ['Cost Range',  'Mid-to-high',                         'High (premium pricing)'],
    ['Bundling',    'Available in Cisco Security suites/EAs','Standalone or platform bundle'],
    ['TCO',         'Lower if Cisco EA in place',          'Higher standalone; expensive at scale'],
]

tbl5 = doc.add_table(rows=len(pricing_data), cols=3)
tbl5.style = 'Table Grid'
tbl5.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl5)

for i, row in enumerate(tbl5.rows):
    for j, cell in enumerate(row.cells):
        cell.width = col_widths[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt = pricing_data[i][j]
        if i == 0:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif j == 0:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, bold=True, color=CISCO_BLUE, size=9)
        else:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, size=9)

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 8. SUMMARY SCORECARD
# ═════════════════════════════════════════════════════════════════════════════
section_heading('8. Summary Scorecard')

scorecard_data = [
    ['Category',                'Cisco SNA',    'Darktrace'],
    ['Detection Accuracy',      '4 / 5',        '4 / 5'],
    ['Novel Threat Detection',  '3 / 5',        '5 / 5'],
    ['Integration Ecosystem',   '5 / 5 *',      '3 / 5'],
    ['Ease of Use',             '3 / 5',        '4 / 5'],
    ['Autonomous Response',     '3 / 5',        '4 / 5'],
    ['Value for Money',         '4 / 5',        '3 / 5'],
    ['OT / IoT Coverage',       '2 / 5',        '4 / 5'],
    ['Cloud Coverage',          '4 / 5',        '4 / 5'],
]

tbl6 = doc.add_table(rows=len(scorecard_data), cols=3)
tbl6.style = 'Table Grid'
tbl6.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_border(tbl6)

for i, row in enumerate(tbl6.rows):
    for j, cell in enumerate(row.cells):
        cell.width = col_widths[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        txt = scorecard_data[i][j]
        if i == 0:
            set_cell_bg(cell, HEADER_BG)
            cell_para(cell, txt, bold=True, color=WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        elif j == 0:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, bold=True, color=DARK_GRAY, size=9)
        else:
            set_cell_bg(cell, ALT_ROW if i % 2 == 0 else WHITE)
            cell_para(cell, txt, size=9, align=WD_ALIGN_PARAGRAPH.CENTER)

p = doc.add_paragraph()
r = p.add_run('* In Cisco-heavy environments')
r.font.size = Pt(8)
r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
r.italic = True

doc.add_paragraph()

# ═════════════════════════════════════════════════════════════════════════════
# 9. RECOMMENDATION
# ═════════════════════════════════════════════════════════════════════════════
section_heading('9. Recommendation — When to Choose Each Solution')

section_heading('Choose Cisco Secure Network Analytics if:', level=2)
for item in [
    'Your environment is predominantly Cisco infrastructure',
    'You have an existing Cisco Enterprise Agreement',
    'Encrypted traffic analytics (ETA) is a priority',
    'You want deep ISE/XDR integration for automated policy enforcement',
    'Compliance and audit reporting are key requirements',
]:
    bullet(item)

section_heading('Choose Darktrace if:', level=2)
for item in [
    'You have a mixed/multi-vendor network environment',
    'You need coverage across OT, IoT, cloud, and SaaS in addition to network',
    'Detecting unknown/novel threats is the top priority',
    'You want a visually intuitive interface for SOC analysts',
    'You are evaluating autonomous response capabilities',
]:
    bullet(item)

doc.add_paragraph()

# Bottom line callout
p = doc.add_paragraph()
run = p.add_run(
    'Bottom Line: Cisco SNA wins on integration depth and value in Cisco-heavy environments, '
    'with proven NetFlow-based detection and Talos threat intelligence. '
    'Darktrace wins on AI-driven novel threat detection, vendor-agnostic deployment, and autonomous response '
    '— but at a premium price and with a higher operational tuning burden.'
)
run.bold = True
run.font.size = Pt(10)
run.font.color.rgb = CISCO_BLUE
p.paragraph_format.space_before = Pt(6)

# ── Save ──────────────────────────────────────────────────────────────────────
out_path = '/path/to/workspace/Cisco_SNA_vs_Darktrace_NDR_Comparison.docx'
doc.save(out_path)
print(f'Saved: {out_path}')
