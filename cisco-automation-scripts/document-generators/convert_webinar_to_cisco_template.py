"""Rebuild SNA_Upgrade_Webinar_7.4.1_to_7.6.0.pptx onto the Cisco LIGHT template.

Option C: full rebuild — every slide is re-created on a specifically chosen Cisco
template layout, and content is written into the layout's native placeholders so
the result inherits the Cisco theme (fonts, colors, masters) cleanly.

The Cisco .potx is repackaged as .pptx (content-type swap) so python-pptx can
load it as a base presentation.
"""
from __future__ import annotations

import os
import shutil
import tempfile
import zipfile
from pathlib import Path

from pptx import Presentation
from pptx.util import Pt

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = Path(__file__).parent
SRC_PPTX = HERE / "SNA_Upgrade_Webinar_7.4.1_to_7.6.0.pptx"
TPL_POTX = HERE / "Cisco_PowerPoint_Template_LIGHT_05-28-2025.potx"
OUT_PPTX = HERE / "SNA_Upgrade_Webinar_7.4.1_to_7.6.0_Cisco.pptx"


def potx_to_pptx(potx: Path) -> Path:
    """Repackage a .potx into a .pptx, swap content type, and strip sample slides."""
    import re
    workdir = Path(tempfile.mkdtemp(prefix="cisco_tpl_"))
    extracted = workdir / "ex"
    extracted.mkdir()
    with zipfile.ZipFile(potx, "r") as zf:
        zf.extractall(extracted)

    # 1. Fix content type
    ct_path = extracted / "[Content_Types].xml"
    ct = ct_path.read_text()
    ct = ct.replace(
        "application/vnd.openxmlformats-officedocument.presentationml.template.main+xml",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml",
    )
    # Drop per-slide overrides for the sample slides we are about to remove
    ct = re.sub(
        r'<Override PartName="/ppt/slides/slide\d+\.xml"[^/]*/>',
        "",
        ct,
    )
    ct_path.write_text(ct)

    # 2. Physically delete sample slide parts and their rels
    slides_dir = extracted / "ppt" / "slides"
    if slides_dir.exists():
        shutil.rmtree(slides_dir)

    # 3. Remove sample-slide references from presentation.xml and its rels
    pres_xml = extracted / "ppt" / "presentation.xml"
    if pres_xml.exists():
        text = pres_xml.read_text()
        text = re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>", "<p:sldIdLst/>", text, flags=re.S)
        pres_xml.write_text(text)
    pres_rels = extracted / "ppt" / "_rels" / "presentation.xml.rels"
    if pres_rels.exists():
        text = pres_rels.read_text()
        text = re.sub(
            r'<Relationship[^/]*Type="[^"]*relationships/slide"[^/]*/>',
            "",
            text,
        )
        pres_rels.write_text(text)

    # 4. Re-zip
    out_pptx = workdir / "cisco_template.pptx"
    with zipfile.ZipFile(out_pptx, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(extracted):
            for f in files:
                full = Path(root) / f
                zf.write(full, full.relative_to(extracted))
    return out_pptx


# ---------------------------------------------------------------------------
# Layout indexes in the Cisco template (master 0)
# ---------------------------------------------------------------------------
L_TITLE_TWO_SPK   = 0    # Title Slide 1, Two Speakers
L_AGENDA          = 8    # Agenda 1
L_TITLE_SUBTITLE  = 10   # Title, Subtitle Only 1
L_ONE_COL_BULLETS = 19   # Title, 1 Column with Bullets
L_TWO_COL_BULLETS = 20   # Title, 2 Columns with Bullets (placeholders 14, 15)
L_2_COL           = 21   # Title, Subtitle, 2 Columns
L_3_COL           = 22   # Title, Subtitle, 3 Columns
L_4_COL           = 23   # Title, Subtitle, 4 Columns
L_STATEMENT       = 47   # Statement 1, Title, Subtitle
L_THANK_YOU       = 53   # Thank you 1


def get_layout(prs: Presentation, idx: int):
    return prs.slide_masters[0].slide_layouts[idx]


def find_ph(slide, *idxs):
    """Return the first placeholder whose idx matches one of the given idxs."""
    for ph in slide.placeholders:
        if ph.placeholder_format.idx in idxs:
            return ph
    return None


def set_text(ph, text: str, size: int | None = None, bold: bool | None = None):
    if ph is None:
        return
    tf = ph.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def set_multi(ph, lines: list[tuple[str, dict]]):
    """Fill a text-frame with multiple paragraphs.

    lines: list of (text, fmt) where fmt may include keys
           size:int, bold:bool, level:int.
    """
    if ph is None:
        return
    tf = ph.text_frame
    tf.clear()
    for i, (text, fmt) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = fmt.get("level", 0)
        run = p.add_run()
        run.text = text
        if "size" in fmt:
            run.font.size = Pt(fmt["size"])
        if "bold" in fmt:
            run.font.bold = fmt["bold"]


def feature_paragraphs(category: str, name: str, desc: str, use_case: str):
    """Return the standard 4-line column content."""
    return [
        (category.upper(), {"size": 10, "bold": True}),
        (name,             {"size": 14, "bold": True}),
        (desc,             {"size": 11}),
        (f"USE CASE: {use_case}", {"size": 10, "bold": False}),
    ]


def render_categories(ph, categories: list[tuple[str, list[str]]], *,
                       header_size: int = 12, bullet_size: int = 9):
    """Render a list of (category, [bullets]) into one placeholder."""
    lines: list[tuple[str, dict]] = []
    for i, (cat, bullets) in enumerate(categories):
        if i > 0:
            lines.append(("", {"size": 4}))
        lines.append((cat, {"size": header_size, "bold": True}))
        for b in bullets:
            lines.append((f"• {b}", {"size": bullet_size, "level": 1}))
    set_multi(ph, lines)


def split_categories(categories: list[tuple[str, list[str]]]) -> tuple[list, list]:
    """Split a list of (category, bullets) into two roughly balanced halves
    based on total line count (header + bullets)."""
    weights = [1 + len(b) for _, b in categories]
    total = sum(weights)
    half = total / 2
    running = 0
    cut = 1
    for i, w in enumerate(weights):
        if running + w / 2 >= half:
            cut = i
            break
        running += w
    cut = max(1, min(cut, len(categories) - 1))
    return categories[:cut], categories[cut:]


def add_release_slide(prs: Presentation, title: str, released: str,
                       categories: list[tuple[str, list[str]]]):
    """Add a release-notes slide on the 2-column-bullets layout."""
    s = prs.slides.add_slide(get_layout(prs, L_TWO_COL_BULLETS))
    set_text(find_ph(s, 0), title)
    # The 2-col bullets layout has placeholders 14 & 15 for the columns.
    cols = sorted(
        [ph for ph in s.placeholders if ph.placeholder_format.idx in (14, 15)],
        key=lambda p: p.placeholder_format.idx,
    )
    left, right = split_categories(categories)
    # Put the "Released: ..." line at the top of the left column.
    left_with_date: list[tuple[str, list[str]]] = [("Released: " + released, [])] + left

    def render_with_meta(ph, cats):
        lines: list[tuple[str, dict]] = []
        for i, (cat, bullets) in enumerate(cats):
            if i > 0:
                lines.append(("", {"size": 4}))
            # If bullets is empty this is a header-only line (used for date).
            if not bullets and i == 0 and cat.startswith("Released:"):
                lines.append((cat, {"size": 11, "bold": True}))
                lines.append(("", {"size": 4}))
                continue
            lines.append((cat, {"size": 12, "bold": True}))
            for b in bullets:
                lines.append((f"• {b}", {"size": 9, "level": 1}))
        set_multi(ph, lines)

    render_with_meta(cols[0], left_with_date)
    render_with_meta(cols[1], right)
    return s


# ---------------------------------------------------------------------------
# Slide builders
# ---------------------------------------------------------------------------
def build(prs: Presentation):
    # ---- Slide 1: Title cover ----
    s = prs.slides.add_slide(get_layout(prs, L_TITLE_TWO_SPK))
    set_text(find_ph(s, 0), "Unlock Smarter Security: Upgrade to SNA 7.6.0")
    # Body / speaker placeholders (13, 16, 14, 12): use for subtitle / event / date / org
    body_phs = [ph for ph in s.placeholders if ph.placeholder_format.idx in (13, 16, 14, 12, 11)]
    texts = [
        "The Evolution from 7.4.1 to 7.6.0 — Features, Use Cases & Why Upgrade Now",
        "Cisco Secure Network Analytics",
        "27 May 2026  |  TME Webinar",
        "Cisco Systems  |  Security Business Group",
    ]
    for ph, txt in zip(body_phs, texts):
        set_text(ph, txt)

    # ---- Slide 2: Agenda ----
    s = prs.slides.add_slide(get_layout(prs, L_AGENDA))
    set_text(find_ph(s, 0), "Agenda")
    agenda_items = [
        "Why Upgrade? — The case for staying current",
        "Release Timeline Overview (7.4.1 → 7.6.0)",
        "Version 7.4.1 — Behavioral Analytics Foundation",
        "Version 7.4.2 — Hardware Modernization & Stability",
        "Version 7.5.0 — Data Store Backup & NDR Engine",
        "Version 7.5.1 — Automation & Reporting",
        "Version 7.5.2 — Certificate Management & Zeek Expansion",
        "Version 7.5.3 — Federal Compliance & Data-in-Transit Security",
        "Version 7.6.0 — Webex Integration & Platform Enhancements",
        "Live Demo: Enhanced Reporting & Dashboards",
        "Upgrade Path & Resources",
        "Key Takeaways and Q&A",
    ]
    body = find_ph(s, 20, 18)
    set_multi(body, [(it, {"size": 14}) for it in agenda_items])

    # ---- Slide 3: Why Upgrade — 4 columns ----
    s = prs.slides.add_slide(get_layout(prs, L_4_COL))
    set_text(find_ph(s, 0), "Why Upgrade?")
    set_text(find_ph(s, 11), "Staying on 7.4.1 means missing 3+ years of innovation")
    cols = [
        ("Security Posture", [
            "Critical CVE patches only available in newer releases",
            "Inter-Data Node encryption (7.5.3+) required for compliance",
            "Enhanced certificate management reduces attack surface",
        ]),
        ("Detection Capability", [
            "NDR Engine with Zeek detections (7.5.0+)",
            "Detection Pack findings operationalized to XDR/SIEM (7.6.0)",
            "Webex webhook alerts for real-time SOC collaboration",
        ]),
        ("Operational Efficiency", [
            "Report scheduling & dashboard pinning save analyst time",
            "10x faster queries with Data Store improvements",
            "Automated cert management vs. manual per-node rotation",
        ]),
        ("Hardware & Support", [
            "M4 End of Support — no patches available",
            "M8 hardware (7.6.0) delivers 2-3x performance gains",
            "Federal certs (DoDIN, CC) only on 7.5.3+",
        ]),
    ]
    col_phs = [ph for ph in s.placeholders if ph.placeholder_format.idx in (13, 14, 15, 16)]
    col_phs.sort(key=lambda p: p.placeholder_format.idx)
    for ph, (title, bullets) in zip(col_phs, cols):
        lines = [(title, {"size": 14, "bold": True})]
        lines += [(f"• {b}", {"size": 11}) for b in bullets]
        set_multi(ph, lines)

    # ---- Slide 4: Release Timeline — single column bullets ----
    s = prs.slides.add_slide(get_layout(prs, L_ONE_COL_BULLETS))
    set_text(find_ph(s, 0), "Release Timeline: 7.4.1 → 7.6.0")
    timeline = [
        ("7.4.1 — September 2022", "Behavioral Analytics Foundation  ← YOU ARE HERE"),
        ("7.4.2 — April 2023",    "Hardware Modernization & Stability"),
        ("7.5.0 — January 2024",  "Data Store Backup & NDR Engine"),
        ("7.5.1 — July 2024",     "Automation & Reporting"),
        ("7.5.2 — February 2025", "Certificate Management & Zeek Expansion"),
        ("7.5.3 — August 2025",   "Federal Compliance & Data-in-Transit Security"),
        ("7.6.0 — March 2026",    "Webex Integration & Platform Enhancements  ← TARGET"),
    ]
    body_ph = find_ph(s, 12)
    lines = []
    for ver, desc in timeline:
        lines.append((ver, {"size": 14, "bold": True}))
        lines.append((f"   {desc}", {"size": 11, "level": 1}))
    lines.append(("", {"size": 10}))
    lines.append((
        "30+ new features across 7 releases  •  6 major security & compliance "
        "enhancements  •  3 hardware generations (M5 → M6 → M8)  •  NDR Engine, "
        "Webex integration, IPv6, Dashboard improvements",
        {"size": 11, "bold": True},
    ))
    set_multi(body_ph, lines)

    # ---- Slide 5: 7.4.1 ----
    add_release_slide(prs,
        "Version 7.4.1 — Single-Node Data Store, Multi-Telemetry & Alerts Dashboard",
        "September 2022",
        [
            ("Data Store", [
                "Single Node Data Store support (max 4 Flow Collectors; expandable to Multi-Node)",
                "Multi-Telemetry: NetFlow, NVM, and SAL Firewall Logs ingested simultaneously on a single Data Store",
                "New Data Store tab in Central Management: Database Control, Database Retention, and Database Update Status sub-tabs",
                "Update All Data Nodes button in Update Manager; monitor progress via Database Update Status",
                "Private LAN IP enforcement: first three octets must be 169.254.42; subnet must be /24",
                "New appliance error states: Data Store Not Initialized and Data Store Not Configured shown in Inventory",
                "Data Store Flow Collectors identified with a “Data Store” tag in Central Management",
            ]),
            ("Analytics", [
                "Alerts Dashboard: click an alert for details, supporting observations; pivot to Flow Analysis and Device Report",
                "New Collection Trend Reports (NetFlow, SAL Firewall Logs, NVM) and Database Ingest Trend Reports for capacity planning",
                "Appliance status label: “Up” renamed to “Connected” in Central Management",
            ]),
            ("Platform", [
                "New Flow Collector Database Updates Dropped alarm — telemetry updates dropped due to Data Store connectivity issues",
            ]),
        ],
    )

    # ---- Slide 6: 7.4.2 ----
    add_release_slide(prs,
        "Version 7.4.2 — New Menu, ECDSA Certs, Site Redundancy & New Hardware",
        "April 2023",
        [
            ("UI / UX", [
                "New menu structure: Monitor, Investigate, Configure, Report — full page mapping in release notes",
                "Certificate expiration system alarms at 90/60/30/14/3 days and on expiry; email notifications via Response Management",
            ]),
            ("Data Store", [
                "Transition Non-Data Store Flow Collectors to Data Store without pre-transition data loss; Transition tag shown in Inventory",
                "Redundant Site Configuration: near-redundancy across two SNA clusters (manual sync of domain & Analytics config)",
                "New hardware: DN 6300 (v7.4.2+), Manager 2300, Flow Collector 4300 (virtual and hardware editions)",
                "Oldest Data in Data Store table: shows date of oldest record per day — aids transition planning and retention decisions",
            ]),
            ("Security", [
                "ECDSA certificate compatibility: upload custom certs with NIST P-256, P-384, or P-521 keys",
                "Certificate Refresh: regenerate unexpired Cisco self-signed certificates via Manager SystemConfig",
                "Fixed (LVA-719): Active Directory Lookup Configuration password was stored in cleartext",
            ]),
            ("Analytics", [
                "New alerts: LDAP Connection Spike, Outbound LDAP Spike, Protocol Forgery, Repeated Umbrella Sinkhole Communications",
                "New observation: Umbrella Sinkhole Hit Observation",
                "Analytics Alerts and Observations: SMC Failover support added — processed on primary Manager only",
                "Alert renames: Outbound SMB Spike → Outbound SMB Connection Spike; SMB Connection Spike → SMB Connection Spike: Internal",
                "NVM Advanced Settings: nvm_to_flow_cache and nvm_filter_untrusted_flows (default 0; set to 1 for improved NVM untrusted traffic handling)",
            ]),
            ("Platform", [
                "MTU configurable on eth0 (default 1500; max 8,192 for Firewall Logs; 9,216 for NetFlow/sFlow/NVM)",
                "VMware 8.0 support added (v7.4.2 compatible with VMware 7.0 and 8.0)",
            ]),
        ],
    )

    # ---- Slide 7: 7.5.0 ----
    add_release_slide(prs,
        "Version 7.5.0 — XDR Posting, IPv6/Dual-Stack, TLS 1.3 & Restricted CLI",
        "January 2024",
        [
            ("Analytics", [
                "Post SNA alerts to Cisco XDR via Alert Details page or Response Management rules",
                "Firewall Logs for Network Detections: detections based on SAL OnPrem data — query in flow searches, custom security events, Report Builder",
                "Network Diagrams moved into core SNA (was a separate app); Report → Network Diagrams",
            ]),
            ("Platform", [
                "Full IPv6 and Dual Stack support for Managers, Flow Collectors, and Flow Sensors",
                "Appliance Setup Tool replaced by First Time Setup — configure each appliance via the console on first login",
                "Data Store Backup: SystemConfig menu with dry-run, backup management, and size estimation",
                "MongoDB upgraded to 6.0.9 (requires AVX/AVX2 CPU — verify hardware compatibility before upgrading)",
                "Restricted CLI Access: no default root password; temporary root access requires contacting Cisco Support",
                "Database Backup (Non-Data Store): no longer required to delete database snapshots before creating a backup",
                "NVM enhancements: add endpoints to host groups; Custom Security Events based on endpoint connections; NetFlow detections on NVM traffic; off-network flows in Report Builder",
            ]),
            ("Security", [
                "TLS 1.2 and 1.3 supported by default; TLS 1.3-only available (not supported on Data Store deployments)",
                "Simplified Trust Store: upload only self-signed or root certificate — no full chain upload needed",
                "Certificate Refresh: regenerate self-signed appliance identity certs via SystemConfig; host info (IP, hostname, domain) preserved",
            ]),
            ("UI / UX", [
                "Manager UI font and color updates",
                "Host Group Management now sorts IP addresses alphanumerically",
            ]),
        ],
    )

    # ---- Slide 8: 7.5.1 ----
    add_release_slide(prs,
        "Version 7.5.1 — Left-Nav Menu, SAL OnPrem In-Box, MongoDB 7 & MFA",
        "July 2024",
        [
            ("UI / UX", [
                "New left navigation menu replaces top-menu structure — aligned with Breach Protection Suite design",
                "Network Insights Dashboard: 7 default report tiles (flow trends, host group traffic, NVM); Report Scheduling with PDF/CSV email delivery",
                "ISE ANC (Adaptive Network Control) action configurable for Alarms and Alerts via Configure → Detection → Response Management → Actions",
                "Cisco XDR Analytics: Secure Cloud Analytics is now part of Cisco XDR (referred to as Cisco XDR Analytics)",
                "Direct upload of diagnostic packs to a TAC case from the appliance console (SystemConfig)",
                "Enable or disable SSH via the appliance console (SystemConfig → Advanced → SSH)",
            ]),
            ("Platform", [
                "SAL OnPrem moved into core SNA — no longer a separate app",
                "NVM licensing merged with NetFlow FPS — no separate Endpoint license required from v7.5.1",
                "MongoDB upgraded to 7.0.5 (requires AVX/AVX2 CPU); OpenSSL upgraded to OpenSSL 3 — affects .p12/.pfx/.pks cert file encryption",
                "Direct Software Downloads (Beta): patches/update files downloaded directly to Update Manager via Cisco Automatic Software Distribution",
                "Increased minimum storage for Flow Collector VE with Data Store: up to 500 GB at 120,000+ FPS",
                "Delete All SWU Files button added to Update Manager",
                "Firewall Events: added support for latest FTD event fields through v7.7.0",
            ]),
            ("Security", [
                "MFA via SSO: ADFS, Okta, Login.gov, Microsoft Entra ID supported",
                "SNMPv3 SHA-2 authentication and AES256 encryption added; crypto control in Central Manager",
                "NTLMv1 removed — only NTLMv2 connections supported from v7.5.1",
            ]),
            ("Deprecated / Removed", [
                "M4 appliances (Manager 2200/2220, FC 4200/5020/5200, FS 1200/2200/3200/4200, UD 2200) not supported — remove from cluster before upgrading",
                "Cisco SecureX: end-of-sale; TAC support until 31 Jul 2024 — migrate integrations to Cisco XDR",
                "Global Threat Alerts: removed as a separate cloud-delivered detection engine — use Analytics and Threat Feed instead",
                "Packet Analyzer appliance: end of support",
                "SAL OnPrem Manager-only (single-node) deployment: end of support — requires Flow Collector and Data Store",
            ]),
        ],
    )

    # ---- Slide 9: 7.5.2 ----
    add_release_slide(prs,
        "Version 7.5.2 — Zeek Telemetry, NVM Alerts, Dark Mode & Static-Route Removal",
        "February 2025",
        [
            ("Analytics", [
                "Zeek Telemetry support (requires Data Store + Analytics; enable on Flow Collector via Advanced Settings → enable_zeek=1)",
                "New NVM alerts: Potential Gamaredon C2 Callout, Suspicious Curl Behavior, Suspicious MSHTA Execution, Suspicious Process Path",
                "New Zeek alerts: DNS Traffic to Tor Proxy, PetitPotam Attack Via EFS RPC Calls, Possible Impacket SecretDump Activity, Remote Task Creation via ATSVC Named Pipe, Suspicious PsExec Execution",
                "Six alerts renamed: Anomalous Domain Controller Activity, Country Watchlist: Remote Access / Protocol Violation, SMB Connection Spike: Internal / Outbound, Suspected Port Abuse: External",
                "Host Group Automation: daily ISE-based endpoint group creation by Endpoint OS, Profile, and SGT",
            ]),
            ("UI / UX", [
                "Dark Mode Theme: Light, Dark, or Auto (default; matches OS preference); stored per browser session",
                "Report Builder: +New Report and +New Dashboard options; Schedule History tab with PDF/CSV delivery formats",
                "Security Insight Dashboard: new Alerts view toggle alongside existing Alarms view (requires Data Store + Analytics)",
                "Audit Log Destination: two remote syslog servers now configurable (previously one)",
                "Packet Capture moved to appliance console (SystemConfig) and removed from Appliance Administration interface",
                "Diagnostics Pack creation centralised in Central Management → Inventory → Support",
            ]),
            ("Platform", [
                "Nutanix AHV support validated: AOS 6.8, AHV v.20230302.101026, Prism Central pc.2024.1.0.2",
                "Data Store DB Security tab: update self-signed Data Store database identity cert validity (1–5 years)",
                "CRL file upload API introduced for custom revocation checking",
                "RADIUS Message-Authenticator: enable to authenticate and ensure RADIUS packet integrity (prevents spoofing)",
            ]),
            ("Deprecated / Removed", [
                "Static Routes: no longer supported from v7.5.2 onwards — remove all existing static routes before upgrading",
            ]),
        ],
    )

    # ---- Slide 10: 7.5.3 ----
    add_release_slide(prs,
        "Version 7.5.3 — Detections Pack Mgmt, Inter-DN Encryption & HTTP/2",
        "August 2025",
        [
            ("Analytics", [
                "Detections Pack Management: install detection SWU files from Cisco Software Central; each new pack auto-activates on install",
                "Zeek Database Ingest Trend Report: view Zeek conn.log events written to the Data Store; identify interruptions",
                "Zeek Logs Report: review Zeek telemetry logging events by log type for a specific Flow Collector",
                "Host Group Automation now supports more than 2 million endpoints with an improved UX",
                "Flow Rate Usage Report: track 95th-percentile FPS by telemetry type vs. licensed FPS limit",
            ]),
            ("Security", [
                "Inter-Data Node Encryption: configure encryption for Data Node traffic via Central Management → Data Store → Database Security tab",
                "Data Store database password policy updated to match Manager password complexity requirements",
                "TACACS+: multi-server configurations are split into separate authentication services on upgrade — review post-upgrade",
                "ISE: only the ISE Root CA cert should remain in Manager Trust Store; remove ISE Sub CA and Node certs if previously installed",
                "Additional Certificate Path Validation debug logs for Common Criteria compliance (enabling significantly increases log volume)",
                "SSO: option to disable requesting/validating IdP authentication context — resolves authentication context class errors",
            ]),
            ("Platform", [
                "HTTP/2 support for incoming connections (disabled by default in new deployments; enable via SystemConfig → Network)",
                "Interfaces and Exporters Cleaner: automatically removes inactive interfaces and exporters to maintain performance",
                "QR Code option in SystemConfig to obtain Challenge Code for root access — alternative to typing the code",
                "Associated Flows API: new API for alarm enrichment (DevNet documentation)",
                "SSH no longer required for routine Data Node maintenance; Data Nodes now use restricted SSH on port 9222 for inter-node communication only",
                "SAL OnPrem and Zeek telemetry included in FPS licensing from v7.5.3 — no separate SAL license required",
            ]),
            ("UI / UX", [
                "Report Builder redesign: report parameters under the Information icon; edit and export via Actions menu",
                "Updated design on Login and Host Group Automation pages for consistency with other Cisco products",
            ]),
        ],
    )

    # ---- Slide 11: 7.6.0 ----
    add_release_slide(prs,
        "Version 7.6.0 — New UCS Hardware, IPv6 Data Nodes, Webex Webhook & Dashboard Pinning",
        "March 2026  |  Codename: Batwoman",
        [
            ("Platform", [
                "New generation UCS hardware supported — see the Hardware and Version Support Matrix for compatible models",
                "Upgrade path from 7.5.0, 7.5.1, 7.5.2, or 7.5.3",
                "IPv6 support extended to Data Nodes — management interface and private LAN support IPv6-only and Dual Stack modes",
                "Post-upgrade synchronization required for Dual Stack Data Nodes via SystemConfig → Data Store → New Appliances",
                "System Date, Time, and Uptime now visible in SystemConfig About menu",
                "View or delete Trust Store certificates via SystemConfig plugin (use only when Central Management is unavailable)",
                "Change Sysadmin user password via web UI (requires enabling Sysadmin Password option in SystemConfig → Security)",
            ]),
            ("Analytics", [
                "Cisco Webex Webhook: new Response Management action type (Alarm and Alert variants) — integrate SNA with Cisco Webex",
                "Detections Pack findings appear as Analytics Alerts and Observations in full UI, XDR, and SIEM pipelines",
                "Enhanced host classifier with expanded device types",
            ]),
            ("UI / UX", [
                "Dashboard pinning: pin or unpin dashboards to your Home page via the Pin icon in Report Builder",
                "Dashboard scheduling: schedule dashboards via Ellipsis → Actions → Schedule",
                "Certificate display: Issued To and Issued By fields now show Common Name (CN) instead of Organisation across Trust Store, Appliance Identity, Client Identity, and Data Store certs",
            ]),
            ("Security", [
                "Enhanced Data Store database certificate management: upload custom or generate self-signed identity certs via Central Management → Data Store → Database Security tab",
                "SNMP Agent: underscore (_) now supported in Username, SysName, SysLocation, and SysDescription fields",
            ]),
            ("Deprecated / Removed", [
                "FS 4210: not supported in v7.6.0 or later; last supported version was v7.5.3 — plan replacement before upgrading",
                "Desktop Client: no new features or bug fixes — migrate all workflows to Manager Web UI",
            ]),
        ],
    )

    # ---- Slide 12: Live Demo — Statement layout ----
    s = prs.slides.add_slide(get_layout(prs, L_STATEMENT))
    set_text(find_ph(s, 0), "LIVE DEMO")
    demo_body = find_ph(s, 11)
    set_multi(demo_body, [
        ("Enhanced Reporting & Dashboards in SNA 7.6.0", {"size": 16, "bold": True}),
        ("", {"size": 8}),
        ("• Dashboard Pinning — pin critical dashboards to Home page", {"size": 12}),
        ("• Dashboard Scheduling — automate dashboard delivery",       {"size": 12}),
        ("• Webex Webhook alerts — real-time SOC notifications",       {"size": 12}),
        ("• Detection Pack Findings in Analytics Alerts & Observations", {"size": 12}),
        ("• Report Builder — customizable visualizations & data export", {"size": 12}),
    ])

    # ---- Slide 13: Upgrade Path & Resources — 3 columns ----
    s = prs.slides.add_slide(get_layout(prs, L_3_COL))
    set_text(find_ph(s, 0), "Upgrade Path & Resources")
    set_text(find_ph(s, 11), "Direct upgrade paths available — plan your upgrade today")
    paths = [
        ("From 7.4.1",
         "→ 7.4.2 → 7.5.x → 7.6.0",
         "Step upgrade via 7.4.2 required first."),
        ("From 7.4.2",
         "→ 7.5.x → 7.6.0",
         "Step upgrade via any 7.5.x version."),
        ("From 7.5.0 / 7.5.1 / 7.5.2 / 7.5.3",
         "→ 7.6.0",
         "Direct upgrade supported."),
    ]
    col_phs = sorted([ph for ph in s.placeholders if ph.placeholder_format.idx in (13, 14, 15)],
                    key=lambda p: p.placeholder_format.idx)
    for ph, (title, arrow, note) in zip(col_phs, paths):
        set_multi(ph, [
            (title, {"size": 14, "bold": True}),
            (arrow, {"size": 13}),
            (note,  {"size": 11}),
            ("", {"size": 8}),
            ("Resources:", {"size": 11, "bold": True}),
            ("• Release Notes — cisco.com/c/en/us/support/security/stealthwatch/products-release-notes-list.html", {"size": 9}),
            ("• Upgrade Guides — cisco.com/c/en/us/support/security/stealthwatch/products-installation-guides-list.html", {"size": 9}),
            ("• Release Timeline — learnsecureanalytics.cisco.com", {"size": 9}),
            ("• TAC Support — mycase.cloudapps.cisco.com", {"size": 9}),
        ])

    # ---- Slide 14: Key Takeaways — 4 columns ----
    s = prs.slides.add_slide(get_layout(prs, L_4_COL))
    set_text(find_ph(s, 0), "Key Takeaways")
    set_text(find_ph(s, 11), "Four reasons to plan your upgrade now")
    takeaways = [
        ("Don't Stay Behind",
         "Staying on 7.4.1 means no security patches, no M8 support, and missing critical detection capabilities."),
        ("Detection Innovation",
         "The NDR Engine, Zeek detections, and Webex webhooks in 7.5.0–7.6.0 represent a generational leap in threat detection and SOC workflow integration."),
        ("Compliance Ready",
         "Inter-DN encryption, IPv6, cert management, and DoDIN/CC certifications make 7.5.3+ mandatory for regulated environments."),
        ("Performance Gains",
         "M8 hardware support in 7.6.0 delivers 2–3x performance — handle more FPS with fewer appliances."),
    ]
    col_phs = sorted([ph for ph in s.placeholders if ph.placeholder_format.idx in (13, 14, 15, 16)],
                    key=lambda p: p.placeholder_format.idx)
    for ph, (title, body) in zip(col_phs, takeaways):
        set_multi(ph, [
            (title, {"size": 14, "bold": True}),
            (body,  {"size": 11}),
        ])

    # ---- Slide 15: Thank You / Questions ----
    s = prs.slides.add_slide(get_layout(prs, L_THANK_YOU))
    set_text(find_ph(s, 0), "Questions?")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    if not SRC_PPTX.exists():
        raise SystemExit(f"Source not found: {SRC_PPTX}")
    if not TPL_POTX.exists():
        raise SystemExit(f"Template not found: {TPL_POTX}")

    base_pptx = potx_to_pptx(TPL_POTX)
    prs = Presentation(str(base_pptx))

    build(prs)
    prs.save(str(OUT_PPTX))
    print(f"Wrote {OUT_PPTX}  ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
