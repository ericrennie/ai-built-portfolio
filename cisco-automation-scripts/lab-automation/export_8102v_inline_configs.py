#!/usr/bin/env python3
"""
Export the Option 1 (in-line uplink insertion) router configurations
for idr-2-core-0 (Phys 8000) and idr-2-core-0-2 (CML 8102v) to a Word document.
"""

from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTPUT = "TME_Lab_Option1_8102v_Inline_Configs.docx"

CISCO_BLUE = RGBColor(0x00, 0x46, 0x7F)
DARK_GRAY  = RGBColor(0x33, 0x33, 0x33)
CODE_BG    = "F2F4F8"

PHYS_CONFIG = """hostname idr-2-core-0
domain name example.com
username admin
 group root-lr
 group cisco-support
 secret 10 $6$tkAi71AXPmsaA71.$6vFgadU.90zcVXaaUBxNoXptuw8vdVlpRK9W/4M5ixOyjtVuMs4drV7vCiL.eHDZcqU3IcCd73fWt9b1KtKLD.
!
vrf MGMT
 address-family ipv4 unicast
 !
!
fpd auto-upgrade enable
!
flow exporter-map Purple1-EXP
 version v9
  template data timeout 60
 !
 transport udp 2055
 source TenGigE0/0/0/8
 destination 10.0.112.75
!
flow monitor-map Purple1-MON
 record ipv4 extended
 exporter Purple1-EXP
 cache timeout active 60
 cache timeout inactive 15
!
sampler-map Purple1-SAMP
 random 1 out-of 1
!
interface MgmtEth0/RP0/CPU0/0
 vrf MGMT
 ipv4 address 10.0.112.81 255.255.255.224
 lldp
  enable
 !
!
! ── CHANGED: was uplink to labgw Ens3 (.202/30, area 0)
!    now P2P to virtual idr-2-core-0-2 (.233/30, area 0)
interface TenGigE0/0/0/4
 description P2P to idr-2-core-0-2 (CML 8102v) - upstream toward labgw
 ipv4 address 10.0.113.233 255.255.255.252
 lldp
  enable
 !
 flow ipv4 monitor Purple1-MON sampler Purple1-SAMP ingress
!
! ── UNCHANGED: downlink to physical Nexus 9k (Client/Attacker)
interface TenGigE0/0/0/5
 description Downlink to Attacker/Client Vlans (Physical Nexus 9k)
 ipv4 address 10.0.113.217 255.255.255.252
 lldp
  enable
 !
 flow ipv4 monitor Purple1-MON sampler Purple1-SAMP ingress
!
interface TenGigE0/0/0/6
 description Downlink to Server Vlan
 ipv4 address 10.0.113.213 255.255.255.252
 lldp
  enable
 !
 flow ipv4 monitor Purple1-MON sampler Purple1-SAMP ingress
!
interface TenGigE0/0/0/7
 description Downlink to Wifi Vlan
 ipv4 address 10.0.113.209 255.255.255.252
 lldp
  enable
 !
 flow ipv4 monitor Purple1-MON sampler Purple1-SAMP ingress
!
interface TenGigE0/0/0/8
 description Downlink to Management Vlan
 ipv4 address 10.0.113.205 255.255.255.252
 lldp
  enable
 !
 flow ipv4 monitor Purple1-MON sampler Purple1-SAMP ingress
!
interface TenGigE0/0/0/9
 lldp
  enable
 !
!
interface HundredGigE0/0/0/0
 shutdown
!
interface HundredGigE0/0/0/1
 shutdown
!
interface HundredGigE0/0/0/2
 shutdown
!
interface HundredGigE0/0/0/3
 shutdown
!
! (TwentyFiveGigE 0/0/0/10..27 + GigE 0/0/0/28..31 — all shutdown, unchanged)
!
router static
 vrf MGMT
  address-family ipv4 unicast
   0.0.0.0/0 10.0.112.65
  !
 !
!
router ospf 1
 ! ── CHANGED: router-id (was 10.0.113.202; now reflects new uplink IP)
 router-id 10.0.113.233
 address-family ipv4 unicast
 !
 ! Backbone now points at the virtual 8102v over the new P2P
 area 0
  ! ── CHANGED: Te0/0/0/4 now P2P to virt instead of broadcast to labgw
  interface TenGigE0/0/0/4
   network point-to-point
  !
 !
 area 1
  stub no-summary
  interface TenGigE0/0/0/8
   network broadcast
  !
 !
 area 2
  stub no-summary
  interface TenGigE0/0/0/5
   network broadcast
  !
 !
 area 3
  stub no-summary
  interface TenGigE0/0/0/6
   network broadcast
  !
 !
 area 4
  stub no-summary
  interface TenGigE0/0/0/7
   network broadcast
  !
 !
!
ssh server v2
ssh server vrf MGMT
end
"""

VIRT_CONFIG = """!! IOS XR Configuration 24.3.1
!
hostname idr-2-core-0-2
logging console disable
!
username cisco
 group root-lr
 group cisco-support
 secret 10 $6$37XGH1mcoo8BBH1.$bHu3wcADIFWqsIJTElKqDxjED.aVNx7k4wktXeGf0bmdYNCBEkKyfsYu3aXVzTVGory/XVF1AYegOfpohB6tx1
!
username admin
 group root-lr
 group cisco-support
 secret 10 $6$S3t72/FS0FbE22/.$94BoPlm8QYR8FctBl3k3zxGkliFX7yNdPfLZxZ2PBQZHWWJT4P9p4S7acYqv76VugJNPjyahrCUz0zhi0ZdPD1
!
vrf MGMT
 address-family ipv4 unicast
 !
!
line console
 exec-timeout 0 0
 absolute-timeout 0
 session-timeout 0
!
line default
 exec-timeout 0 0
 absolute-timeout 0
 session-timeout 0
!
flow exporter-map Purple1-EXP
 version v9
  template data timeout 60
 !
 transport udp 2055
 ! Sourced from southbound interface so flows from phys → labgw are captured
 source HundredGigE0/0/0/0
 destination 10.0.112.75
!
flow monitor-map Purple1-MON
 record ipv4 extended
 exporter Purple1-EXP
 cache timeout active 60
 cache timeout inactive 15
!
sampler-map Purple1-SAMP
 random 1 out-of 1
!
interface MgmtEth0/RP0/CPU0/0
 vrf MGMT
 ipv4 address 10.0.112.86 255.255.255.224
!
! ── ADDED: Southbound P2P to physical idr-2-core-0
interface HundredGigE0/0/0/0
 description P2P to idr-2-core-0 (Phys 8000) - downstream
 ipv4 address 10.0.113.234 255.255.255.252
 lldp
  enable
 !
 flow ipv4 monitor Purple1-MON sampler Purple1-SAMP ingress
!
! ── REMOVED: was duplicate downlink to Attacker switch (.217/30)
!    Physical idr-2-core-0 still owns that link via Te0/0/0/5
interface HundredGigE0/0/0/1
 description (was duplicate Attacker downlink — now unused)
 shutdown
!
! ── REMOVED: duplicate Server / Wifi downlinks
interface HundredGigE0/0/0/2
 description (was duplicate Server downlink — now unused)
 shutdown
!
interface HundredGigE0/0/0/3
 description (was duplicate Wifi downlink — now unused)
 shutdown
!
interface HundredGigE0/0/0/4
 description (was duplicate Wifi downlink — now unused)
 shutdown
!
! ── ADDED: Northbound uplink to labgw Ens3 (takes over .202/30 IP)
interface HundredGigE0/0/0/5
 description Uplink to labgw Ens3 (formerly held by phys Te0/0/0/4)
 ipv4 address 10.0.113.202 255.255.255.252
 lldp
  enable
 !
 flow ipv4 monitor Purple1-MON sampler Purple1-SAMP ingress
!
interface HundredGigE0/0/0/6
 shutdown
!
! (HundredGigE0/0/0/7..63 — all shutdown, unchanged)
!
router static
 vrf MGMT
  address-family ipv4 unicast
   0.0.0.0/0 10.0.112.65
  !
 !
!
router ospf 1
 router-id 10.0.113.234
 address-family ipv4 unicast
 !
 ! Backbone: north to labgw + south to phys 8000
 area 0
  ! Northbound to labgw (broadcast — same network type labgw expects today)
  interface HundredGigE0/0/0/5
   network broadcast
  !
  ! Southbound P2P to physical
  interface HundredGigE0/0/0/0
   network point-to-point
  !
 !
 ! ── REMOVED: duplicate areas 1, 2, 3, 4 (those access links live on phys)
 !
!
ssh server v2
ssh server vrf MGMT
end
"""


def shade_paragraph(paragraph, hex_fill):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    pPr.append(shd)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.color.rgb = CISCO_BLUE
    run.font.size = Pt(18 if level == 1 else 14)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    return p


def add_para(doc, text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)
    run.font.color.rgb = DARK_GRAY
    p.paragraph_format.space_after = Pt(4)
    return p


def add_code_block(doc, code):
    """Add a monospaced, light-gray-shaded block of config text."""
    for line in code.splitlines():
        p = doc.add_paragraph()
        run = p.add_run(line if line else " ")
        run.font.name = "Courier New"
        rPr = run._element.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.append(rFonts)
        rFonts.set(qn("w:ascii"), "Courier New")
        rFonts.set(qn("w:hAnsi"), "Courier New")
        run.font.size = Pt(8.5)
        run.font.color.rgb = DARK_GRAY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.3)
        shade_paragraph(p, CODE_BG)


def add_topology_diagram(doc):
    diagram = """                                                Before:
   labgw (Ens3 .201) ─── phys 8000 (Te0/0/0/4 .202) ─── [all downlinks unchanged]

                                                After:
   labgw (Ens3 .201)
        │  10.0.113.200/30 (unchanged on labgw side)
        │
   virt 8102v Hu0/0/0/5  .202   ◄── takes over the IP that phys had
        │
        │  NEW /30  10.0.113.232/30
        │
   virt 8102v Hu0/0/0/0  .234
   phys  8000  Te0/0/0/4 .233   ◄── phys's Te0/0/0/4 IP changes
        │
   [Te0/0/0/5 → Nexus, Te0/0/0/6 Server, Te0/0/0/7 Wifi, Te0/0/0/8 Mgmt — UNCHANGED]
"""
    add_code_block(doc, diagram)


# ── Build document ──
doc = Document()

# Page setup
for sec in doc.sections:
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)

# Title
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("TME Lab — Option 1: In-line CML 8102v Insertion at Uplink")
r.bold = True
r.font.size = Pt(20)
r.font.color.rgb = CISCO_BLUE

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Updated configurations for idr-2-core-0 (Phys 8000) and idr-2-core-0-2 (CML 8102v)")
r.italic = True
r.font.size = Pt(12)
r.font.color.rgb = DARK_GRAY

doc.add_paragraph()

# Overview
add_heading(doc, "1. Overview", level=1)
add_para(doc,
    "Insert the virtual CML 8102v (idr-2-core-0-2) in-line between the physical "
    "Cisco 8000 (idr-2-core-0) and labgw. All north/south VLAN traffic to/from "
    "labgw now traverses the virtual XR router. The physical 8000 retains its "
    "downlinks to the Nexus 9k (Client/Attacker), Server VLAN, Wifi VLAN and "
    "Management VLAN.")

# IP Plan
add_heading(doc, "2. IP Plan", level=1)
ip_table = doc.add_table(rows=1, cols=2)
ip_table.style = "Light Grid Accent 1"
hdr = ip_table.rows[0].cells
hdr[0].text = "Item"
hdr[1].text = "Value"
for label, val in [
    ("labgw Ens3 (unchanged)", "10.0.113.201/30"),
    ("virt Hu0/0/0/5 → labgw (takes over old phys IP)", "10.0.113.202/30"),
    ("NEW P2P /30 between phys ↔ virt", "10.0.113.232/30"),
    ("phys Te0/0/0/4 → virt (was .202, now .233)", "10.0.113.233/30"),
    ("virt Hu0/0/0/0 → phys", "10.0.113.234/30"),
    ("phys Te0/0/0/5 → Nexus 9k (UNCHANGED)", "10.0.113.217/30"),
    ("phys Te0/0/0/6 → Server (UNCHANGED)", "10.0.113.213/30"),
    ("phys Te0/0/0/7 → Wifi (UNCHANGED)", "10.0.113.209/30"),
    ("phys Te0/0/0/8 → Mgmt (UNCHANGED)", "10.0.113.205/30"),
    ("phys Mgmt", "10.0.112.81/27"),
    ("virt Mgmt", "10.0.112.86/27"),
]:
    row = ip_table.add_row().cells
    row[0].text = label
    row[1].text = val

# Topology
add_heading(doc, "3. Topology Diagram", level=1)
add_topology_diagram(doc)

# Cabling
add_heading(doc, "4. CML Topology Cabling Changes", level=1)
cab_table = doc.add_table(rows=1, cols=3)
cab_table.style = "Light Grid Accent 1"
hdr = cab_table.rows[0].cells
hdr[0].text = "Action"
hdr[1].text = "Source"
hdr[2].text = "Destination"
for action, src, dst in [
    ("Delete link", "iosxr-0:T0/0/0/4", "labgw:Ens3"),
    ("Add link",    "iosxr-0:T0/0/0/4", "idr-2-core-0-2:Hu0/0/0/0"),
    ("Add link",    "idr-2-core-0-2:Hu0/0/0/5", "labgw:Ens3"),
]:
    row = cab_table.add_row().cells
    row[0].text = action
    row[1].text = src
    row[2].text = dst

doc.add_page_break()

# Phys config
add_heading(doc, "5. Updated Configuration — idr-2-core-0 (Physical 8000)", level=1)
add_para(doc, "Changes: Te0/0/0/4 IP changes from .202 to .233 (now P2P to virt). "
              "OSPF area 0 interface changed to point-to-point. Router-ID updated. "
              "All other downlinks unchanged.", bold=False)
add_code_block(doc, PHYS_CONFIG)

doc.add_page_break()

# Virt config
add_heading(doc, "6. Updated Configuration — idr-2-core-0-2 (CML 8102v)", level=1)
add_para(doc, "Changes: Hu0/0/0/0 added as southbound P2P to phys (.234). "
              "Hu0/0/0/5 added as northbound uplink to labgw (.202). "
              "Duplicate downlinks Hu0/0/0/1..4 shut down. "
              "OSPF area 0 only — areas 1–4 removed (those access links live on phys).",
         bold=False)
add_code_block(doc, VIRT_CONFIG)

doc.add_page_break()

# Verification
add_heading(doc, "7. Verification Commands", level=1)
add_code_block(doc,
    "# On phys (idr-2-core-0):\n"
    "show ipv4 interface brief        # Te0/0/0/4 should show 10.0.113.233\n"
    "show ospf neighbor               # FULL with 10.0.113.234 (virt)\n"
    "show route ospf\n"
    "\n"
    "# On virt (idr-2-core-0-2):\n"
    "show ipv4 interface brief        # Hu0/0/0/0 .234, Hu0/0/0/5 .202\n"
    "show ospf neighbor               # FULL with phys AND with labgw (.201)\n"
    "show route ospf\n"
    "\n"
    "# From any VLAN host:\n"
    "ping <internet IP>\n"
    "traceroute <internet IP>         # path: host -> phys -> virt (.234 -> .202) -> labgw (.201)\n"
)

# Save
doc.save(OUTPUT)
print(f"✅ Created: {OUTPUT}")
