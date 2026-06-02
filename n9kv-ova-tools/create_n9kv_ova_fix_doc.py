#!/usr/bin/env python3
"""
Cisco Nexus 9000v OVA Deployment Error — Fix Options
Word document generator.
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

for sec in doc.sections:
    sec.top_margin    = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin   = Cm(2.5)
    sec.right_margin  = Cm(2.5)

CISCO_BLUE = RGBColor(0x00, 0x46, 0x7F)
DARK_GRAY  = RGBColor(0x33, 0x33, 0x33)
GREEN_OK   = RGBColor(0x14, 0x69, 0x1A)
ORANGE     = RGBColor(0xC0, 0x55, 0x00)
RED        = RGBColor(0x9B, 0x1C, 0x1C)
ALT_ROW    = RGBColor(0xE8, 0xF1, 0xF8)
CODE_BG    = RGBColor(0xF5, 0xF5, 0xF5)


def set_cell_bg(cell, rgb: RGBColor):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}")
    tcPr.append(shd)


def heading(text, level=1):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.color.rgb = CISCO_BLUE if level == 1 else DARK_GRAY
    r.font.size = Pt(16 if level == 1 else 12)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    return p


def body(text, bold=False, color=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(10)
    if color:
        r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(3)
    return p


def bullet(text, color=None):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text)
    r.font.size = Pt(10)
    if color:
        r.font.color.rgb = color
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(2)
    return p


def numbered(text):
    p = doc.add_paragraph(style='List Number')
    r = p.add_run(text)
    r.font.size = Pt(10)
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(2)
    return p


def code_block(text):
    tbl = doc.add_table(rows=1, cols=1)
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, CODE_BG)
    cell.paragraphs[0].clear()
    p = cell.paragraphs[0]
    r = p.add_run(text)
    r.font.name = 'Courier New'
    r.font.size = Pt(9)
    r.font.color.rgb = DARK_GRAY
    rPr = r._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Courier New')
    rFonts.set(qn('w:hAnsi'), 'Courier New')
    rPr.append(rFonts)
    doc.add_paragraph()


def callout(text, bg=ALT_ROW, color=DARK_GRAY, bold=False):
    tbl = doc.add_table(rows=1, cols=1)
    cell = tbl.rows[0].cells[0]
    set_cell_bg(cell, bg)
    cell.paragraphs[0].clear()
    p = cell.paragraphs[0]
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(10)
    r.font.color.rgb = color
    doc.add_paragraph()


# ─── TITLE ────────────────────────────────────────────────────────────────────
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Cisco Nexus 9000v OVA Deployment')
r.bold = True; r.font.size = Pt(24); r.font.color.rgb = CISCO_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Resolving the OVF "Duplicate value \u22120\u22121 for element Address" Error on VMware')
r.bold = True; r.font.size = Pt(14); r.font.color.rgb = DARK_GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('April 2026  |  Technical Reference')
r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_paragraph()

# ─── PROBLEM ──────────────────────────────────────────────────────────────────
heading('Problem')
body(
    'When deploying the Cisco Nexus 9000v (N9Kv) OVA through the vSphere HTML5 client on '
    'vCenter 7.0 U2+ or 8.x, deployment fails at the "Select a compute resource" step with '
    'the following error:'
)
callout(
    'Issues detected with selected template. Details: \u2212 74:7:VALUE_ILLEGAL: '
    'Duplicate value "0" for element "Address".',
    bg=RGBColor(0xFD, 0xEC, 0xEC), color=RED, bold=True
)
body(
    'The "Compatibility checks succeeded" message confirms the ESXi host is healthy. '
    'The error is purely an OVF descriptor validation issue: newer vCenter validators are '
    'stricter about OVF schema and reject the OVA because two SATA/IDE controllers in the '
    'descriptor share the same Address = 0 value.'
)

# ─── FIX OPTIONS ──────────────────────────────────────────────────────────────
heading('Fix Options')
body('The following options are listed in order of preference \u2014 try Option 1 first.', bold=True)

# Option 1
heading('Option 1 \u2014 Deploy with ovftool from the CLI (most reliable)', level=2)
body(
    'The CLI ovftool is more permissive than the HTML5 client and will accept the OVA '
    'without modification.'
)
code_block(
    'ovftool \\\n'
    '  --acceptAllEulas \\\n'
    '  --allowExtraConfig \\\n'
    '  --skipManifestCheck \\\n'
    '  --noSSLVerify \\\n'
    '  --X:enableHiddenProperties \\\n'
    '  --X:waitForIp \\\n'
    '  --name=n9kv-01 \\\n'
    '  --datastore=<datastore> \\\n'
    '  --network="VM Network=<mgmt-portgroup>" \\\n'
    '  --diskMode=thin \\\n'
    '  nexus9300v64.<version>.ova \\\n'
    '  "vi://administrator@vsphere.local:<password>@<vcenter-fqdn>/<datacenter>/host/<cluster>/"'
)
callout(
    'Recommendation: Start here. ovftool bypasses the stricter HTML5 client validator '
    'and is the fastest path to a successful deployment.',
    bg=RGBColor(0xE0, 0xF0, 0xE0), color=GREEN_OK, bold=True
)

# Option 2
heading('Option 2 \u2014 Edit the OVF to remove the duplicate Address', level=2)
body('If ovftool is unavailable, repackage the OVA with a corrected OVF descriptor:')
numbered('Rename the .ova to .tar and extract it (or run: tar -xvf file.ova).')
numbered('Open the .ovf file and locate the two <rasd:Address>0</rasd:Address> entries on the '
         'SATA/IDE controllers (around line 74).')
numbered('Change one of them to <rasd:Address>1</rasd:Address>.')
numbered('Delete the .mf (manifest) file \u2014 or recompute its SHA \u2014 since the OVF has changed.')
numbered('Deploy the loose .ovf directly through vCenter (Deploy OVF Template \u2192 select all '
         'extracted files: .ovf, .vmdk(s)).')

# Option 3
heading('Option 3 \u2014 Use a newer N9Kv OVA image', level=2)
body(
    'Cisco has corrected the OVF descriptor in more recent N9Kv builds. Download the latest '
    'image from the Cisco Software Download portal:'
)
bullet('Builds 10.3(x)F / 10.4(x)F and later contain a corrected OVF descriptor', color=GREEN_OK)
bullet('If you are using an older 9.3 OVA, upgrading the image is the cleanest long-term fix', color=GREEN_OK)
bullet('Verify the SHA of the downloaded OVA matches the published checksum', color=GREEN_OK)

# Option 4
heading('Option 4 \u2014 Deploy directly to the ESXi host (bypass vCenter)', level=2)
body(
    'Connecting the HTML5 client directly to the ESXi host often bypasses the stricter vCenter '
    'OVF validator and accepts the OVA.'
)
bullet('Browse to https://<esxi-ip>/ui and log in as root')
bullet('Use Create/Register VM \u2192 Deploy a virtual machine from an OVF or OVA file')
bullet('Migrate the VM into vCenter management after deployment if required')

# ─── SUMMARY TABLE ────────────────────────────────────────────────────────────
heading('Summary of Options')
tbl = doc.add_table(rows=5, cols=4)
tbl.style = 'Table Grid'
headers = ['Option', 'Method', 'Effort', 'Reliability']
rows_data = [
    ['1', 'ovftool CLI deployment', 'Low', 'High (recommended)'],
    ['2', 'Edit OVF, remove duplicate Address', 'Medium', 'High'],
    ['3', 'Upgrade to newer N9Kv OVA build', 'Low', 'High (long-term fix)'],
    ['4', 'Deploy directly to ESXi host', 'Low', 'Medium'],
]
for j, h in enumerate(headers):
    cell = tbl.rows[0].cells[j]
    set_cell_bg(cell, CISCO_BLUE)
    cell.paragraphs[0].clear()
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    r.bold = True; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
for i, row in enumerate(rows_data, start=1):
    for j, val in enumerate(row):
        cell = tbl.rows[i].cells[j]
        if i % 2 == 1:
            set_cell_bg(cell, ALT_ROW)
        cell.paragraphs[0].clear()
        p = cell.paragraphs[0]
        r = p.add_run(val)
        r.font.size = Pt(10)
        if j == 0:
            r.bold = True
            r.font.color.rgb = CISCO_BLUE

doc.add_paragraph()

# ─── ROOT CAUSE ───────────────────────────────────────────────────────────────
heading('Root Cause Reference')
body(
    'OVF 1.x specifies that each <rasd:Address> value must be unique within its parent '
    'controller scope. Older Cisco N9Kv OVA descriptors include two storage controllers (SATA + IDE) '
    'that both declare Address = 0. This was tolerated by older vSphere validators but is rejected '
    'starting with vCenter 7.0 U2 and all 8.x releases. The fix is either to bypass the validator '
    '(Option 1, 4), correct the descriptor (Option 2), or use a Cisco build where the descriptor '
    'has been corrected (Option 3).'
)

# ── Save ──
out = 'Cisco_N9Kv_OVA_Deployment_Fix_Options.docx'
doc.save(out)
print(f'\u2705 Saved: {out}')
