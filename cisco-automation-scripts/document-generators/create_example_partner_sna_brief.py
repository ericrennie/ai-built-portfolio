"""
Generate the ExampleBank Joint Solution Brief: Cisco Secure Network Analytics + PartnerIDP IDP.
Output: ExampleBank_Cisco_SNA_PartnerIDP_Joint_Solution_Brief.docx
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTPUT_PATH = "/path/to/workspace/ExampleBank_Cisco_SNA_PartnerIDP_Joint_Solution_Brief.docx"

# Cisco brand palette
CISCO_BLUE = RGBColor(0x00, 0x51, 0x9F)
CISCO_DARK = RGBColor(0x1D, 0x42, 0x6B)
CISCO_LIGHT_BLUE = RGBColor(0x00, 0xBC, 0xEB)
CISCO_GREY = RGBColor(0x58, 0x5A, 0x5C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT_GREEN = RGBColor(0x6C, 0xC0, 0x4A)


def shade_cell(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_borders(cell, color="BFBFBF", size="6"):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{edge}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), size)
        b.set(qn("w:color"), color)
        tc_borders.append(b)
    tc_pr.append(tc_borders)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.bold = True
    if level == 0:  # title
        run.font.size = Pt(26)
        run.font.color.rgb = CISCO_DARK
        p.paragraph_format.space_after = Pt(2)
    elif level == 1:
        run.font.size = Pt(16)
        run.font.color.rgb = CISCO_BLUE
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
    elif level == 2:
        run.font.size = Pt(13)
        run.font.color.rgb = CISCO_DARK
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
    else:
        run.font.size = Pt(11)
        run.font.color.rgb = CISCO_GREY
        p.paragraph_format.space_before = Pt(6)
    return p


def add_body(doc, text, bold=False, italic=False, size=10.5):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    p.paragraph_format.space_after = Pt(4)
    return p


def add_bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead:
        r1 = p.add_run(bold_lead)
        r1.bold = True
        r1.font.name = "Calibri"
        r1.font.size = Pt(10.5)
        r2 = p.add_run(text)
        r2.font.name = "Calibri"
        r2.font.size = Pt(10.5)
    else:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(10.5)
    p.paragraph_format.space_after = Pt(2)
    return p


def add_callout(doc, title, body, fill="E8F1FA", border="00519F"):
    table = doc.add_table(rows=1, cols=1)
    table.autofit = True
    cell = table.cell(0, 0)
    shade_cell(cell, fill)
    # border
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{edge}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "8")
        b.set(qn("w:color"), border)
        tc_borders.append(b)
    tc_pr.append(tc_borders)

    cell.text = ""
    p1 = cell.paragraphs[0]
    r1 = p1.add_run(title)
    r1.bold = True
    r1.font.name = "Calibri"
    r1.font.size = Pt(11)
    r1.font.color.rgb = CISCO_DARK

    p2 = cell.add_paragraph()
    r2 = p2.add_run(body)
    r2.font.name = "Calibri"
    r2.font.size = Pt(10)
    p2.paragraph_format.space_after = Pt(2)
    doc.add_paragraph()  # spacer


def add_two_col_table(doc, header, rows, col_widths=(Inches(2.0), Inches(4.5))):
    table = doc.add_table(rows=1 + len(rows), cols=2)
    table.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # header
    for idx, txt in enumerate(header):
        c = table.rows[0].cells[idx]
        c.text = ""
        shade_cell(c, "00519F")
        set_cell_borders(c, color="FFFFFF")
        p = c.paragraphs[0]
        r = p.add_run(txt)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(10.5)
        r.font.color.rgb = WHITE
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    # rows
    for ri, row in enumerate(rows, start=1):
        for ci, txt in enumerate(row):
            c = table.rows[ri].cells[ci]
            c.text = ""
            set_cell_borders(c)
            if ri % 2 == 0:
                shade_cell(c, "F4F7FB")
            p = c.paragraphs[0]
            r = p.add_run(txt)
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            if ci == 0:
                r.bold = True
                r.font.color.rgb = CISCO_DARK
    # set widths
    for row in table.rows:
        for idx, w in enumerate(col_widths):
            row.cells[idx].width = w
    return table


def add_three_col_table(doc, header, rows):
    table = doc.add_table(rows=1 + len(rows), cols=3)
    for idx, txt in enumerate(header):
        c = table.rows[0].cells[idx]
        c.text = ""
        shade_cell(c, "00519F")
        set_cell_borders(c, color="FFFFFF")
        p = c.paragraphs[0]
        r = p.add_run(txt)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(10.5)
        r.font.color.rgb = WHITE
    for ri, row in enumerate(rows, start=1):
        for ci, txt in enumerate(row):
            c = table.rows[ri].cells[ci]
            c.text = ""
            set_cell_borders(c)
            if ri % 2 == 0:
                shade_cell(c, "F4F7FB")
            p = c.paragraphs[0]
            r = p.add_run(txt)
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            if ci == 0:
                r.bold = True
                r.font.color.rgb = CISCO_DARK
    return table


def add_horizontal_rule(doc, color=CISCO_LIGHT_BLUE):
    p = doc.add_paragraph()
    p_pr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:color"), "00BCEB")
    pbdr.append(bottom)
    p_pr.append(pbdr)


def add_architecture_diagram(doc):
    """ASCII-style architecture diagram in a styled box."""
    diagram = (
        "┌─────────────────────────────────────────────────────────────────────────────┐\n"
        "│                    ExampleBank — JOINT TELEMETRY ARCHITECTURE                       │\n"
        "└─────────────────────────────────────────────────────────────────────────────┘\n"
        "\n"
        "  NETWORK FLOW SOURCES                       LOG / EVENT SOURCES\n"
        "  ─────────────────────                      ────────────────────\n"
        "  • Catalyst / Nexus (DC)                    • Firepower / ASA logs\n"
        "  • Branch ISRs / SD-WAN                     • ISE / pxGrid context\n"
        "  • Cat 8000v (AWS / Azure)                  • AD / Entra ID\n"
        "  • ASA / FTD NSEL                           • Proxy / DNS / WSA\n"
        "  • Endpoints with NVM                       • Cloud control-plane\n"
        "  • UPI / payment switch exporters           • EDR (Secure Endpoint)\n"
        "          │                                              │\n"
        "          │ NetFlow v9 / IPFIX                           │ syslog / HEC /\n"
        "          │ UDP 2055 / 9995                              │ Kafka / API\n"
        "          │ NATIVE PATH                                  ▼\n"
        "          │                              ┌────────────────────────────────┐\n"
        "          │                              │   PARTNER_IDP INTELLIGENT         │\n"
        "          │                              │   DATA PIPELINE (IDP)          │\n"
        "          │                              │   In-country (<DC1> / <DC2>)    │\n"
        "          │                              │  • Collect once                │\n"
        "          │                              │  • Normalize → OCSF            │\n"
        "          │                              │  • Enrich (TI, identity, GeoIP)│\n"
        "          │                              │  • Reduce 40–70%               │\n"
        "          │                              │  • Route / fan-out / replay    │\n"
        "          │                              └────┬───────────┬───────────┬───┘\n"
        "          ▼                                   ▼           ▼           ▼\n"
        "  ┌───────────────────┐         ┌──────────────────┐ ┌─────────┐ ┌──────────┐\n"
        "  │  CISCO SNA        │         │  SIEM            │ │ DATA    │ │ COMPLI-  │\n"
        "  │  Flow Collectors  │         │  (Splunk ES /    │ │ LAKE    │ │ ANCE     │\n"
        "  │  Manager / Data   │         │   ArcSight)      │ │ (S3/    │ │ ARCHIVE  │\n"
        "  │  Store / Cognitive│         │  Correlation,    │ │  Snow-  │ │ (<REG1> /│\n"
        "  │  Intelligence     │         │  case mgmt       │ │  flake) │ │  <REG2>)│\n"
        "  └─────────┬─────────┘         └────────┬─────────┘ └─────────┘ └──────────┘\n"
        "            │ SNA alerts +               │\n"
        "            │ flow context               │\n"
        "            │ (syslog / REST / pxGrid)   │\n"
        "            └────────────►───────────────┤\n"
        "                                         ▼\n"
        "                          ┌──────────────────────────────┐\n"
        "                          │   ExampleBank SOC  /  CISCO XDR      │\n"
        "                          │   Unified investigation      │\n"
        "                          │   and response (SOAR)        │\n"
        "                          └──────────────────────────────┘\n"
    )
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade_cell(cell, "F4F7FB")
    set_cell_borders(cell, color="00519F", size="8")
    cell.text = ""
    p = cell.paragraphs[0]
    r = p.add_run(diagram)
    r.font.name = "Consolas"
    r.font.size = Pt(7.5)
    r.font.color.rgb = CISCO_DARK
    doc.add_paragraph()


def build():
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.left_margin = Cm(1.8)
        section.right_margin = Cm(1.8)
        section.top_margin = Cm(1.8)
        section.bottom_margin = Cm(1.8)

    # Default style
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    # ── Cover banner ───────────────────────────────────────────────────────
    banner = doc.add_table(rows=1, cols=1)
    bcell = banner.cell(0, 0)
    shade_cell(bcell, "00519F")
    bcell.text = ""
    pb = bcell.paragraphs[0]
    rb = pb.add_run("JOINT SOLUTION BRIEF")
    rb.font.name = "Calibri"
    rb.font.size = Pt(11)
    rb.font.color.rgb = WHITE
    rb.bold = True
    pb2 = bcell.add_paragraph()
    rb2 = pb2.add_run("Cisco  •  PartnerIDP")
    rb2.font.name = "Calibri"
    rb2.font.size = Pt(10)
    rb2.font.color.rgb = RGBColor(0xCC, 0xE5, 0xF6)

    doc.add_paragraph()
    add_heading(doc, "Unified Security Telemetry for State Bank of India", level=0)
    add_body(
        doc,
        "Cisco Secure Network Analytics (SNA) + PartnerIDP Intelligent Data Pipeline",
        bold=True, size=12,
    )
    add_body(
        doc,
        "Prepared for: State Bank of India  •  Cyber Defence Centre / Information Security Department",
        italic=True, size=10,
    )
    add_horizontal_rule(doc)

    # ── Executive Summary ──────────────────────────────────────────────────
    add_heading(doc, "Executive Summary", level=1)
    add_body(
        doc,
        "State Bank of India operates one of the largest, most heterogeneous and most heavily regulated "
        "digital estates in the world — spanning core banking data centres, more than 22,000 branches, "
        "ATM and UPI payment rails, cloud workloads, and a rapidly expanding API surface. The volume, "
        "velocity and sensitivity of security telemetry generated across this estate creates two "
        "simultaneous pressures on the SOC: (1) detection efficacy must remain high against advanced, "
        "encrypted and lateral threats; and (2) SIEM ingestion costs and <REGULATOR1> / <REGULATOR2> compliance "
        "obligations must be controlled at predictable, auditable economics.",
    )
    add_body(
        doc,
        "This brief describes a joint architecture in which Cisco Secure Network Analytics (SNA) and "
        "the PartnerIDP Intelligent Data Pipeline (IDP) are deployed as complementary, non-overlapping "
        "platforms. SNA consumes network flow telemetry on its native, optimised path to power "
        "behavioural NDR detections; PartnerIDP consumes log and event telemetry to normalise, enrich, "
        "reduce and route data to the SIEM, data lake and compliance archive. The two pipelines "
        "converge at the SIEM and Cisco XDR for unified investigation and response.",
    )

    add_callout(
        doc,
        "Key outcomes for ExampleBank",
        "• 40–70% reduction in SIEM ingest cost via PartnerIDP pre-processing\n"
        "• Uncompromised NDR detection efficacy — flow telemetry on SNA's native path\n"
        "• Full-fidelity, in-country retention aligned to <COUNTRY> regulatory framework and incident-reporting requirements\n"
        "• Unified SOC investigation through Cisco XDR + existing SIEM (Splunk ES / ArcSight)",
    )

    # ── Customer Context ───────────────────────────────────────────────────
    add_heading(doc, "Customer Context and Drivers", level=1)
    add_two_col_table(
        doc,
        ["Driver", "Implication"],
        [
            ("Scale", "Petabyte-class daily telemetry from DC, branch, ATM, UPI, and cloud sources."),
            ("SIEM economics", "Per-GB licensing makes 'send everything' financially unsustainable; board-level scrutiny on tooling spend."),
            ("<COUNTRY> regulatory framework", "Mandatory log retention, incident reporting, and continuous monitoring requirements."),
            ("<COUNTRY> CERT directives", "Incident reporting and rolling log retention with full-fidelity replay capability."),
            ("Data localisation", "Telemetry containing customer or transaction data must remain in-country."),
            ("Hybrid estate", "On-prem data centres, AWS / Azure / GCP workloads, SD-WAN branches, and payment switches all require visibility."),
            ("Threat landscape", "Encrypted lateral movement, supply-chain compromise, and payment-rail fraud demand behavioural NDR, not just log correlation."),
        ],
    )

    # ── Solution Overview ──────────────────────────────────────────────────
    add_heading(doc, "Joint Solution Overview", level=1)
    add_body(
        doc,
        "The joint solution applies a simple architectural rule: let each platform consume what it is "
        "purpose-built for. Network flow telemetry travels on its native path to Cisco SNA; log and "
        "event telemetry travels through PartnerIDP to the SIEM, data lake and other consumers.",
    )

    add_heading(doc, "Cisco Secure Network Analytics (SNA)", level=2)
    add_body(
        doc,
        "Cisco SNA is the enterprise-scale Network Detection and Response platform formerly known as "
        "Stealthwatch. It ingests NetFlow v9, IPFIX, sFlow, NSEL, NVM and Encrypted Traffic Analytics "
        "(ETA) directly from network devices and endpoints. Behavioural models, host group analytics, "
        "and Cognitive Intelligence detect lateral movement, command-and-control, data exfiltration "
        "and encrypted threats without requiring decryption.",
    )

    add_heading(doc, "PartnerIDP Intelligent Data Pipeline (IDP)", level=2)
    add_body(
        doc,
        "PartnerIDP is a modern security data pipeline that decouples telemetry producers from "
        "consumers. It collects logs and events once from any source, normalises to OCSF, enriches "
        "with identity, asset and threat-intelligence context, reduces noise through filtering and "
        "summarisation, and routes the right data to the right destination in the right format. "
        "PartnerIDP nodes can be deployed in-country to satisfy data localisation requirements.",
    )

    # ── Architecture ───────────────────────────────────────────────────────
    add_heading(doc, "Reference Architecture", level=1)
    add_body(
        doc,
        "The diagram below shows the joint architecture as it applies to ExampleBank's estate. Flow telemetry "
        "(left path) is delivered directly to SNA Flow Collectors. Log and event telemetry (right path) "
        "is routed through PartnerIDP and fanned out to the SIEM, data lake and compliance archive. "
        "Both pipelines converge at the SOC and Cisco XDR layer.",
    )
    add_architecture_diagram(doc)

    add_callout(
        doc,
        "Critical design rule",
        "Network flow telemetry (NetFlow v9, IPFIX, NSEL, NVM) is sent directly from network devices "
        "to Cisco SNA Flow Collectors — not routed through the PartnerIDP pipeline. NetFlow is a "
        "stateful binary UDP protocol whose templates, sampling rates and exporter source identity "
        "must be preserved end-to-end for SNA's behavioural models, encrypted traffic analytics, and "
        "host group analytics to function correctly. PartnerIDP is purpose-built for log and event "
        "routing; the two pipelines are complementary, not competing.",
        fill="FFF4E5",
        border="E07B00",
    )

    # ── Telemetry Mapping ──────────────────────────────────────────────────
    add_heading(doc, "Telemetry Routing Matrix", level=1)
    add_three_col_table(
        doc,
        ["Telemetry type", "Primary path", "Consumer(s)"],
        [
            ("NetFlow v9 / IPFIX", "Direct from network devices", "Cisco SNA Flow Collector"),
            ("ASA / FTD NSEL", "Direct from firewall", "Cisco SNA"),
            ("Endpoint NVM", "Direct from Secure Client", "Cisco SNA"),
            ("Encrypted Traffic Analytics (ETA)", "Direct from IOS-XE", "Cisco SNA"),
            ("Firewall event logs", "PartnerIDP IDP", "SIEM, Data Lake, Cisco XDR"),
            ("ISE / pxGrid identity", "PartnerIDP IDP (and SNA direct for context)", "SIEM, SNA, XDR"),
            ("AD / Entra ID auth logs", "PartnerIDP IDP", "SIEM, Data Lake"),
            ("DNS / Proxy / WSA logs", "PartnerIDP IDP", "SIEM, Data Lake"),
            ("Cloud control-plane (CloudTrail, Azure Activity)", "PartnerIDP IDP", "SIEM, Data Lake"),
            ("EDR (Secure Endpoint)", "PartnerIDP IDP", "SIEM, XDR"),
            ("Application / DB / mainframe logs", "PartnerIDP IDP", "SIEM, Compliance Archive"),
            ("SNA alerts", "Direct from SNA", "SIEM, Cisco XDR, SOAR"),
        ],
    )

    # ── Business Outcomes ──────────────────────────────────────────────────
    add_heading(doc, "Business Outcomes", level=1)
    add_two_col_table(
        doc,
        ["Outcome", "How the joint solution delivers"],
        [
            ("SIEM cost reduction", "PartnerIDP filters, deduplicates and summarises 40–70% of log volume before SIEM ingest. ROI typically <12 months at ExampleBank scale."),
            ("Detection efficacy", "SNA receives uncompromised flow telemetry, preserving behavioural ML, ETA and Cognitive Intelligence accuracy."),
            ("Compliance posture", "Full-fidelity copy retained in in-country data lake; PartnerIDP replays historical data into SIEM on demand for <REGULATOR1> / <REGULATOR2> investigations."),
            ("Data localisation", "PartnerIDP nodes deployed in ExampleBank DCs (<DC1> / <DC2> / <DC3>). No telemetry leaves in-country."),
            ("Cloud and branch parity", "Cat 8000v in cloud and ISRs in branches export flow to SNA; logs from the same devices route via PartnerIDP — consistent visibility across the estate."),
            ("Future readiness", "OCSF-normalised data lake supports future AI / ML detection workloads, threat hunting, and tool migrations without re-instrumentation."),
            ("Unified response", "SNA alerts and SIEM-correlated incidents converge in Cisco XDR for orchestrated SOC workflows."),
        ],
    )

    # ── Deployment Approach ────────────────────────────────────────────────
    add_heading(doc, "Phased Deployment Approach", level=1)
    add_three_col_table(
        doc,
        ["Phase", "Scope", "Outcome"],
        [
            ("Phase 1 — Discovery", "Workshop with ExampleBank SOC, network and compliance teams. Inventory telemetry sources, current SIEM ingest volumes, <REGULATOR1> / <REGULATOR2> retention obligations.", "Baseline volume and cost; prioritised source list."),
            ("Phase 2 — SNA enablement", "Deploy / validate SNA Flow Collectors, Manager and Data Store in DC and cloud. Onboard NetFlow exporters and NVM endpoints.", "NDR coverage across DC, branch and cloud."),
            ("Phase 3 — PartnerIDP pilot", "Deploy PartnerIDP in-country. Onboard top 5 log sources by volume (firewall, AD, proxy, DNS, EDR). Tune reduction rules.", "Measured SIEM volume reduction; OCSF-normalised lake."),
            ("Phase 4 — Expansion", "Migrate remaining log sources to PartnerIDP. Integrate SNA alerts into Cisco XDR + SIEM correlation.", "Full estate coverage; unified SOC workflow."),
            ("Phase 5 — Optimise", "Continuous tuning of reduction rules, detection content, and replay scenarios. Quarterly business reviews.", "Sustained cost and efficacy gains."),
        ],
    )

    # ── Why Cisco + PartnerIDP ───────────────────────────────────────────────
    add_heading(doc, "Why Cisco + PartnerIDP for ExampleBank", level=1)
    add_bullet(doc, "Cisco SNA is deployed at scale across the global BFSI sector and is a recognised leader in NDR (Gartner, Forrester).", bold_lead="Proven at BFSI scale: ")
    add_bullet(doc, "Cisco Talos, Secure Firewall, ISE, Secure Endpoint and XDR provide an integrated platform that ExampleBank already partially consumes.", bold_lead="Integrated Cisco fabric: ")
    add_bullet(doc, "PartnerIDP delivers vendor-neutral pipeline economics without lock-in to any single SIEM, supporting ExampleBank's long-term tooling flexibility.", bold_lead="Vendor-neutral pipeline: ")
    add_bullet(doc, "In-country deployment, in-country support, and alignment with local regulatory framework and data protection expectations.", bold_lead="Region-ready: ")
    add_bullet(doc, "Joint reference architecture, joint engineering validation, and joint go-to-market motion — single accountable design across both vendors.", bold_lead="Joint engagement model: ")

    # ── Next Steps ─────────────────────────────────────────────────────────
    add_heading(doc, "Recommended Next Steps", level=1)
    add_bullet(doc, "Schedule a joint technical workshop with ExampleBank SOC, network and compliance stakeholders.")
    add_bullet(doc, "Conduct a SIEM ingest baseline and reduction modelling exercise using a 7-day sample of current log volume.")
    add_bullet(doc, "Define a 60-day pilot scope covering one DC, one cloud region, and a representative branch cluster.")
    add_bullet(doc, "Agree success criteria: SIEM volume reduction %, NDR detection coverage, MTTD / MTTR improvement, compliance evidence.")

    add_horizontal_rule(doc)

    # ── Footer / contact ───────────────────────────────────────────────────
    add_heading(doc, "Contacts", level=2)
    add_body(doc, "Cisco — Secure Network Analytics, Technical Marketing Engineering", bold=True)
    add_body(doc, "Author Name  •  Technical Marketing Engineer  •  user@example.com", size=10)
    add_body(doc, " ", size=4)
    add_body(doc, "PartnerIDP — Solutions Engineering, India", bold=True)
    add_body(doc, "[PartnerIDP account lead — to be inserted]", size=10, italic=True)

    add_body(
        doc,
        "© 2026 Cisco Systems, Inc. and PartnerIDP. This document is provided for evaluation purposes "
        "in the context of the State Bank of India engagement. Cisco, the Cisco logo, and Secure "
        "Network Analytics are trademarks of Cisco Systems, Inc. PartnerIDP is a trademark of its "
        "respective owner.",
        italic=True, size=8,
    )

    doc.save(OUTPUT_PATH)
    print(f"Wrote: {OUTPUT_PATH}")


if __name__ == "__main__":
    build()
