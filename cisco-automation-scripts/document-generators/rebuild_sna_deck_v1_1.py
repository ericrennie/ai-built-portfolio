"""Rebuild SNA 7.6.0 upgrade deck with star headlines + trimmed bullets -> v1.1."""
from copy import deepcopy
from pptx import Presentation
from pptx.util import Pt
from lxml import etree

SRC = 'Unlock Smarter Security - Upgrade to SNA 7.6.0_erennie_11May2026_v1.0.pptx'
DST = 'Unlock Smarter Security - Upgrade to SNA 7.6.0_erennie_12May2026_v1.1.pptx'

# (slide_index_1based, new_title, {textbox_name: [bullet, bullet, ...]})
# textbox name "TextBox 12" = left col body, "TextBox 16" = middle/right body,
# "TextBox 20" = bottom-right body, "TextBox 6" = bottom-left body,
# "TextBox 25" = 7.6.0 deprecated body
RELEASES = {
    5: {
        "title": "7.4.1 — ★ Data Store arrives: Single-Node, Multi-Telemetry",
        "bodies": {
            "TextBox 12": [  # Data Store
                "Single Node Data Store (max 4 Flow Collectors; expandable to Multi-Node)",
                "Multi-Telemetry: NetFlow, NVM, and SAL Firewall Logs on one Data Store",
                "New Data Store tab in Central Management (Control / Retention / Update Status)",
            ],
            "TextBox 16": [  # Analytics
                "★ Alerts Dashboard — click an alert, pivot to Flow Analysis & Device Report",
                "New Collection & Database Ingest Trend Reports for capacity planning",
            ],
            "TextBox 20": [  # Platform
                "New Flow Collector \"Database Updates Dropped\" alarm for DS connectivity issues",
            ],
        },
    },
    6: {
        "title": "7.4.2 — ★ New 4300/2300/6300 hardware + redesigned menu",
        "bodies": {
            "TextBox 12": [  # Data Store
                "★ New hardware: DN 6300, Manager 2300, Flow Collector 4300 (virtual & physical)",
                "Transition Non-Data Store FCs to Data Store with no data loss",
                "Redundant Site Configuration across two SNA clusters",
            ],
            "TextBox 16": [  # Analytics
                "New alerts: LDAP Spike, Protocol Forgery, Repeated Umbrella Sinkhole",
                "Analytics SMC Failover — processed on primary Manager only",
            ],
            "TextBox 20": [  # Platform
                "MTU configurable on eth0 (up to 8,192 FW Logs / 9,216 NetFlow)",
                "VMware 8.0 support added",
            ],
            "TextBox 6": [  # UI/UX
                "★ New menu: Monitor, Investigate, Configure, Report",
                "Certificate expiration alarms at 90/60/30/14/3 days + email notifications",
            ],
        },
    },
    7: {
        "title": "7.5.0 — ★ IPv6 / Dual-Stack + TLS 1.3 + XDR posting",
        "bodies": {
            "TextBox 12": [  # Platform
                "★ Full IPv6 & Dual Stack for Managers, Flow Collectors, Flow Sensors",
                "Data Store Backup via SystemConfig (dry-run, mgmt, size estimation)",
                "Restricted CLI access — no default root password",
                "MongoDB 6.0.9 (requires AVX/AVX2 CPU)",
            ],
            "TextBox 16": [  # Analytics
                "★ Post SNA alerts to Cisco XDR via Alert Details or Response Management",
                "Firewall Logs for Network Detections (SAL OnPrem data)",
            ],
            "TextBox 20": [  # Security
                "TLS 1.2 & 1.3 by default; TLS 1.3-only available (non-DS)",
                "Simplified Trust Store — upload root cert only, no full chain",
            ],
        },
    },
    8: {
        "title": "7.5.1 — ★ SAL OnPrem is now in-box + new left-nav UI",
        "bodies": {
            "TextBox 12": [  # Platform
                "★ SAL OnPrem moved into core SNA — no separate app",
                "NVM licensing merged into NetFlow FPS — no separate Endpoint license",
                "MongoDB 7.0.5; OpenSSL 3 (affects .p12/.pfx encryption)",
            ],
            "TextBox 16": [  # Deprecated / Removed
                "M4 appliances no longer supported — remove before upgrading",
                "Cisco SecureX end-of-sale — migrate to Cisco XDR",
                "Global Threat Alerts removed; Packet Analyzer EOS",
            ],
            "TextBox 20": [  # Security
                "MFA via SSO: ADFS, Okta, Login.gov, Microsoft Entra ID",
                "SNMPv3 SHA-2 + AES256; NTLMv1 removed",
            ],
            "TextBox 6": [  # UI/UX
                "★ New left-nav menu — aligned with Breach Protection Suite",
                "Network Insights Dashboard + Report Scheduling (PDF/CSV email)",
            ],
        },
    },
    9: {
        "title": "7.5.2 — ★ Zeek telemetry goes GA",
        "bodies": {
            "TextBox 12": [  # Platform
                "Nutanix AHV support validated (AOS 6.8)",
                "Data Store identity cert validity now configurable (1–5 years)",
                "RADIUS Message-Authenticator support",
            ],
            "TextBox 16": [  # Deprecated / Removed
                "Static Routes removed — clear all routes before upgrading",
            ],
            "TextBox 20": [  # Analytics
                "★ Zeek Telemetry GA (Data Store + Analytics; enable_zeek=1)",
                "New NVM alerts: Gamaredon C2, Suspicious Curl/MSHTA/Process Path",
                "New Zeek alerts: PetitPotam, Impacket SecretDump, PsExec, Tor DNS",
                "Host Group Automation — daily ISE-based endpoint groups",
            ],
            "TextBox 6": [  # UI/UX
                "★ Dark Mode (Light / Dark / Auto)",
                "Report Builder: +New Report / +New Dashboard, Schedule History",
                "Two remote syslog destinations for Audit Log",
            ],
        },
    },
    10: {
        "title": "7.5.3 — ★ Inter-Data Node Encryption + Detections Pack Mgmt",
        "bodies": {
            "TextBox 12": [  # Platform
                "HTTP/2 for incoming connections (opt-in)",
                "Interfaces & Exporters Cleaner removes inactive entries",
                "SAL OnPrem & Zeek included in FPS licensing — no separate SAL license",
                "Restricted SSH on port 9222 for inter-Data-Node only",
            ],
            "TextBox 16": [  # Security
                "★ Inter-Data Node Encryption (Central Mgmt → Data Store → DB Security)",
                "DS database password policy aligned with Manager complexity",
            ],
            "TextBox 20": [  # Analytics
                "★ Detections Pack Management — install SWU packs from Cisco Software Central",
                "Zeek Database Ingest Trend & Zeek Logs reports",
                "Host Group Automation scales to 2M+ endpoints",
                "Flow Rate Usage Report — 95th-percentile FPS vs. license",
            ],
            "TextBox 6": [  # UI/UX
                "Report Builder redesign — parameters under Info icon, edit/export via Actions",
                "Updated Login & Host Group Automation pages",
            ],
        },
    },
    11: {
        "title": "7.6.0 — ★ Cisco Webex Webhook + Dashboard Pinning & Scheduling",
        "bodies": {
            "TextBox 12": [  # Platform
                "New-generation UCS hardware supported (see Hardware & Version Matrix)",
                "Upgrade path from 7.5.0 / 7.5.1 / 7.5.2 / 7.5.3",
                "IPv6 extended to Data Nodes (management + private LAN, Dual Stack)",
                "Date/Time/Uptime in SystemConfig About menu",
            ],
            "TextBox 16": [  # Security
                "Enhanced Data Store DB certificate management (custom or self-signed)",
                "SNMP Agent — underscore now allowed in identity fields",
            ],
            "TextBox 20": [  # Analytics
                "★ Cisco Webex Webhook — new Response Management action (Alarm & Alert)",
                "Detections Pack findings surfaced in UI, XDR, and SIEM pipelines",
            ],
            "TextBox 6": [  # UI/UX
                "★ Dashboard Pinning — pin/unpin dashboards to your Home page",
                "Dashboard Scheduling via Ellipsis → Actions → Schedule",
            ],
            "TextBox 25": [  # Deprecated / Removed
                "FS 4210 not supported in 7.6.0+ — plan replacement (last supported: 7.5.3)",
                "Desktop Client: no new features/fixes — migrate to Manager Web UI",
            ],
        },
    },
}


def replace_textbox_bullets(shape, bullets):
    """Replace the body bullets while preserving font formatting from the first run."""
    tf = shape.text_frame
    # Capture rPr (run properties) from the first run with text, to clone formatting
    first_para = tf.paragraphs[0]
    template_run = None
    for p in tf.paragraphs:
        for r in p.runs:
            template_run = r
            break
        if template_run is not None:
            break

    # Capture XML templates
    nsmap = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
    tmpl_rPr = None
    tmpl_pPr = None
    if template_run is not None:
        rPr = template_run._r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}rPr')
        if rPr is not None:
            tmpl_rPr = deepcopy(rPr)
        pPr = first_para._pPr
        if pPr is not None:
            tmpl_pPr = deepcopy(pPr)

    # Remove all existing <a:p> elements
    txBody = tf._txBody
    for p in txBody.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}p'):
        txBody.remove(p)

    a = 'http://schemas.openxmlformats.org/drawingml/2006/main'
    for i, text in enumerate(bullets):
        p = etree.SubElement(txBody, f'{{{a}}}p')
        if tmpl_pPr is not None:
            p.insert(0, deepcopy(tmpl_pPr))
        r = etree.SubElement(p, f'{{{a}}}r')
        if tmpl_rPr is not None:
            r.append(deepcopy(tmpl_rPr))
        t = etree.SubElement(r, f'{{{a}}}t')
        t.text = text


def main():
    prs = Presentation(SRC)
    for idx, spec in RELEASES.items():
        slide = prs.slides[idx - 1]
        # Update title
        for shape in slide.shapes:
            if shape.name == 'Title 1' and shape.has_text_frame:
                tf = shape.text_frame
                # preserve first run formatting
                first_run = None
                for p in tf.paragraphs:
                    for r in p.runs:
                        first_run = r
                        break
                    if first_run:
                        break
                if first_run is not None:
                    first_run.text = spec["title"]
                    # clear other runs/paragraphs
                    a = 'http://schemas.openxmlformats.org/drawingml/2006/main'
                    txBody = tf._txBody
                    paras = txBody.findall(f'{{{a}}}p')
                    # Within first para, drop extra runs after the first
                    first_p = paras[0]
                    runs = first_p.findall(f'{{{a}}}r')
                    for extra in runs[1:]:
                        first_p.remove(extra)
                    # Remove additional paragraphs
                    for extra_p in paras[1:]:
                        txBody.remove(extra_p)
                else:
                    tf.text = spec["title"]
                break

        # Update body textboxes
        by_name = {s.name: s for s in slide.shapes}
        for tb_name, bullets in spec["bodies"].items():
            if tb_name in by_name:
                replace_textbox_bullets(by_name[tb_name], bullets)
            else:
                print(f'WARN: slide {idx} missing {tb_name}')

    prs.save(DST)
    print(f'Wrote {DST}')


if __name__ == '__main__':
    main()
