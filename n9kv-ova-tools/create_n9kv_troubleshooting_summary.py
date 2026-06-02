#!/usr/bin/env python3
"""
Cisco Nexus 9000v Deployment Troubleshooting Summary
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


def body(text, bold=False, color=None):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(10)
    if color:
        r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(3)


def bullet(text, color=None):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text)
    r.font.size = Pt(10)
    if color:
        r.font.color.rgb = color
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(2)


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


def table(headers, rows, col_widths=None):
    t = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    t.style = 'Table Grid'
    if col_widths:
        for i, w in enumerate(col_widths):
            t.columns[i].width = w
    for j, h in enumerate(headers):
        cell = t.rows[0].cells[j]
        set_cell_bg(cell, CISCO_BLUE)
        cell.paragraphs[0].clear()
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True; r.font.size = Pt(10); r.font.color.rgb = WHITE
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = t.rows[i].cells[j]
            if i % 2 == 1:
                set_cell_bg(cell, ALT_ROW)
            cell.paragraphs[0].clear()
            p = cell.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(9)
    doc.add_paragraph()


# ─── TITLE ───────────────────────────────────────────────────────────────────
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Cisco Nexus 9000v Deployment')
r.bold = True; r.font.size = Pt(22); r.font.color.rgb = CISCO_BLUE

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Troubleshooting Summary \u2014 Issues, Findings & Actions Tried')
r.bold = True; r.font.size = Pt(13); r.font.color.rgb = DARK_GRAY

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('April 27, 2026  |  Internal Lab \u2014 Atlanta TME')
r.font.size = Pt(11); r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_paragraph()

# ─── EXECUTIVE SUMMARY ───────────────────────────────────────────────────────
heading('Executive Summary')
body(
    'We are deploying a Cisco Nexus 9000v (N9Kv) virtual switch on a vSphere/ESXi environment '
    'in the Atlanta TME lab (host atl-tme-esx2 / 10.90.14.202, vCenter cluster "Atlanta Lab"). '
    'Two distinct issues have been encountered and addressed sequentially:'
)
bullet('OVA deployment fails on the vSphere HTML5 client with an OVF schema validation error '
       '("Duplicate value 0 for element Address")')
bullet('After resolving the deployment error, the Nexus 9500v VM appears to hang during first '
       'boot \u2014 stuck at the loader Boot Time stamp for over an hour')
body(
    'Issue 1 has been fully resolved by repackaging the OVA. Issue 2 is partially resolved: '
    'the kernel boots, but slow / stalled initialization is being driven by an incorrect VM '
    'guest-OS type, virtualized performance counters, and the inherent first-boot duration of '
    'the 9500v chassis simulator. We are currently iterating on guest-OS type values that the '
    'host accepts.'
)

# ─── ENVIRONMENT ─────────────────────────────────────────────────────────────
heading('Environment')
table(
    ['Item', 'Detail'],
    [
        ['Hypervisor', 'VMware ESXi (atl-tme-esx2 / 10.90.14.202)'],
        ['vCenter cluster', 'Atlanta Lab (hosts 10.90.14.201 \u2013 206)'],
        ['N9Kv image', 'nexus9500v64.10.6.3.F.bin (NX-OS 10.6(3)F)'],
        ['Original OVA', 'nexus9500v64.10.6.3.F.ova'],
        ['Repackaged OVA', 'nexus9500v64-10.6.3.F-fixed.ova'],
        ['Datastore path', '/vmfs/volumes/66cc9eb8-1684a210-c726-303ea7130950/nexus9500v64.10.6.3'],
        ['VM resources', '8 vCPU, 16 GB RAM (raised from default 4 vCPU / 8 GB)'],
    ],
    col_widths=[Inches(2.0), Inches(4.5)],
)

# ─── ISSUE 1 ─────────────────────────────────────────────────────────────────
heading('Issue 1 \u2014 OVA Deployment Fails (OVF Schema Error)')

heading('Symptom', level=2)
callout(
    'Issues detected with selected template. Details: \u2212 74:7:VALUE_ILLEGAL: '
    'Duplicate value "0" for element "Address".',
    bg=RGBColor(0xFD, 0xEC, 0xEC), color=RED, bold=True
)
body(
    'Error appears at the "Select a compute resource" step of "Deploy OVF Template" in the '
    'vSphere HTML5 client. Compatibility checks on the host succeed; the failure is purely OVF '
    'schema validation.'
)

heading('Root cause', level=2)
body(
    'The Cisco N9Kv OVA descriptor declares two storage controllers (a SATA controller and '
    'an IDE controller) that both have <rasd:Address>0</rasd:Address>. The OVF 1.x specification '
    'requires Address values to be unique within the controller scope. Older vCenter validators '
    'tolerated this, but vCenter 7.0 U2 and all 8.x releases enforce it strictly and reject the OVA.'
)

heading('Resolution \u2014 Status: Fixed', level=2)
body(
    'We extracted the OVA, edited the OVF to make the IDE controller Address unique, '
    'regenerated the manifest, and repackaged the file with ovftool. The corrected OVA deploys '
    'cleanly on vCenter 7.0 U2+ with no per-user workarounds. Procedure documented in '
    '"Cisco_N9Kv_OVA_Repackaging_Procedure.docx".'
)
bullet('Step 1: Extracted .ova (it is a tar archive)', color=GREEN_OK)
bullet('Step 2: Edited the .ovf and changed the duplicate <rasd:Address>0</rasd:Address> to 1', color=GREEN_OK)
bullet('Step 3: Validated OVF with: ovftool --schemaValidate *.ovf', color=GREEN_OK)
bullet('Step 4: Regenerated SHA256 manifest (.mf), removed obsolete .cert', color=GREEN_OK)
bullet('Step 5: Repackaged with: ovftool --acceptAllEulas --skipManifestCheck *.ovf out.ova', color=GREEN_OK)
bullet('Step 6: Verified deployment on Atlanta Lab cluster \u2014 success', color=GREEN_OK)

# ─── ISSUE 2 ─────────────────────────────────────────────────────────────────
heading('Issue 2 \u2014 Nexus 9500v Stuck at Boot Time / Long First Boot')

heading('Symptom', level=2)
body(
    'After successful deployment, the VM powers on, the loader prints the directory and image '
    'validation, then prints "Boot Time:" with a timestamp \u2014 and the console then sits idle '
    'for 60+ minutes with no further output.'
)
code_block(
    'loader > boot bootflash:nxos64-cs.10.6.3.F.bin\n'
    'Booting bootflash:nxos64-cs.10.6.3.F.bin\n'
    'Trying diskboot\n'
    ' Filesystem type is ext2fs, partition type 0x83\n'
    'Image valid\n'
    'Boot Time: 4/27/2026  18:0:17\n'
    '_'
)

heading('Diagnostic findings from vmware.log', level=2)
body('We pulled vmware.log from the host to confirm whether the VM is hung or just slow:')
bullet('SATA controller initialized cleanly (sata0 ports COMRESET / Exiting COMRESET sequence completed normally)', color=GREEN_OK)
bullet('Kernel mounted root filesystem (first write recorded against nexus9500v64.10.6.3.vmdk)', color=GREEN_OK)
bullet('VMware Tools handshake briefly transitioned 0 \u2192 1 then back to 0 (NX-OS Tools service started, then stalled)', color=ORANGE)
bullet('Repeated "VPMC: The guest wrote to the event selector of in-use virtual performance counter 0, which is disallowed" '
       'errors across all vCPUs', color=RED)
bullet('No kernel panic, triple fault, or monitor-mode failure observed', color=GREEN_OK)
body(
    'Conclusion: the VM is NOT crashed. The kernel is alive, but initialization is being delayed '
    'by repeated VPMC denials (caused by "Enable virtualized CPU performance counters" being on) '
    'and by an incorrect generic guest OS type that prevents vCenter from exposing the right '
    'CPU features and Linux scheduling hints to the guest.'
)

heading('Compounding factor \u2014 9500v vs 9300v', level=2)
body(
    'The image we are booting is the Nexus 9500v (modular chassis simulator), not the 9300v. '
    'The 9500v simulates supervisors plus line cards and has a 30\u201360 minute first-boot time '
    'even when configured perfectly. The 9300v would boot in 8\u201315 minutes for the same lab use case.'
)

heading('Things we have tried', level=2)
table(
    ['#', 'Action', 'Result'],
    [
        ['1', 'Increased VM resources to 8 vCPU / 16 GB RAM', 'Required; partial improvement'],
        ['2', 'Confirmed firmware = EFI (not BIOS) in VM Options', 'Confirmed correct'],
        ['3', 'Confirmed all NICs are vmxnet3', 'Confirmed correct'],
        ['4', 'Enabled "Expose hardware-assisted virtualization to the guest OS"', 'Confirmed enabled'],
        ['5', 'Set CPU/MMU Virtualization to "Hardware CPU and MMU"', 'Confirmed configured'],
        ['6', 'Verified host has VT-x enabled (esxcli hardware cpu global get)', 'Confirmed enabled'],
        ['7', 'Pulled vmware.log \u2014 confirmed no panic, identified VPMC errors', 'Root cause identified'],
        ['8', 'Disabled virtualized CPU performance counters (vpmc.enable = "FALSE")', 'In progress'],
        ['9', 'Tried changing guestOS from "other-64" to "other5xLinux64Guest"', 'Rejected by host \u2014 not supported'],
        ['10', 'Falling back to guestOS = "other4xlinux-64" (Other 4.x Linux 64-bit)', 'In progress'],
        ['11', 'Considering switching from 9500v to 9300v image', 'Open / pending decision'],
    ],
    col_widths=[Inches(0.4), Inches(3.6), Inches(2.5)],
)

heading('Current working theory', level=2)
body(
    'Combination of three factors caused the apparent hang:'
)
bullet('Incorrect VM guest OS type ("other-64" generic) \u2014 vCenter exposes minimal CPU '
       'features and no Linux scheduling hints, which severely slows NX-OS init', color=RED)
bullet('Virtualized CPU performance counters enabled \u2014 NX-OS attempts to write performance '
       'event selectors that vCenter denies, causing repeated init retries', color=RED)
bullet('9500v inherent first-boot time of 30\u201360 minutes was being interpreted as a hang', color=ORANGE)

heading('Pending action items', level=2)
bullet('Set guestOS to a value the host actually supports (most likely other4xlinux-64) and confirm with '
       'vim-cmd hostsvc/datacenter/envbrowser | grep linux64')
bullet('Disable virtualized CPU performance counters in VM Options or via vpmc.enable = "FALSE" in the VMX')
bullet('Power on and wait the full 45\u201360 minutes for first boot before declaring failure')
bullet('Watch host CPU graph during boot \u2014 sustained 30\u201380% indicates active boot, ~0% indicates a true hang')
bullet('If still failing, capture serial console output by adding serial0.* lines to the VMX')
bullet('Bake the correct guestOS value into the OVF descriptor of the repackaged OVA so future '
       'deployments do not need per-VM editing')
bullet('Decision: continue with 9500v, or switch lab use case to the lighter 9300v image')

# ─── KEY VMX CHANGES ─────────────────────────────────────────────────────────
heading('Recommended VMX Settings (Final)')
body(
    'These are the VMX parameters we have converged on for this lab. They should be applied to '
    'the deployed VM \u2014 or, ideally, baked into the OVF descriptor of the redistributable OVA.'
)
code_block(
    'guestOS              = "other4xlinux-64"   # adjust per host support\n'
    'firmware             = "efi"\n'
    'numvcpus             = "8"\n'
    'cpuid.coresPerSocket = "8"\n'
    'memSize              = "16384"\n'
    'vhv.enable           = "TRUE"\n'
    'vpmc.enable          = "FALSE"\n'
    'monitor.virtual_exec = "hardware"\n'
    'monitor.virtual_mmu  = "hardware"'
)

# ─── REFERENCES ──────────────────────────────────────────────────────────────
heading('Companion Documents')
bullet('Cisco_N9Kv_OVA_Deployment_Fix_Options.docx \u2014 high-level fix options for Issue 1')
bullet('Cisco_N9Kv_OVA_Repackaging_Procedure.docx \u2014 step-by-step OVA repackaging guide for Issue 1')

# ─── ASK ─────────────────────────────────────────────────────────────────────
heading('Asks for the Reviewer')
bullet('Confirm which guestOS values are supported on our current ESXi build (we are seeing '
       'other5xLinux64Guest rejected)')
bullet('Confirm whether other teams are using the 9500v or the 9300v for similar lab use cases')
bullet('Sanity-check the recommended VMX settings above against any internal lab standards')
bullet('Advise whether we should pursue the OVF-level guestOS change in the redistributable OVA, '
       'or leave it as a per-deployment manual step')

# ─── SAVE ────────────────────────────────────────────────────────────────────
out = 'Cisco_N9Kv_Troubleshooting_Summary.docx'
doc.save(out)
print(f'\u2705 Saved: {out}')
