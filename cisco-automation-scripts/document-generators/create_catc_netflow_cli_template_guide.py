"""Generate a Word document for the 'Create and Apply a NetFlow CLI Template in Catalyst Center' guide."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT = "Catalyst_Center_NetFlow_CLI_Template_Guide.docx"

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


def build() -> None:
    doc = Document()
    set_base_style(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Create and Apply a NetFlow CLI Template in Cisco Catalyst Center")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = CISCO_BLUE

    sub = doc.add_paragraph()
    sub_run = sub.add_run("Catalyst Center 3.2.x (3.2.1-75595) — Day-N CLI Template workflow")
    sub_run.italic = True
    sub_run.font.size = Pt(11)
    sub_run.font.color.rgb = CISCO_BLUE

    add_paragraph(
        doc,
        "This guide covers the full lifecycle in Catalyst Center 3.2.x: build a Day-N CLI template for "
        "Flexible NetFlow, package it into a Network Profile, attach the profile to a site, then provision "
        "the switch so the template is rendered and pushed.",
    )
    add_note(
        doc,
        "Use this approach when you need NetFlow behaviour that the built-in Application Telemetry workflow "
        "does not expose — for example, IPFIX, a custom flow record, a specific exporter source interface, "
        "or pointing flows directly at a non-CTB collector such as SNA.",
    )

    # Step 0
    add_heading(doc, "Step 0 — Plan what the template will push", level=1)
    add_paragraph(doc, "Decide and document up front:")
    add_bullets(doc, [
        "Exporter name, destination IP, UDP port, transport, source interface, DSCP.",
        "Flow record match/collect fields.",
        "Flow monitor name, cache type/timeout, active/inactive timers.",
        "Which interfaces (or interface role) the monitor must be bound to.",
    ])
    add_paragraph(doc, "A typical FNF block for SNA looks like:")
    add_code(doc, (
        "flow record FNF-SNA\n"
        " match ipv4 source address\n"
        " match ipv4 destination address\n"
        " match ipv4 protocol\n"
        " match transport source-port\n"
        " match transport destination-port\n"
        " match ipv4 tos\n"
        " match interface input\n"
        " collect counter bytes long\n"
        " collect counter packets long\n"
        " collect timestamp absolute first\n"
        " collect timestamp absolute last\n"
        " collect application name\n"
        "!\n"
        "flow exporter EXPORTER-SNA\n"
        " destination $sna_fc_ip\n"
        " source $exporter_src\n"
        " transport udp 2055\n"
        " template data timeout 60\n"
        " option application-table\n"
        " option interface-table\n"
        "!\n"
        "flow monitor FNF-MON-SNA\n"
        " exporter EXPORTER-SNA\n"
        " cache timeout active 60\n"
        " cache timeout inactive 15\n"
        " record FNF-SNA"
    ))
    add_paragraph(
        doc,
        "Variables of the form $name become template parameters that Catalyst Center prompts for at "
        "provision time.",
    )

    # Step 1
    add_heading(doc, "Step 1 — Create a Project (template container)", level=1)
    add_numbered(doc, [
        "From the main menu choose Tools > Template Editor.",
        "In the left pane click the + next to PROJECTS and choose Add Project.",
        "Name the project (for example, Telemetry-Templates) and click Add.",
    ])
    add_note(doc, "If you already have a project for custom Day-N work, reuse it.")

    # Step 2
    add_heading(doc, "Step 2 — Create the CLI template", level=1)
    add_numbered(doc, [
        "Inside the new project click the ellipsis (⋮) or + and choose Add Templates > Create New Template.",
        "Fill in the metadata:",
    ])
    add_bullets(doc, [
        "Name: NetFlow-SNA-Wired-Access",
        "Project: Telemetry-Templates",
        "Description: short purpose statement",
        "Software Type: IOS-XE",
        "Software Version (optional): e.g. 17.9.x",
        "Device Type(s): the switch families that will receive this template (Cat 9300/9400/9500, etc.)",
        "Template Type: Regular Template (use Composite if you want to chain several)",
        "Template Language: Velocity (default) — $variable syntax matches the example above",
    ])
    add_numbered(doc, ["Click Add."])

    # Step 3
    add_heading(doc, "Step 3 — Author the template body", level=1)
    add_numbered(doc, [
        "The template opens in the editor. Paste the CLI from Step 0, using $variables where you want "
        "runtime input.",
        "Add the interface application section. The cleanest pattern is to loop over an interface list "
        "variable:",
    ])
    add_code(doc, (
        "#foreach( $intf in $access_interfaces )\n"
        "interface $intf\n"
        " ip flow monitor FNF-MON-SNA input\n"
        "#end"
    ))
    add_paragraph(doc, "Or hard-code the interface names if you prefer per-device static binding.")
    add_numbered(doc, [
        "(Optional) Add a removal/rollback block (or pair the template with a dedicated rollback "
        "template) so the configuration can be cleanly removed later:",
    ])
    add_code(doc, (
        "no flow monitor FNF-MON-SNA\n"
        "no flow exporter EXPORTER-SNA\n"
        "no flow record FNF-SNA"
    ))
    add_numbered(doc, ["Choose Actions > Save (top right)."])

    # Step 4
    add_heading(doc, "Step 4 — Declare template variables", level=1)
    add_numbered(doc, [
        "Click the Input Form (or Form Editor) tab.",
        "For each $variable add an entry:",
    ])
    add_bullets(doc, [
        "sna_fc_ip — Type: String/IP Address, Required: Yes",
        "exporter_src — Type: String, Default: Loopback0",
        "access_interfaces — Type: String List (multi-select), Required: Yes",
    ])
    add_numbered(doc, [
        "Set the Order so prompts appear in a sensible sequence.",
        "Save.",
    ])

    # Step 5
    add_heading(doc, "Step 5 — Validate and commit", level=1)
    add_numbered(doc, [
        "Actions > Run Syntax Check — fix any reported errors.",
        "Actions > Run Semantic Check — validates the rendered CLI against the chosen IOS-XE platform.",
        "Actions > Commit, enter a version comment, then Commit.",
    ])
    add_note(doc, "Until the template is committed it cannot be attached to a Network Profile.")

    # Step 6
    add_heading(doc, "Step 6 — Attach the template to a Network Profile", level=1)
    add_numbered(doc, [
        "Main menu > Design > Network Profiles.",
        "Click + Add Profile > Switching (for Catalyst switches).",
        "Name the profile (e.g., Wired-Access-Telemetry-Profile).",
        "Open the Templates tab and click + Add > Day-N Template.",
        "Choose the project Telemetry-Templates, select NetFlow-SNA-Wired-Access, then Add.",
        "(Optional) Choose a template execution Stage if the profile supports it (Pre-/Post-deploy).",
        "Click Save.",
    ])

    # Step 7
    add_heading(doc, "Step 7 — Bind the profile to a site", level=1)
    add_numbered(doc, [
        "In Design > Network Profiles, open the profile.",
        "Open the Sites tab and click Assign Sites.",
        "Select the site(s) containing the target switches and click Save.",
    ])
    add_paragraph(
        doc,
        "The profile is now intent for every switch in those sites; nothing is pushed until you provision.",
    )

    # Step 8
    add_heading(doc, "Step 8 — Provision the switch with the template", level=1)
    add_numbered(doc, [
        "Provision > Network Devices > Inventory.",
        "Filter on the site and select the switch(es).",
        "Confirm Reachability = Reachable and Manageability = Managed. If not, click Sync Details and fix "
        "the underlying credential / connectivity issue first.",
        "Actions > Provision > Provision Device.",
        "Walk the wizard:",
    ])
    add_bullets(doc, [
        "Assign Site — confirm.",
        "Advanced Configuration — the wizard lists your template and prompts for sna_fc_ip, exporter_src, "
        "and the access_interfaces list. Fill them in.",
        "Summary — click Generate Configuration Preview.",
    ])
    add_numbered(doc, [
        "Review the rendered CLI in the preview window — verify the flow exporter, flow record, flow "
        "monitor, and per-interface 'ip flow monitor … input' lines look correct.",
        "Click Deploy > Now (or schedule).",
    ])

    # Step 9
    add_heading(doc, "Step 9 — Verify on the switch", level=1)
    add_code(doc, (
        "show running-config flow exporter\n"
        "show running-config flow monitor\n"
        "show flow exporter statistics\n"
        "show flow monitor FNF-MON-SNA cache format table\n"
        "show flow interface <interface>\n"
        "show running-config | section sampler"
    ))
    add_paragraph(doc, "You should see:")
    add_bullets(doc, [
        "The exporter pointed at the SNA FC IP on UDP/2055 with the chosen source interface.",
        "The monitor referencing the exporter and record, with no 'sampler' line (so 1:1 / unsampled).",
        "Non-zero 'Packets sent' on the exporter and no 'No destination address' errors.",
    ])
    add_paragraph(
        doc,
        "Then confirm in SNA — Manager > Configure > Exporters (the switch should appear) and "
        "Investigate > Flow Search filtered on the switch IP.",
    )

    # Updating
    add_heading(doc, "Updating the template later", level=1)
    add_numbered(doc, [
        "Tools > Template Editor > open the template > edit > Save > Commit a new version.",
        "Design > Network Profiles > open the profile > confirm the template version (or pin to Latest).",
        "Provision > Inventory > select affected devices > Actions > Provision > Provision Device to "
        "re-render and push the new version.",
        "(Optional) Use Workflows > Configure Network Telemetry or compliance remediation for bulk roll-out.",
    ])

    # Removing
    add_heading(doc, "Removing the template", level=1)
    add_bullets(doc, [
        "Either commit a paired rollback template and re-provision, or",
        "Remove the template from the Network Profile and re-provision so Catalyst Center emits 'no' forms "
        "for what it owns; clean up any residual stanzas on the device with the rollback CLI.",
    ])

    # Notes
    add_heading(doc, "Notes & Gotchas", level=1)
    add_bullets(doc, [
        "A Day-N template only renders when you click Provision Device — saving the profile or assigning "
        "sites does not push anything.",
        "If Application Telemetry is also enabled at the same site, both monitors can land on the same "
        "interface. Pick one model (Application Telemetry OR custom CLI template) per interface to avoid "
        "duplicate flows.",
        "Use Composite Templates when ordering matters (e.g., interface enable > record > exporter > "
        "monitor > bindings).",
        "Template variables can be sourced from device metadata (__device.hostname, __device.mgmtIp, etc.) "
        "— useful for auto-deriving exporter_src.",
        "Keep templates project-scoped and version-controlled; export periodic backups via "
        "Template Editor > Export.",
    ])

    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
