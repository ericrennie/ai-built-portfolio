"""Generate the Catalyst Center -> SNA NetFlow configuration guide (Catalyst Center 3.2.x, build 3.2.1-75595).

Procedure verified against the Cisco Catalyst Center User Guide, Release 3.2.x
(Configure Telemetry chapter, updated 13 May 2026).
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT = "Catalyst_Center_NetFlow_to_SNA_Guide.docx"

CISCO_BLUE = RGBColor(0x00, 0x51, 0x9F)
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
    run.font.size = Pt(10)


def add_note(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run("Note: ")
    run.bold = True
    run.font.color.rgb = CISCO_BLUE
    p.add_run(text).italic = True


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val


def build() -> None:
    doc = Document()
    set_base_style(doc)

    # Title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Sending NetFlow from Cisco Catalyst Center to Secure Network Analytics (SNA)")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = CISCO_BLUE

    sub = doc.add_paragraph()
    sub_run = sub.add_run("Catalyst Center 3.2.x (build 3.2.1-75595) — verified against the 3.2.x User Guide, Configure Telemetry chapter (updated 13 May 2026)")
    sub_run.italic = True
    sub_run.font.size = Pt(11)
    sub_run.font.color.rgb = CISCO_BLUE

    add_paragraph(
        doc,
        "Catalyst Center 3.2.x does not let you point Application Telemetry directly at a third-party NetFlow "
        "collector such as Secure Network Analytics (SNA). In the Application Visibility section of the "
        "Telemetry settings you may choose only one of two destinations: 'Use Catalyst Center as NetFlow collector' "
        "or 'Add Cisco Telemetry Broker (CTB)'. To deliver flows to SNA you therefore deploy Cisco Telemetry Broker "
        "as the on-network collector for the switches and use CTB to forward (fan-out) the records to both the "
        "SNA Flow Collector and Catalyst Center.",
    )
    add_note(
        doc,
        "Catalyst Center must still be configured as a destination on the CTB node so that Application "
        "Experience continues to work — this is called out explicitly in the 3.2.x guide.",
    )

    # Solution overview
    add_heading(doc, "Solution Overview", level=1)
    add_bullets(doc, [
        "Switches/WLCs are managed by Catalyst Center and have Application Telemetry enabled.",
        "Application Telemetry exports NetFlow to a Cisco Telemetry Broker (CTB) node.",
        "CTB forwards each flow record to (a) the SNA Flow Collector on UDP/2055 and "
        "(b) the Catalyst Center cluster VIP on UDP/6007.",
        "SNA Manager ingests the flows and presents them under the originating exporter (the switch).",
    ])

    # Prerequisites
    add_heading(doc, "Prerequisites", level=1)
    add_bullets(doc, [
        "Catalyst Center 3.2.x cluster healthy and reachable from the network devices.",
        "Cisco Telemetry Broker Manager and Broker Node(s) installed and licensed, reachable from the "
        "switches' management VRF and from the SNA Flow Collector.",
        "SNA 7.5+ Flow Collector deployed and reachable from the CTB Broker Node on UDP/2055.",
        "Switches discovered, in Managed/Reachable state, assigned to a Site in the Network Hierarchy, and "
        "carrying a Cisco DNA / Catalyst Center Advantage license.",
        "Supported telemetry platforms (per the 3.2.x User Guide): Catalyst 9200/9300/9400/9500/9600 "
        "switches, Catalyst 9800 Series WLCs, AireOS WLCs, and Catalyst Center Traffic Telemetry Appliance.",
        "Catalyst Center role with SUPER-ADMIN-ROLE (or a custom role with Provision and Network Settings "
        "write access).",
    ])

    # Step 1 — CTB destination setup
    add_heading(doc, "Step 1 — Configure CTB to Forward Flows to SNA and Catalyst Center", level=1)
    add_numbered(doc, [
        "Log in to the Cisco Telemetry Broker Manager UI.",
        "Go to Destinations and click Add Destination for the SNA Flow Collector: enter the FC ingest IP and "
        "UDP port 2055.",
        "Click Add Destination again for Catalyst Center: enter the Catalyst Center cluster enterprise VIP "
        "and UDP port 6007 (Catalyst Center's NetFlow collector port).",
        "Go to Inputs / Rules and create a NetFlow input listening on UDP/2055 on the Broker Node, then a "
        "forwarding rule that fans the input out to both destinations created above.",
        "Note the Broker Node ingest IP and port — you will give these to Catalyst Center in Step 2.",
    ])
    add_note(
        doc,
        "If Catalyst Center is not listed as a destination on the CTB node, Application Experience in "
        "Catalyst Center will not work (per the 3.2.x guide).",
    )

    # Step 2 — Telemetry settings
    add_heading(doc, "Step 2 — Configure Telemetry Settings in Catalyst Center", level=1)
    add_paragraph(
        doc,
        "Verified path: Design > Network Settings > Telemetry.",
    )
    add_numbered(doc, [
        "From the main menu, choose Design > Network Settings > Telemetry.",
        "Select the site in the Network Hierarchy (or Global to apply enterprise-wide and let child sites inherit).",
        "In the SNMP Traps area, either check 'Use Catalyst Center as SNMP trap server' or 'Add an external "
        "SNMP trap server' and enter its IP. (Optional for this workflow.)",
        "In the Syslogs area, either check 'Use Catalyst Center as syslog server' or 'Add an external syslog "
        "server' and enter its IP. (Optional for this workflow.)",
        "In the Application Visibility area, check 'Enable by default on wired access devices' so Application "
        "Telemetry and CBAR are enabled automatically when a device is assigned to the site.",
        "Still in Application Visibility, click the 'Add Cisco Telemetry Broker (CTB)' radio button and enter "
        "the CTB Broker Node IP address and port (matching the NetFlow input you created in Step 1, e.g. UDP/2055).",
        "In the Wired Endpoint Data Collection area, click 'Enable Catalyst Center Wired Endpoint Data Collection "
        "At This Site' to turn on IPDT on access devices. (Required to preview CLI before deploy.)",
        "In the Wireless Controller, Access Point and Wireless Clients Health area, check 'Enable Wireless "
        "Telemetry' if you want wireless monitoring as well.",
        "Click Save.",
    ])
    add_note(
        doc,
        "The 'Use Catalyst Center as NetFlow collector' option and the 'Add Cisco Telemetry Broker (CTB)' "
        "option are mutually exclusive radio buttons. Selecting CTB is what enables flows to land in SNA via "
        "the broker.",
    )

    # Step 3 — interface selection criteria
    add_heading(doc, "Step 3 — Confirm Interface / WLAN Selection Criteria", level=1)
    add_paragraph(
        doc,
        "Catalyst Center 3.2.x decides which interfaces (or WLANs) to monitor using either the conventional "
        "tagging-based algorithm (the 'lan' keyword in the interface description or WLAN profile name) or "
        "the newer automatic selection algorithm. Tagging takes precedence if present.",
    )
    add_table(
        doc,
        headers=["Platform", "Tagging-based algorithm", "Automatic selection algorithm"],
        rows=[
            ["Router", "Interface description contains 'lan' and has an IP other than the management IP.",
             "Interface has a non-management IP and is not WAN-facing, Loopback, or a management interface (GIGABITETHERNET0/0, MGMT0, FASTETHERNET0/1)."],
            ["Switch", "Interface description contains 'lan'; port is configured as switch-mode access.",
             "Physical access port with no neighbours; not a management, Loopback, Bluetooth, App Gigabit, WPAN, Cellular, Async, or VSL interface."],
            ["AireOS WLC", "WLAN profile name contains 'lan'.",
             "Mixed-mode SSIDs: WSA processing; all-Local-mode SSIDs: NetFlow."],
            ["Catalyst 9800 WLC (APM, IOS 16.12+)", "WLAN profile name contains 'lan'.",
             "Mixed SSIDs: AVC basic; all central-switching SSIDs: Optimized APM. IOS 17.10+ pushes APM (not AVC) for Flex/Fabric SSIDs."],
            ["Catalyst Center Traffic Telemetry Appliance (IOS 17.3+)", "Physical interface with 'lan' in description.",
             "Any physical interface that is not a management interface."],
        ],
    )
    add_note(
        doc,
        "The 'lan' keyword is case-insensitive and may be separated by space, hyphen, or underscore. "
        "Resynchronise the device in Inventory after changing descriptions so Catalyst Center re-reads them.",
    )

    # Step 4 — Provision telemetry on wired devices
    add_heading(doc, "Step 4 — Provision Application Telemetry on Wired Devices", level=1)
    add_paragraph(doc, "Verified path: Provision > Network Devices > Inventory.")
    add_numbered(doc, [
        "From the main menu, choose Provision > Network Devices > Inventory.",
        "In the left pane, expand the Global site and select the site, building, or floor containing the "
        "target devices.",
        "Select one or more devices in the Inventory table.",
        "From the Actions drop-down list, choose Telemetry > Enable Application Telemetry. (This option is "
        "only enabled when the selected devices support Application Telemetry from Catalyst Center.)",
        "Click Apply.",
        "Add the Application Telemetry column from the column-chooser ellipsis (\u22ef) if it is hidden, and "
        "watch the status change to Enabled.",
    ])

    # Step 5 — Wireless controllers
    add_heading(doc, "Step 5 — (If Applicable) Enable Application Telemetry on Wireless Controllers", level=1)
    add_paragraph(
        doc,
        "On Catalyst 9800 Series WLCs, manually delete any pre-existing flow monitors from "
        "Configuration > Services > Application Visibility > Flow Monitors before letting Catalyst Center "
        "push its own (per the 3.2.x guide).",
    )
    add_numbered(doc, [
        "Provision > Network Devices > Inventory; select the wireless controller(s).",
        "Actions > Telemetry > Enable Application Telemetry.",
        "In the Enable Telemetry slide-in pane, set:",
    ])
    add_bullets(doc, [
        "AP mode: Flex/Fabric, Local, or both.",
        "(Optional) Include Guest SSID — required even for enterprise SSIDs whose names contain 'guest'.",
        "Telemetry Source — Embedded WLC: NetFlow; AireOS Local: NetFlow; AireOS Flex/Fabric: Wireless "
        "Service Assurance (WSA).",
        "(Optional) Apply this selection to all wireless controllers.",
    ])
    add_numbered(doc, [
        "Click Next.",
        "Select 'Generate Configure Preview' and click Preview to compare running vs planned config.",
        "Click Deploy and choose Now or Later.",
    ])

    # Step 6 — verify on switch CLI
    add_heading(doc, "Step 6 — Verify on the Switch CLI", level=1)
    add_paragraph(doc, "SSH to a provisioned device and confirm Flexible NetFlow is exporting to CTB:")
    add_code(doc, (
        "show flow exporter\n"
        "show flow exporter statistics\n"
        "show flow monitor\n"
        "show flow monitor <name> cache format table\n"
        "show running-config flow exporter\n"
        "show running-config flow monitor\n"
        "show running-config | include ip flow monitor"
    ))
    add_paragraph(doc, "Expected:")
    add_bullets(doc, [
        "An exporter pointing at the CTB Broker Node IP, UDP destination port matching the CTB input.",
        "A flow monitor referencing that exporter.",
        "'ip flow monitor <name> input' (and output where applicable) on access interfaces.",
        "Non-zero 'Packets sent' and no 'No destination address' errors on the exporter.",
    ])

    # Step 7 — verify CTB
    add_heading(doc, "Step 7 — Verify in Cisco Telemetry Broker", level=1)
    add_numbered(doc, [
        "In the CTB Manager, open Inputs and confirm the new exporter IPs (the switches) are sending records "
        "with a current Last Seen.",
        "Open Destinations and confirm both the SNA Flow Collector and Catalyst Center show healthy "
        "transmit counters.",
        "Open Rules and confirm the fan-out rule reports matching packets/flows for both destinations.",
    ])

    # Step 8 — verify SNA
    add_heading(doc, "Step 8 — Verify in Secure Network Analytics", level=1)
    add_numbered(doc, [
        "Log in to the SNA Manager (Manager / SMC).",
        "Open Configure > Exporters — each switch should appear with a recent Last Seen.",
        "Open Investigate > Flow Search; set Time = Last 5 minutes, Exporter = the new switch IP, then Run "
        "and confirm flows are present with NBAR application data.",
        "(Optional) From the Flow Collector CLI, tail the engine log:",
    ])
    add_code(doc, (
        "grep -i <switch_ip> /lancope/var/sw/today/logs/sw.log\n"
        "tail -f /lancope/var/sw/today/logs/sw.log"
    ))

    # Step 9 — host groups
    add_heading(doc, "Step 9 — Add the New Exporters to SNA Host Groups", level=1)
    add_numbered(doc, [
        "In SMC, open Configure > Host Group Management.",
        "Add each switch's loopback/management IP to Inside Hosts > By Function > Network Devices.",
        "Tag exporters by site/role to support reporting and policy.",
    ])

    # Updating telemetry / VIP changes
    add_heading(doc, "Updating Existing Telemetry Configuration", level=1)
    add_paragraph(
        doc,
        "To re-push telemetry settings (after changing the CTB IP, syslog/SNMP targets, etc.):",
    )
    add_numbered(doc, [
        "Provision > Inventory; select the devices.",
        "Actions > Telemetry > Update Telemetry Settings.",
        "(Optional) Check 'Force Configuration Push' to re-send even when the intent has not changed.",
        "Click Next, schedule Now or Later, optionally Preview, then Deploy.",
    ])
    add_paragraph(
        doc,
        "If you change the Catalyst Center cluster VIP, restart the relevant collector services on the "
        "primary node before re-enabling telemetry on devices:",
    )
    add_code(doc, (
        "magctl service restart -d collector-netflow\n"
        "magctl service restart -d collector-syslog\n"
        "magctl service restart -d collector-trap\n"
        "magctl service restart -d wirelesscollector"
    ))

    # Troubleshooting
    add_heading(doc, "Troubleshooting", level=1)
    add_table(
        doc,
        headers=["Symptom", "Check"],
        rows=[
            ["No flows in SNA but CTB shows them arriving",
             "CTB destination rule for the SNA FC; firewall blocking UDP/2055 between CTB and FC; FC ingest licensing."],
            ["No flows in CTB",
             "Switch reachability to the CTB Broker Node; 'show flow exporter statistics' on the switch; CTB input port matches the Catalyst Center Telemetry settings."],
            ["Application Experience broken in Catalyst Center after CTB cut-over",
             "Catalyst Center is missing as a destination on the CTB node — add it (cluster VIP, UDP/6007)."],
            ["Provisioning fails: Enable Application Telemetry greyed out",
             "Device does not currently support Application Telemetry from Catalyst Center, or the Advantage license is missing."],
            ["Some interfaces not exporting",
             "Selection criteria not met (see Step 3) — add the 'lan' keyword to the interface description or rely on automatic selection; resynchronise the device."],
            ["9800 WLC not deploying telemetry",
             "Existing flow monitors must be deleted manually under Configuration > Services > Application Visibility > Flow Monitors first."],
        ],
    )

    # Notes & best practices
    add_heading(doc, "Notes & Best Practices", level=1)
    add_bullets(doc, [
        "Define the CTB destination once at the Global site in Design > Network Settings > Telemetry so new "
        "sites inherit it automatically.",
        "Keep CTB as the single on-network NetFlow collector and use its fan-out to multiplex to SNA, "
        "Catalyst Center, and any other analytics consumers.",
        "Use a loopback as the exporter source IP on each switch so SNA and CTB see a stable exporter identity.",
        "Place flow monitors on access ports only to avoid duplicate flow counts on inter-switch links.",
        "Stagger Enable Application Telemetry across large fabrics to spread provisioning load.",
        "Catalyst Center must remain a CTB destination to preserve Application Experience.",
    ])

    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
