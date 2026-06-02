"""Generate the 'Universal NetFlow (Unsampled) CLI Template for Catalyst Center' Word document.

This document explains why the Catalyst Center built-in NetFlow (Application Telemetry /
Configure Network Telemetry workflow) only works for Cisco SNA, CTB and XDR, and gives a
golden Day-N CLI template that exports unsampled NetFlow v9 using standard IANA element
IDs — so it works for SNA Flow Collectors, Cisco Telemetry Broker, AND any non-Cisco
flow collector (Plixer Scrutinizer, SolarWinds NTA, ntopng, Elastiflow, Splunk Stream,
Kentik, Riverbed, etc.).

Issue reference:
  - https://techzone.cisco.com/t5/Catalyst-Center-Assurance/SNA-and-Catalyst-Center-simultaneous-network-monitoring/ta-p/13421997
  - https://techzone.cisco.com/t5/Stealthwatch-Other/Secure-Network-Analytics-Netflow-Requirements/ta-p/15449057
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT = "Catalyst_Center_NetFlow_Universal_Template_Guide.docx"

CISCO_BLUE = RGBColor(0x00, 0x51, 0x9F)
CISCO_RED = RGBColor(0xC8, 0x10, 0x2E)
MONO_FONT = "Consolas"
BODY_FONT = "Calibri"


def set_base_style(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = BODY_FONT
    style.font.size = Pt(11)


def add_heading(doc: Document, text: str, level: int) -> None:
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = CISCO_BLUE
        run.font.name = BODY_FONT


def add_paragraph(doc: Document, text: str, bold: bool = False, italic: bool = False) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def add_numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        doc.add_paragraph(item, style="List Number")


def add_code(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    run = p.add_run(text)
    run.font.name = MONO_FONT
    run.font.size = Pt(9)


def add_note(doc: Document, text: str, label: str = "Note", color: RGBColor = CISCO_BLUE) -> None:
    p = doc.add_paragraph()
    run = p.add_run(f"{label}: ")
    run.bold = True
    run.font.color.rgb = color
    p.add_run(text).italic = True


def add_table(doc: Document, header: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.style = "Light Grid Accent 1"
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(header):
        hdr_cells[i].text = h
        for run in hdr_cells[i].paragraphs[0].runs:
            run.bold = True
    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val


def build() -> None:
    doc = Document()
    set_base_style(doc)

    # ---------- Title ----------
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run(
        "Universal NetFlow (Unsampled) CLI Template for Cisco Catalyst Center"
    )
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = CISCO_BLUE

    sub = doc.add_paragraph()
    sub_run = sub.add_run(
        "A golden Day-N template that works for Cisco SNA, Cisco Telemetry Broker, "
        "and any third-party flow collector"
    )
    sub_run.italic = True
    sub_run.font.size = Pt(11)
    sub_run.font.color.rgb = CISCO_BLUE

    meta = doc.add_paragraph()
    meta_run = meta.add_run(
        "Applies to: Catalyst Center 2.3.7.x / 3.x  •  Catalyst 9200/9300/9400/9500/9600  •  "
        "IOS-XE 17.6+  •  NetFlow v9, unsampled (1:1)"
    )
    meta_run.italic = True
    meta_run.font.size = Pt(10)

    # ---------- 1. Problem ----------
    add_heading(doc, "1. The Problem in One Paragraph", level=1)
    add_paragraph(
        doc,
        "When you enable NetFlow in Catalyst Center through the built-in Application Telemetry "
        "workflow (Provision > Network Devices > Telemetry > Enable Application Telemetry, "
        "or the 'Configure Network Telemetry' workflow), Catalyst Center pushes a Flexible "
        "NetFlow configuration whose flow record uses Cisco enterprise-specific IPFIX element "
        "IDs and a non-standard field order. Cisco Secure Network Analytics (SNA), Cisco "
        "Telemetry Broker (CTB) and Cisco XDR ship a mapping file that translates these "
        "Cisco-specific elements back to their standard meaning, so they ingest the flows "
        "correctly. Any other collector — Plixer Scrutinizer, SolarWinds NTA, ntopng, "
        "Elastiflow, Splunk Stream, Kentik, Riverbed, LiveAction, etc. — does not have that "
        "mapping and either drops the templates, mis-parses the fields, or shows empty / "
        "zeroed records.",
    )
    add_note(
        doc,
        "The fix is NOT to disable the Catalyst Center workflow on the switch; it is to bypass "
        "it for any device that must feed a non-Cisco collector, and use a custom Day-N CLI "
        "template instead. The template in this guide uses only standard IANA-assigned NetFlow "
        "v9 / IPFIX field types so every collector can parse it.",
        label="Resolution",
        color=CISCO_RED,
    )

    # ---------- 2. Why CatC default breaks third-party ----------
    add_heading(doc, "2. Why the Catalyst Center default breaks third-party collectors", level=1)
    add_bullets(doc, [
        "Catalyst Center's Application Telemetry record uses Cisco enterprise-specific element "
        "IDs (Private Enterprise Number 9) for fields such as application-name, "
        "client/server bytes, and connection counters. Standard collectors expect IANA element "
        "IDs and have no decoder for PEN 9.",
        "Several otherwise-standard fields are emitted in a non-default order and with "
        "non-standard lengths (for example application-tag and AVC counters), which breaks "
        "collectors that key on template field order.",
        "The template includes connection-oriented (AVC / NBAR2) fields that many "
        "non-Cisco collectors silently discard, leaving them with templates that contain "
        "almost no usable fields.",
        "The exporter sends with 'option application-table' and 'option application-attributes' "
        "options that reference Cisco-proprietary application IDs. Non-Cisco collectors flag "
        "these as unknown options and may drop the entire template refresh.",
        "Mapping files in SNA / CTB / XDR transparently rewrite PEN 9 → IANA so the operator "
        "never sees the problem when sending to those products.",
    ])

    add_heading(doc, "Field-by-field illustration", level=2)
    add_table(
        doc,
        ["Field meaning", "Catalyst Center default", "Universal (this template)"],
        [
            ["Source IPv4 address",            "match ipv4 source address (std)",                "match ipv4 source address (std)"],
            ["Application name",                "collect application name  (PEN 9, ID 95)",      "Omitted (not standardised)"],
            ["Application HTTP host",           "collect application http host (PEN 9)",         "Omitted"],
            ["Bytes / Packets",                 "collect counter bytes long / packets long",     "collect counter bytes long / packets long"],
            ["Client / Server bytes",           "collect connection client / server bytes (PEN 9)", "Omitted (use bytes long + flow direction)"],
            ["Flow direction",                  "collect interface input/output (std)",          "collect interface input + collect interface output (std)"],
            ["TCP flags",                       "collect transport tcp flags (std)",             "collect transport tcp flags (std)"],
            ["First / Last timestamps",         "collect timestamp absolute first / last",       "collect timestamp absolute first / last"],
            ["Exporter options",                "option application-table, application-attributes (PEN 9)", "option interface-table, option vrf-table only"],
        ],
    )

    # ---------- 3. Recommended deployment patterns ----------
    add_heading(doc, "3. Three Deployment Patterns", level=1)
    add_paragraph(
        doc,
        "Pick the pattern that matches where flows must go. The CLI template body is the same "
        "in all three; only the flow exporter destination(s) and the number of monitors change.",
    )
    add_table(
        doc,
        ["Pattern", "Destinations", "Use when"],
        [
            ["A — Direct to one collector",   "One flow exporter -> SNA FC OR CTB OR third-party",
             "Single collector environment (most common)"],
            ["B — Direct to multiple collectors",
             "One flow monitor with N flow exporters (one per collector)",
             "You need parallel feeds to e.g. SNA and Splunk Stream"],
            ["C — Single exporter to CTB, fan-out",
             "Switch -> CTB -> SNA / 3rd-party (CTB does the duplication)",
             "Preferred at scale; minimises CPU on the switch"],
        ],
    )
    add_note(
        doc,
        "All three patterns are unsampled (1:1). The flow monitor never references a sampler, "
        "and no 'sampler' line is configured. SNA and most NDR tools require unsampled NetFlow.",
    )

    # ---------- 4. Golden CLI template ----------
    add_heading(doc, "4. The Golden Day-N CLI Template", level=1)
    add_paragraph(
        doc,
        "Paste the block below into a Catalyst Center CLI template (Tools > Template Editor). "
        "Velocity-style $variables become input-form parameters at provision time.",
    )

    add_heading(doc, "4.1  Flow record — standard IANA fields only", level=2)
    add_code(doc, (
        "! ===========================================================\n"
        "! Universal NetFlow v9 record - IANA / RFC 7012 standard fields\n"
        "! Works for SNA, CTB and any third-party collector\n"
        "! ===========================================================\n"
        "flow record FNF-UNIVERSAL-REC\n"
        " description Universal NetFlow v9 - standard IANA elements only\n"
        " match ipv4 tos\n"
        " match ipv4 protocol\n"
        " match ipv4 source address\n"
        " match ipv4 destination address\n"
        " match transport source-port\n"
        " match transport destination-port\n"
        " match interface input\n"
        " collect routing source as\n"
        " collect routing destination as\n"
        " collect routing next-hop address ipv4\n"
        " collect ipv4 dscp\n"
        " collect ipv4 ttl minimum\n"
        " collect ipv4 ttl maximum\n"
        " collect transport tcp flags\n"
        " collect interface output\n"
        " collect counter bytes long\n"
        " collect counter packets long\n"
        " collect timestamp absolute first\n"
        " collect timestamp absolute last"
    ))
    add_paragraph(
        doc,
        "Every match/collect line above corresponds to a NetFlow v9 / IPFIX element with a "
        "registered IANA ID (RFC 7012). There are NO PEN 9 / Cisco-proprietary fields, so the "
        "template is parseable by any compliant collector.",
    )

    add_heading(doc, "4.2  Flow exporter(s)", level=2)
    add_paragraph(doc, "Pattern A or C (single destination):")
    add_code(doc, (
        "flow exporter FNF-UNIVERSAL-EXP-1\n"
        " description Universal NetFlow exporter\n"
        " destination $collector_ip_1\n"
        " source $exporter_src_intf\n"
        " transport udp $collector_port_1\n"
        " export-protocol netflow-v9\n"
        " template data timeout 30\n"
        " option interface-table timeout 300\n"
        " option vrf-table timeout 300\n"
        " option exporter-stats timeout 300"
    ))
    add_paragraph(doc, "Pattern B — add a second exporter (one per extra collector):")
    add_code(doc, (
        "flow exporter FNF-UNIVERSAL-EXP-2\n"
        " description Second universal NetFlow exporter\n"
        " destination $collector_ip_2\n"
        " source $exporter_src_intf\n"
        " transport udp $collector_port_2\n"
        " export-protocol netflow-v9\n"
        " template data timeout 30\n"
        " option interface-table timeout 300\n"
        " option vrf-table timeout 300"
    ))
    add_note(
        doc,
        "Use 'transport udp 2055' for SNA Flow Collectors and most third-party collectors. "
        "Use the port the CTB ingest listener is bound to (commonly 2055 or 9995). Do NOT "
        "enable 'option application-table' or 'option application-attributes' on the universal "
        "exporter — those carry PEN 9 application IDs and confuse non-Cisco collectors.",
    )

    add_heading(doc, "4.3  Flow monitor — unsampled", level=2)
    add_code(doc, (
        "flow monitor FNF-UNIVERSAL-MON\n"
        " description Universal NetFlow monitor (unsampled 1:1)\n"
        " exporter FNF-UNIVERSAL-EXP-1\n"
        "#if( $second_collector == \"yes\" )\n"
        " exporter FNF-UNIVERSAL-EXP-2\n"
        "#end\n"
        " cache timeout active 60\n"
        " cache timeout inactive 15\n"
        " cache timeout update 5\n"
        " record FNF-UNIVERSAL-REC"
    ))
    add_note(
        doc,
        "active 60 / inactive 15 matches SNA, CTB and most NDR/third-party best practice "
        "(per Cisco TAC doc 220518: active 60 s, inactive 15 s, template 30 s). Do not add a "
        "'sampler' line — this monitor must be 1:1 (unsampled).",
    )

    add_heading(doc, "4.4  Bind the monitor to interfaces (ingress and egress)", level=2)
    add_code(doc, (
        "#foreach( $intf in $monitored_interfaces )\n"
        "interface $intf\n"
        " ip flow monitor FNF-UNIVERSAL-MON input\n"
        " ip flow monitor FNF-UNIVERSAL-MON output\n"
        "#end"
    ))
    add_paragraph(
        doc,
        "Binding both input and output gives bidirectional visibility without requiring a "
        "second monitor. Apply on uplinks, SVIs that face users, and DC-facing trunks. Avoid "
        "binding on stack / interconnect links where you would double-count.",
    )

    add_heading(doc, "4.5  Optional clean-up / rollback block", level=2)
    add_code(doc, (
        "#foreach( $intf in $monitored_interfaces )\n"
        "interface $intf\n"
        " no ip flow monitor FNF-UNIVERSAL-MON input\n"
        " no ip flow monitor FNF-UNIVERSAL-MON output\n"
        "#end\n"
        "no flow monitor FNF-UNIVERSAL-MON\n"
        "no flow exporter FNF-UNIVERSAL-EXP-1\n"
        "no flow exporter FNF-UNIVERSAL-EXP-2\n"
        "no flow record FNF-UNIVERSAL-REC"
    ))

    # ---------- 5. Template variables ----------
    add_heading(doc, "5. Catalyst Center Template Variables", level=1)
    add_paragraph(doc, "Declare the following on the Input Form / Form Editor tab of the template:")
    add_table(
        doc,
        ["Variable", "Type", "Required", "Example / Default"],
        [
            ["collector_ip_1",        "IP Address",      "Yes", "10.10.20.50 (SNA FC, CTB, or 3rd-party)"],
            ["collector_port_1",      "Integer",         "Yes", "2055"],
            ["second_collector",      "String (yes/no)", "No",  "no"],
            ["collector_ip_2",        "IP Address",      "No",  "10.10.20.51"],
            ["collector_port_2",      "Integer",         "No",  "2055"],
            ["exporter_src_intf",     "String",          "Yes", "Loopback0"],
            ["monitored_interfaces",  "String List",     "Yes", "GigabitEthernet1/0/1, GigabitEthernet1/0/2"],
        ],
    )

    # ---------- 6. Apply via Catalyst Center ----------
    add_heading(doc, "6. Apply the template through Catalyst Center", level=1)
    add_numbered(doc, [
        "Tools > Template Editor — create (or reuse) a project, e.g. Telemetry-Templates.",
        "Add Templates > Create New Template; Software Type = IOS-XE; Device Type = your "
        "Catalyst families; Template Type = Regular; Language = Velocity.",
        "Paste sections 4.1 – 4.4 into the template body. Add 4.5 in a paired rollback template "
        "(or at the end, behind a #if guard).",
        "Open the Input Form tab and declare the variables from section 5.",
        "Actions > Run Syntax Check, then Run Semantic Check, then Commit.",
        "Design > Network Profiles > Add Profile > Switching. Add the committed template as a "
        "Day-N template. Assign the profile to the relevant site(s).",
        "Provision > Network Devices > Inventory. Select the switch(es), Actions > Provision > "
        "Provision Device. In the Advanced Configuration step, fill in the variables and review "
        "the Generate Configuration Preview output before deploying.",
    ])
    add_note(
        doc,
        "Disable the built-in Application Telemetry on the same devices to avoid two flow "
        "monitors competing on the same interface. Provision > Telemetry > Disable Application "
        "Telemetry for the selected devices, then re-provision with the custom template.",
        label="Important",
        color=CISCO_RED,
    )

    # ---------- 7. Verification ----------
    add_heading(doc, "7. Verify on the switch", level=1)
    add_code(doc, (
        "show running-config flow record FNF-UNIVERSAL-REC\n"
        "show running-config flow exporter\n"
        "show running-config flow monitor FNF-UNIVERSAL-MON\n"
        "show flow exporter FNF-UNIVERSAL-EXP-1 statistics\n"
        "show flow monitor FNF-UNIVERSAL-MON cache format table\n"
        "show flow interface GigabitEthernet1/0/1\n"
        "show platform software fed switch active fnf monitor-statistics"
    ))
    add_paragraph(doc, "Expected results:")
    add_bullets(doc, [
        "Exporter shows 'Packets sent' incrementing and zero 'No destination address' or "
        "'Reachability' errors.",
        "Monitor cache shows live entries during traffic.",
        "No 'sampler' line is present anywhere in the running configuration.",
        "On the collector: templates are parsed, record fields are populated, byte / packet "
        "counters and TCP flags appear correctly.",
    ])

    add_heading(doc, "Per-collector check", level=2)
    add_table(
        doc,
        ["Collector", "Where to verify", "Healthy indicator"],
        [
            ["Cisco SNA",                 "Manager > Configure > Exporters; Investigate > Flow Search",
             "Exporter listed; flows with bytes / packets / TCP flags"],
            ["Cisco Telemetry Broker",    "CTB Manager > Sources",
             "Source IP listed with 'Active' state; bps non-zero"],
            ["Plixer Scrutinizer",        "Admin > Settings > Flow Exporters",
             "Template parsed; Conversations and Top reports populated"],
            ["SolarWinds NTA",            "NetFlow Sources tab",
             "Device active; Applications/Endpoints populated"],
            ["ntopng / Elastiflow / Splunk Stream",
             "Respective UI",
             "Template fields decoded; bytes and ports visible"],
        ],
    )

    # ---------- 8. Side-by-side ----------
    add_heading(doc, "8. Side-by-Side: CatC default vs. Universal template", level=1)
    add_paragraph(
        doc,
        "Below is the trimmed running-config produced by each approach, so the differences are "
        "visible at a glance.",
    )

    add_heading(doc, "8.1  Catalyst Center default (Application Telemetry)", level=2)
    add_code(doc, (
        "flow record dnacrecord\n"
        " match ipv4 protocol\n"
        " match ipv4 source address\n"
        " match ipv4 destination address\n"
        " match transport source-port\n"
        " match transport destination-port\n"
        " match flow direction\n"
        " collect counter bytes long\n"
        " collect counter packets long\n"
        " collect timestamp absolute first\n"
        " collect timestamp absolute last\n"
        " collect application name              ! <-- PEN 9 / Cisco-proprietary\n"
        " collect connection client counter packets long   ! <-- PEN 9\n"
        " collect connection server counter packets long   ! <-- PEN 9\n"
        "!\n"
        "flow exporter dnacexporter\n"
        " destination <SNA-FC-IP>\n"
        " source Loopback0\n"
        " transport udp 6007\n"
        " option application-table              ! <-- PEN 9 metadata\n"
        " option application-attributes         ! <-- PEN 9 metadata\n"
        "!\n"
        "flow monitor dnacmonitor\n"
        " exporter dnacexporter\n"
        " cache timeout active 60\n"
        " record dnacrecord"
    ))

    add_heading(doc, "8.2  Universal template (this guide)", level=2)
    add_code(doc, (
        "flow record FNF-UNIVERSAL-REC\n"
        " match ipv4 tos\n"
        " match ipv4 protocol\n"
        " match ipv4 source address\n"
        " match ipv4 destination address\n"
        " match transport source-port\n"
        " match transport destination-port\n"
        " match interface input\n"
        " collect interface output\n"
        " collect transport tcp flags\n"
        " collect counter bytes long\n"
        " collect counter packets long\n"
        " collect timestamp absolute first\n"
        " collect timestamp absolute last\n"
        "!\n"
        "flow exporter FNF-UNIVERSAL-EXP-1\n"
        " destination <collector-ip>\n"
        " source Loopback0\n"
        " transport udp 2055\n"
        " export-protocol netflow-v9\n"
        " template data timeout 30\n"
        " option interface-table\n"
        " option vrf-table\n"
        "!\n"
        "flow monitor FNF-UNIVERSAL-MON\n"
        " exporter FNF-UNIVERSAL-EXP-1\n"
        " cache timeout active 60\n"
        " cache timeout inactive 15\n"
        " record FNF-UNIVERSAL-REC"
    ))

    # ---------- 9. FAQ / Gotchas ----------
    add_heading(doc, "9. Gotchas & FAQ", level=1)
    add_bullets(doc, [
        "If you keep Catalyst Center's Application Telemetry enabled AND apply this template "
        "to the same interfaces, the switch will run two monitors and you will double-count. "
        "Pick one model per interface.",
        "Wireless: this guide is for wired Catalyst switches. For WLC AVC export, the same "
        "principle applies — build a custom Day-N template; do not rely on the WLC default "
        "exporter when the destination is a non-Cisco collector.",
        "Do not add 'collect application name' or any AVC / NBAR2 fields if any of your "
        "collectors is non-Cisco. Those are PEN 9 fields and break parsing.",
        "Catalyst Center occasionally re-asserts its own NetFlow stanza during compliance "
        "remediation. Use the 'Provision > Telemetry > Disable Application Telemetry' action "
        "first, then re-provision with the custom template, to keep the device's intent clean.",
        "The template targets NetFlow v9. If a collector requires IPFIX, change "
        "'export-protocol netflow-v9' to 'export-protocol ipfix' — the field set is identical "
        "because all fields used are also defined in IPFIX.",
        "For IPv6, duplicate the record with 'match ipv6 …' equivalents and attach it via a "
        "second flow monitor 'ipv6 flow monitor … input/output'.",
        "VRF-aware deployments: ensure the exporter source interface is in the same VRF as the "
        "destination, or add 'destination <ip> vrf <name>' on the exporter line.",
    ])

    # ---------- 10. References ----------
    add_heading(doc, "10. References", level=1)
    add_bullets(doc, [
        "TechZone: SNA and Catalyst Center simultaneous network monitoring — "
        "https://techzone.cisco.com/t5/Catalyst-Center-Assurance/SNA-and-Catalyst-Center-simultaneous-network-monitoring/ta-p/13421997",
        "TechZone: Secure Network Analytics NetFlow Requirements — "
        "https://techzone.cisco.com/t5/Stealthwatch-Other/Secure-Network-Analytics-Netflow-Requirements/ta-p/15449057",
        "Cisco TAC doc 220518 — Configure NetFlow/IPFIX for Telemetry Ingest on SNA — "
        "https://www.cisco.com/c/en/us/support/docs/security/stealthwatch-management-console-2200/220518-configure-netflow-ipfix-for-telemetry-in.html",
        "   (9 required fields and active 60 / inactive 15 / template 30 s timers used in this template.)",
        "IANA IPFIX Information Elements (RFC 7012) — "
        "https://www.iana.org/assignments/ipfix/ipfix.xhtml",
        "Cisco Flexible NetFlow Configuration Guide, IOS-XE 17.x.",
        "Cisco Catalyst Center User Guide — Configure Telemetry / Template Editor chapters.",
    ])

    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
