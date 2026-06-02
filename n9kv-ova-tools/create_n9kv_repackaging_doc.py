#!/usr/bin/env python3
"""
Cisco Nexus 9000v OVA — Repackaging Procedure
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
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)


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
    rFonts.set(qn('w:cs'), 'Courier New')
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


def step_heading(num, text):
    p = doc.add_paragraph()
    r = p.add_run(f'Step {num} \u2014 {text}')
    r.bold = True
    r.font.color.rgb = CISCO_BLUE
    r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)


# ─── TITLE ───────────────────────────────────────────────────────────────────
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Cisco Nexus 9000v OVA')
r.bold = True; r.font.size = Pt(24); r.font.color.rgb = CISCO_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Repackaging Procedure \u2014 Permanent Fix for the\n"Duplicate Address" OVF Validation Error')
r.bold = True; r.font.size = Pt(14); r.font.color.rgb = DARK_GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('April 2026  |  Internal Engineering Procedure')
r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_paragraph()

# ─── OBJECTIVE ───────────────────────────────────────────────────────────────
heading('Objective')
body(
    'This procedure produces a single, corrected Cisco Nexus 9000v (N9Kv) OVA file that '
    'end users can deploy directly through the vSphere HTML5 client on vCenter 7.0 U2+ or 8.x '
    'without any flags, edits, or workarounds. The fix permanently resolves the OVF '
    'descriptor error:'
)
callout(
    'Issues detected with selected template. Details: \u2212 74:7:VALUE_ILLEGAL: '
    'Duplicate value "0" for element "Address".',
    bg=RGBColor(0xFD, 0xEC, 0xEC), color=RED, bold=True
)

# ─── PREREQUISITES ───────────────────────────────────────────────────────────
heading('Prerequisites')
bullet('A Linux, macOS, or Windows workstation with at least 20 GB free disk space')
bullet('Administrator / sudo access to install software')
bullet('VMware ovftool 4.6.0 or later (download instructions below)')
bullet('A text editor (vim, nano, Notepad++, or VS Code)')
bullet('Standard utilities: tar, sha256sum (Linux) / shasum (macOS) / 7-Zip (Windows)')
bullet('The original Cisco N9Kv OVA file (e.g. nexus9300v64.10.3.5.M.ova)')

# ─── DOWNLOAD TOOLS ──────────────────────────────────────────────────────────
heading('Download & Install Required Tools')

heading('VMware ovftool', level=2)
body(
    'ovftool is VMware\'s official OVF/OVA command-line utility. As of 2024, it is '
    'distributed by Broadcom under the VMware brand and requires a free Broadcom Support '
    'Portal account.'
)

heading('Option A \u2014 Broadcom Support Portal (official source)', level=2)
bullet('Browse to: https://support.broadcom.com/')
bullet('Sign in (or create a free account) and accept the VMware customer agreement')
bullet('Navigate to: My Downloads \u2192 search for "OVF Tool"')
bullet('Select the latest version (4.6.x or newer) for your OS \u2014 Linux 64-bit, macOS, or Windows')
bullet('Download the installer (.bundle for Linux, .dmg for macOS, .msi for Windows)')

heading('Option B \u2014 Bundled with vSphere installations', level=2)
body('If you already have vSphere installed locally, ovftool may be present:')
code_block(
    '# Linux / macOS default install paths\n'
    '/usr/bin/ovftool\n'
    '/Applications/VMware\\ OVF\\ Tool/ovftool\n'
    '\n'
    '# Windows default install path\n'
    'C:\\Program Files\\VMware\\VMware OVF Tool\\ovftool.exe'
)

heading('Install on Linux (Ubuntu / RHEL)', level=2)
code_block(
    'chmod +x VMware-ovftool-4.6.x-xxxxxxx-lin.x86_64.bundle\n'
    'sudo ./VMware-ovftool-4.6.x-xxxxxxx-lin.x86_64.bundle\n'
    '# Accept EULA when prompted\n'
    '\n'
    '# Verify\n'
    'ovftool --version'
)

heading('Install on macOS', level=2)
code_block(
    '# Mount the .dmg and drag "VMware OVF Tool" into /Applications\n'
    '# Then add to PATH (zsh)\n'
    'echo \'export PATH="/Applications/VMware OVF Tool:$PATH"\' >> ~/.zshrc\n'
    'source ~/.zshrc\n'
    '\n'
    '# Verify\n'
    'ovftool --version'
)

heading('Install on Windows', level=2)
bullet('Run the .msi installer with default options')
bullet('Add C:\\Program Files\\VMware\\VMware OVF Tool to your PATH environment variable')
bullet('Open a new PowerShell window and run: ovftool --version')

heading('Other Required Utilities', level=2)

body('Linux (Debian / Ubuntu):', bold=True)
code_block('sudo apt-get update && sudo apt-get install -y tar coreutils vim')

body('Linux (RHEL / CentOS / Rocky):', bold=True)
code_block('sudo yum install -y tar coreutils vim')

body('macOS \u2014 tar and shasum are pre-installed. For a richer editor:', bold=True)
code_block('brew install vim   # optional')

body('Windows \u2014 install 7-Zip and a text editor:', bold=True)
bullet('7-Zip: https://www.7-zip.org/')
bullet('Notepad++: https://notepad-plus-plus.org/')
bullet('Or use built-in tar.exe (Windows 10 1803+) and certutil for SHA256')

# ─── PROCEDURE ───────────────────────────────────────────────────────────────
heading('Repackaging Procedure')

step_heading(1, 'Create a clean working directory')
body('Keep the original OVA untouched in case you need to start over.')
code_block(
    'mkdir -p ~/n9kv-repack && cd ~/n9kv-repack\n'
    'cp /path/to/original/nexus9300v64.10.3.5.M.ova ./original.ova'
)

step_heading(2, 'Extract the OVA')
body('An OVA is a TAR archive. Extract it into a sub-folder:')
code_block(
    'mkdir extracted && cd extracted\n'
    'tar -xvf ../original.ova\n'
    'ls -la'
)
body('You should see files similar to:')
code_block(
    'nexus9300v64.10.3.5.M.ovf       <-- descriptor (XML)\n'
    'nexus9300v64.10.3.5.M.mf        <-- manifest (SHA hashes)\n'
    'nexus9300v64.10.3.5.M.cert      <-- optional signing cert\n'
    'nexus9300v64.10.3.5.M-disk1.vmdk\n'
    'nexus9300v64.10.3.5.M-disk2.vmdk   (if present)'
)

step_heading(3, 'Back up the original OVF')
code_block('cp *.ovf ovf.backup')

step_heading(4, 'Locate the duplicate <rasd:Address> entries')
body('Open the .ovf file in your editor:')
code_block('vim *.ovf')
body(
    'Search for "rasd:Address". You will find multiple <Item> blocks. Look for the two '
    'storage controllers (typically SATA and IDE) that both declare '
    '<rasd:Address>0</rasd:Address>. The error message "74:7:VALUE_ILLEGAL" points to '
    'line 74, column 7 \u2014 the second occurrence.'
)
body('A typical conflicting pair looks like:')
code_block(
    '<Item>\n'
    '  <rasd:Address>0</rasd:Address>\n'
    '  <rasd:Description>SATA Controller</rasd:Description>\n'
    '  <rasd:ElementName>sataController0</rasd:ElementName>\n'
    '  <rasd:InstanceID>4</rasd:InstanceID>\n'
    '  <rasd:ResourceType>20</rasd:ResourceType>\n'
    '</Item>\n'
    '<Item>\n'
    '  <rasd:Address>0</rasd:Address>\n'
    '  <rasd:Description>IDE Controller</rasd:Description>\n'
    '  <rasd:ElementName>ideController0</rasd:ElementName>\n'
    '  <rasd:InstanceID>5</rasd:InstanceID>\n'
    '  <rasd:ResourceType>5</rasd:ResourceType>\n'
    '</Item>'
)

step_heading(5, 'Change the duplicate Address value')
body('Edit the second controller\'s Address from 0 to 1:')
code_block(
    '<Item>\n'
    '  <rasd:Address>1</rasd:Address>      <!-- changed from 0 to 1 -->\n'
    '  <rasd:Description>IDE Controller</rasd:Description>\n'
    '  <rasd:ElementName>ideController0</rasd:ElementName>\n'
    '  <rasd:InstanceID>5</rasd:InstanceID>\n'
    '  <rasd:ResourceType>5</rasd:ResourceType>\n'
    '</Item>'
)
callout(
    'Important: Do NOT change InstanceID, ResourceType, or any disk Parent references \u2014 '
    'only the Address value. Disks reference their controller via Parent (the controller\'s '
    'InstanceID), not via Address, so this change is safe.',
    bg=RGBColor(0xFF, 0xF4, 0xCE), color=ORANGE, bold=True
)

step_heading(6, 'Validate the OVF')
code_block('ovftool --schemaValidate *.ovf')
body('You should see "Completed successfully". Fix any other validation errors before continuing.')

step_heading(7, 'Recompute the manifest (.mf) hashes')
body(
    'The .mf file contains SHA256 hashes of every file in the archive. Because you modified '
    'the .ovf, its hash is now wrong and vCenter will reject the package. Regenerate it.'
)

body('Linux:', bold=True)
code_block(
    'rm -f *.mf\n'
    'for f in *.ovf *.vmdk; do\n'
    '  echo "SHA256($f)= $(sha256sum \"$f\" | awk \'{print $1}\')"\n'
    'done > nexus9300v64.10.3.5.M.mf\n'
    'cat *.mf'
)

body('macOS:', bold=True)
code_block(
    'rm -f *.mf\n'
    'for f in *.ovf *.vmdk; do\n'
    '  echo "SHA256($f)= $(shasum -a 256 \"$f\" | awk \'{print $1}\')"\n'
    'done > nexus9300v64.10.3.5.M.mf\n'
    'cat *.mf'
)

body('Windows (PowerShell):', bold=True)
code_block(
    'Remove-Item *.mf -Force\n'
    'Get-ChildItem *.ovf,*.vmdk | ForEach-Object {\n'
    '    $hash = (Get-FileHash $_.Name -Algorithm SHA256).Hash.ToLower()\n'
    '    "SHA256($($_.Name))= $hash"\n'
    '} | Out-File -Encoding ASCII nexus9300v64.10.3.5.M.mf'
)

callout(
    'Name the manifest file with the SAME base name as the .ovf file. Verify it lists every '
    '.ovf and .vmdk file with correct SHA256 values.',
    bg=ALT_ROW, color=CISCO_BLUE, bold=True
)

step_heading(8, 'Remove the certificate (if present)')
body(
    'If the original OVA was signed, the .cert file is now invalid because the OVF/MF '
    'hashes have changed. Either delete it or re-sign it. For internal distribution, '
    'removing the cert is acceptable.'
)
code_block('rm -f *.cert')

step_heading(9, 'Repackage as a new OVA')
body(
    'Let ovftool rebuild the OVA \u2014 it will produce a properly-ordered, valid archive '
    'with a correctly-embedded manifest and TAR entry order required by the OVA spec.'
)
code_block(
    'cd ..\n'
    'ovftool \\\n'
    '  --acceptAllEulas \\\n'
    '  --skipManifestCheck \\\n'
    '  extracted/nexus9300v64.10.3.5.M.ovf \\\n'
    '  nexus9300v64-10.3.5.M-fixed.ova'
)
body('To produce a smaller distributable file, add compression:')
code_block(
    'ovftool \\\n'
    '  --acceptAllEulas \\\n'
    '  --skipManifestCheck \\\n'
    '  --compress=9 \\\n'
    '  extracted/nexus9300v64.10.3.5.M.ovf \\\n'
    '  nexus9300v64-10.3.5.M-fixed.ova'
)

step_heading(10, 'Verify the repackaged OVA')
code_block(
    'ovftool --schemaValidate nexus9300v64-10.3.5.M-fixed.ova\n'
    'ovftool nexus9300v64-10.3.5.M-fixed.ova        # prints OVA summary'
)
body('Both commands should succeed with no errors.')

step_heading(11, 'Test deploy through the vCenter HTML5 client')
body(
    'Upload nexus9300v64-10.3.5.M-fixed.ova and run through Deploy OVF Template. '
    'The error should no longer appear. Power on the VM and confirm:'
)
bullet('Boot reaches "loader>" then loads NX-OS')
bullet('Console reaches the "switch#" prompt')
bullet('mgmt0 interface receives DHCP or accepts manual configuration')

step_heading(12, 'Generate a checksum and distribute')
body('Hand out a single file plus its checksum so users can verify integrity:')
code_block(
    '# Linux\n'
    'sha256sum nexus9300v64-10.3.5.M-fixed.ova > nexus9300v64-10.3.5.M-fixed.ova.sha256\n'
    '\n'
    '# macOS\n'
    'shasum -a 256 nexus9300v64-10.3.5.M-fixed.ova > nexus9300v64-10.3.5.M-fixed.ova.sha256\n'
    '\n'
    '# Windows (PowerShell)\n'
    '(Get-FileHash nexus9300v64-10.3.5.M-fixed.ova -Algorithm SHA256).Hash | \\\n'
    '    Out-File nexus9300v64-10.3.5.M-fixed.ova.sha256'
)
callout(
    'End users now perform a normal "Deploy OVF Template" with no flags, no edits, and no '
    'extra steps. The repackaged OVA is fully self-contained and HTML5-client compatible.',
    bg=RGBColor(0xE0, 0xF0, 0xE0), color=GREEN_OK, bold=True
)

# ─── TROUBLESHOOTING ─────────────────────────────────────────────────────────
heading('Troubleshooting')

tbl = doc.add_table(rows=5, cols=2)
tbl.style = 'Table Grid'
headers = ['Symptom', 'Fix']
issues = [
    ['ovftool reports "manifest hash mismatch" when repackaging',
     'Re-run Step 7. Ensure the .mf file is named identically to the .ovf and lists every file.'],
    ['Repackaged OVA still throws the same Address error',
     'You edited the wrong <Item> block. Search again for ALL occurrences of '
     '<rasd:Address>0</rasd:Address> and ensure no two controllers share the same value.'],
    ['New OVA file is much larger than the original',
     'Use --compress=9 when running ovftool in Step 9.'],
    ['Disk references break after the edit',
     'You modified InstanceID instead of Address. Restore from ovf.backup and try again, '
     'changing ONLY the <rasd:Address> line.'],
]
for j, h in enumerate(headers):
    cell = tbl.rows[0].cells[j]
    set_cell_bg(cell, CISCO_BLUE)
    cell.paragraphs[0].clear()
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h)
    r.bold = True; r.font.size = Pt(10); r.font.color.rgb = WHITE

for i, row in enumerate(issues, start=1):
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

# ─── ROOT CAUSE ──────────────────────────────────────────────────────────────
heading('Background \u2014 Why This Error Occurs')
body(
    'The OVF 1.x specification requires that each <rasd:Address> value be unique within its '
    'parent controller scope. Older Cisco N9Kv OVA descriptors include two storage controllers '
    '(SATA + IDE) that both declare Address = 0. This was tolerated by older vSphere validators '
    'but is rejected starting with vCenter 7.0 U2 and all 8.x releases. Repackaging the OVA with '
    'a corrected descriptor produces a permanent, distributable fix that works on all current '
    'vCenter versions.'
)

# ─── SAVE ───────────────────────────────────────────────────────────────────
out = 'Cisco_N9Kv_OVA_Repackaging_Procedure.docx'
doc.save(out)
print(f'\u2705 Saved: {out}')
