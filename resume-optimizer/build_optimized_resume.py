"""Build ATS-optimized resume for Eric Rennie."""
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = "/path/to/output/Eric_Rennie_CV_Resume_Optimized.docx"

doc = Document()

# Base style
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

for section in doc.sections:
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)
    section.top_margin = Inches(0.6)
    section.bottom_margin = Inches(0.6)


def add_name(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(20)
    r.font.name = "Calibri"


def add_center(text, size=10, bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold


def add_heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text.upper())
    r.bold = True
    r.font.size = Pt(12)
    # underline via bottom border would require XML; keep clean for ATS
    return p


def add_job_header(title_company, dates):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(title_company)
    r.bold = True
    r.font.size = Pt(11)
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(2)
    r2 = p2.add_run(dates)
    r2.italic = True
    r2.font.size = Pt(10)


def add_bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    r = p.runs[0] if p.runs else p.add_run("")
    # Replace any default run with our own text
    if p.runs:
        p.runs[0].text = text
    else:
        p.add_run(text)
    for run in p.runs:
        run.font.size = Pt(11)


def add_para(text, size=11):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.size = Pt(size)


# ---------- HEADER ----------
add_name("Eric Rennie")
add_center("BEng (Hons) | CEng MIET | CISSP | CCSP | GCIH | AZ-900", size=10)
add_center("Austin, Texas, USA  |  +1 512 470 7050  |  ericrennie@hotmail.com", size=10)

# ---------- SUMMARY ----------
add_heading("Professional Summary")
add_para(
    "Senior Technical Marketing Engineer and Pre-Sales Solutions Architect with 30+ years in "
    "cybersecurity, networking, and customer-facing technical leadership. Specialist in "
    "Network Detection and Response (NDR), Extended Detection and Response (XDR), Cloud "
    "Detection and Response (CDR), SIEM (Splunk Enterprise Security), and network telemetry "
    "(NetFlow, IPFIX, VPC Flow Logs). Directly influenced $24M+ in Cisco Secure Network "
    "Analytics deal revenue over the last 24 months and led a 3-person TME team supporting "
    "global sales, partners, and product management. Builds AI-assisted tooling with OpenAI "
    "Codex, Anthropic Claude Code, and ChatGPT inside Visual Studio Code to accelerate "
    "engineering, demo development, and competitive collateral. Cisco Generative AI Green and "
    "Blue Belt (2025)."
)

# ---------- KEY SKILLS ----------
add_heading("Core Skills")
skills = [
    "Pre-Sales Engineering & Technical Marketing: product demos, POCs, RFP/RFI, BOM creation, customer presentations, executive briefings",
    "Network Detection & Response (NDR): Cisco Secure Network Analytics (Stealthwatch), Cisco Telemetry Broker, ExtraHop / Vectra / Darktrace competitive positioning",
    "Extended Detection & Response (XDR): Cisco XDR, incident correlation, telemetry integration",
    "Cloud Detection & Response (CDR): Cisco Secure Cloud Analytics across AWS, Azure, GCP, and Kubernetes (GKE)",
    "SIEM: Splunk, Splunk Enterprise Security, Splunk HEC ingestion, SPL dashboard development",
    "Identity & Policy: Cisco ISE, TrustSec, SD-Access (SDA)",
    "Network Telemetry: NetFlow v5/v9, IPFIX, sFlow, VPC Flow Logs, NSG Flow Logs, syslog",
    "Application & Network Performance: Riverbed/OPNET (ARX, ATX, AMX, ASX), NetQoS/CA",
    "Packet Analysis & Troubleshooting: Wireshark, Riverbed Pilot, Cascade Shark",
    "Routing & Switching: BGP, OSPF, EIGRP, ISIS, RIP, MPLS, IPsec, SNMP",
    "Cloud Platforms: AWS (Certified Solutions Architect Associate, Security Specialty), Microsoft Azure (AZ-900), GCP",
    "Containers & Virtualization: Kubernetes (GKE), Docker, VMware ESXi, VirtualBox",
    "Python Automation: 60+ scripts for lab build-out, document generation, Splunk HEC ingestion, competitive analysis",
    "AI-Assisted Development: OpenAI Codex, Anthropic Claude Code, ChatGPT, Model Context Protocol (MCP) server development, Visual Studio Code",
    "Programming & Scripting: Python, Bash, PowerShell, YAML, JSON",
    "Certifications: CISSP, CCSP, GCIH, AWS Security Specialty, AWS Solutions Architect Associate, AZ-900",
]
for s in skills:
    add_bullet(s)

# ---------- EXPERIENCE ----------
add_heading("Professional Experience")

# --- Cisco TME ---
add_job_header(
    "Global Technical Marketing Engineer (Technical Leader) — Network Security",
    "Cisco Systems, Austin, Texas, USA  |  Jul 2022 – Present",
)
tme_bullets = [
    "Lead a 3-person Technical Marketing team for Cisco Secure Network Analytics (NDR) and Cisco Telemetry Broker, owning collateral, labs, RFI/RFP responses, POCs, and BOM support across global sales (2022–present).",
    "Directly supported $24.4M+ in closed and active NDR pipeline over 24 months across enterprise customers in financial services, energy/utilities, transportation, and defense.",
    "Delivered 10 customer POCs per year for Secure Network Analytics and Telemetry Broker, accelerating deal cycles and de-risking customer adoption.",
    "Produced 6 webinars per year on SNA roadmap, upgrades, and features, reaching audiences of 50–100+ technical attendees per session.",
    "Delivered 2 breakout sessions at Cisco Live (US and Amsterdam, 2024–2025), building lab content and presentations for paying delegates.",
    "Authored 4 competitive assets — SNA vs ExtraHop, SNA vs Vectra AI, SNA vs Darktrace, and an NDR market overview — used by sales for executive briefings and competitive displacements.",
    "Built a Model Context Protocol (MCP) server for Cisco Secure Network Analytics, enabling LLM clients to query flows, hosts, alarms, and detections in natural language (2025).",
    "Developed a Nexus 9300v OVA repackaging tool with Claude Code, fixing and re-bundling N9Kv OVA images; adopted by at least one additional Cisco lab outside the TME team (2025).",
    "Built a Splunk HEC ingestion pipeline (with companion UI) that converts Cisco Live Detect detections into JSON and posts them to Splunk Enterprise Security, plus authored Live Detect, Salt/Volt Typhoon, and DEMO_ORG SPL dashboards (2025).",
    "Authored 60+ Python automation scripts covering Cat8000v / N9Kv / flat-L2 / core-gateway lab build-out, connectivity testing, and automated generation of deployment guides, engagement summaries, competitive decks, and solution briefs (2023–2026).",
    "Reduced lab build time by ~39% and saved the TME team ~20 hours per week through AI-assisted automation, scripted demo generation, and reusable lab templates (2024–2026).",
    "Maintain 4 always-on demo environments (2 in Cisco dCloud for global sales, 2 in the TME lab) plus scripted Navattic guided demos for every SNA / CTB solution.",
    "Provide Alpha customer technical support for Cisco Live Detect across 5 enterprise customers in financial services and telecom (2025–2026).",
    "Built a local macOS file-search application to index document contents, cutting research and retrieval time for the TME team.",
    "Run quarterly TME town-hall meetings, manage the official collateral publication pipeline for internal and partner audiences, and represent the team to product management on roadmap and go-to-market initiatives.",
    "Earned Cisco Generative AI Green Belt and Blue Belt (2025); completed Splunk Bootcamp, Using Splunk ES, and Administering Splunk ES (2025); SANS GIAC Certified Incident Handler — GCIH (Jul 2024).",
]
for b in tme_bullets:
    add_bullet(b)

# --- Singapore ---
add_job_header(
    "Regional Senior Technical Solutions Architect — Cyber Security Sales, ASEAN, ANZ & Korea",
    "Cisco Systems, Singapore  |  Nov 2016 – Jun 2022",
)
sg_bullets = [
    "Achieved 187% of sales target with $9.5M in NDR/XDR/CDR revenue across India, ASEAN, and ROK (FY2019); $3.5M (FY2018); $2.5M (FY2017).",
    "Delivered ~20 customer POCs per year across private cloud, public cloud (AWS, Azure, GCP), and Kubernetes (GKE) environments, installing and tuning Stealthwatch / Secure Network Analytics appliances and producing customer-facing assessment reports.",
    "Trained ~10 customers and partners per year via Cisco Test Drive sessions on XDR, NDR, and CDR products.",
    "Presented at AWS Summit Singapore 2019 to 500+ attendees; speaker at Cisco Connect events across multiple ASEAN countries.",
    "Lead technical facilitator between Cisco partners and XDR/NDR opportunities, accelerating partner-led pipeline.",
    "Awards: FY19 Sales Champion (top 10%), APJC Award (2018 & 2019), APJ GSSO Award (2018 & 2019), Global Stealthwatch CSE of the Quarter (2019).",
    "Promoted to Senior grade (2018); attended Talos Champions Residency (2019); achieved Cisco SDA PoV Certification (2019).",
    "Earned CCSP (2022), AWS Security Specialty (2021), Microsoft AZ-900 (2021), AWS Solutions Architect Associate (2020), CISSP (2017).",
]
for b in sg_bullets:
    add_bullet(b)

# --- CSE UK ---
add_job_header(
    "Consulting Systems Engineer — Cyber Threat Defence",
    "Cisco Systems, Reading, UK  |  Jan 2015 – Oct 2016",
)
for b in [
    "Served as Cyber Threat Defence (CTD) architect for Lancope, NaaS/NaaE, ISE, and TrustSec opportunities across Cisco UK & Ireland within the Global Security Sales Organisation (GSSO).",
    "Built labs, delivered demos, created BOMs, and managed Cisco/Lancope security POCs from scoping through to customer assessment report.",
    "Enabled Cisco SEs and sales teams across multiple UK&I theatres to confidently articulate the Cisco/Lancope security value proposition, becoming a trusted technical advisor across regional teams.",
]:
    add_bullet(b)

# --- Entuity ---
add_job_header(
    "Senior Sales Engineer",
    "Entuity, London, UK  |  Sep 2013 – Jan 2015",
)
for b in [
    "Reported to the Global Technical Director and WW VP Sales, delivering pre-sales technical and consultative support across EMEA to enterprises, telecom manufacturers, and service providers.",
    "Scoped solutions, ran product demos and POCs, and delivered architectural designs that drove network management sales growth across the EMEA region.",
    "Built and led customer enablement and training programmes that established Entuity as a credible network management alternative in EMEA accounts.",
]:
    add_bullet(b)

# --- Riverbed ---
add_job_header(
    "Systems Engineer",
    "Riverbed Technology, Slough, UK  |  Jul 2011 – Sep 2013",
)
for b in [
    "Delivered pre-sales and POC support for Riverbed OPNET (Cascade, AppResponse Xpert, AppTransaction Xpert, Pilot) across UK enterprise and government accounts.",
    "Acted as technical leader at seminars, conferences, and customer engagement events; built strong relationships with leading enterprises, government agencies, and telecom providers.",
]:
    add_bullet(b)

# --- CA ---
add_job_header(
    "Senior Services Architect — CA Service Assurance (EMEA)",
    "Computer Associates (CA Technologies), Slough, UK  |  Jul 2007 – Jul 2011",
)
for b in [
    "One of only two NetQoS product experts across EMEA following CA's acquisition of NetQoS.",
    "Delivered implementation, integration, audit, and consulting engagements across the full CA/NetQoS Service Assurance suite (ReporterAnalyzer/NPC, SuperAgent, NetVoyant, NetAnalyst, GigaStor, VoIP Monitor, Anomaly Detector).",
    "Built and delivered internal training for CA sales and services teams plus external training for customers and partners across EMEA.",
]:
    add_bullet(b)

# --- Earlier roles ---
add_job_header(
    "Earlier Career",
    "1990 – 2007",
)
for b in [
    "Network Designer — Global Crossing, Basingstoke, UK (Jan 2005 – Jul 2007): Designed MPLS and secure DSL networks for enterprise and government customers.",
    "Product Consultant — Radiant Networks, Little Chesterford, UK (Jan 2001 – Jan 2005): Pre-sales and product consulting for fixed-wireless mesh networking.",
    "Systems Engineer — NTL, Winchester, UK (Sep 1998 – Jan 2001).",
    "Principal Network Design Engineer — Racal Telecom Networks, Basingstoke, UK (Apr 1996 – Sep 1998).",
    "Communications Systems Design Engineer — UK Ministry of Defence, RAF Signals Engineering Establishment, RAF Henlow, UK (Sep 1992 – Apr 1996).",
    "Graduate Engineer — UK Ministry of Defence, Defence Engineering Service, Bath, UK (Sep 1990 – Sep 1992).",
]:
    add_bullet(b)

# ---------- EDUCATION ----------
add_heading("Education")
for b in [
    "BEng (Hons) Electrical & Electronic Engineering — University of Brighton (Brighton Polytechnic), United Kingdom (1987 – 1990).",
    "BTEC National Diploma in Technology (Engineering) — Cardiff Metropolitan University (SGIHE) Llandaff, United Kingdom (1985 – 1987).",
]:
    add_bullet(b)

# ---------- CERTIFICATIONS ----------
add_heading("Certifications & Professional Development")
add_para("Current:", size=11)
for b in [
    "Chartered Engineer (CEng), UK Engineering Council, no. 483454.",
    "Member of the Institution of Engineering and Technology (MIET), no. 24517041.",
    "CISSP — Certified Information Systems Security Professional (ISC2 no. 589243, 2017).",
    "CCSP — Certified Cloud Security Professional (2022).",
    "GCIH — SANS GIAC Certified Incident Handler (Jul 2024).",
    "Microsoft Azure Fundamentals — AZ-900 (2021).",
    "Cisco Generative AI Green Belt and Blue Belt (2025).",
    "Splunk: Bootcamp / Using Splunk ES / Administering Splunk ES (2025).",
]:
    add_bullet(b)

add_para("Previously held (expired):", size=11)
for b in [
    "AWS Certified Security – Specialty (2021); AWS Certified Solutions Architect – Associate (2020).",
    "Cisco: CCIE R&S (written 2006, 2009), CCIP, CCNP, CCDP, CCDA, CCNA (1999–2018).",
    "Riverbed Certified Solutions Associate / Professional – NPM (2013).",
    "Lancope Stealthwatch SNO / SSO / ICBS (2015).",
]:
    add_bullet(b)

# ---------- ADDITIONAL ----------
add_heading("Additional Information")
add_bullet("Nationality / Work Authorisation: British citizen; US Lawful Permanent Resident (Green Card).")
add_bullet("Driving Licence: Full clean UK and US (Texas) licences.")
add_bullet("Availability: One month notice.")
add_bullet("References available on request.")

doc.save(OUT)
print(f"Saved: {OUT}")
