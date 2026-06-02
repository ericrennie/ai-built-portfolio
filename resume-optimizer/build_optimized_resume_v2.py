"""Algorithm-proof, ATS-safe resume builder — June 2026 edition.

Merges:
- May 26 2026 quantified answers (deal $$, POC counts, team size, hrs saved)
- June 2 2026 AI-augmented profile (MCP, OWASP LLM Top 10, MITRE ATLAS,
  NIST AI RMF, AI-102 target, AIGP target)
- The "4 Rules for an Algorithm-Proof Resume": no tables/columns/images,
  Calibri, standard headers, naturally embedded keywords, quantified bullets.

Output: ~/Desktop/Eric_Rennie_CV_Resume_Optimized_2June2026.docx
"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

OUT = Path.home() / "Desktop" / "Eric_Rennie_CV_Resume_Optimized_2June2026.docx"

doc = Document()
for s in doc.sections:
    s.top_margin = Inches(0.6)
    s.bottom_margin = Inches(0.6)
    s.left_margin = Inches(0.7)
    s.right_margin = Inches(0.7)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


def H(text, size=14, center=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(size)
    if center:
        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p.paragraph_format.space_after = Pt(2)
    return p


def P(text, bold=False, center=False, size=11):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    if center:
        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p.paragraph_format.space_after = Pt(2)
    return p


def B(text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    p.paragraph_format.space_after = Pt(0)
    return p


def role(title, org_loc_dates):
    p = doc.add_paragraph()
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p2 = doc.add_paragraph()
    r2 = p2.add_run(org_loc_dates)
    r2.italic = True
    r2.font.size = Pt(10)
    p2.paragraph_format.space_after = Pt(2)


# --- Header ---
P("Eric Rennie", bold=True, center=True, size=18)
P("BEng (Hons) | CEng MIET | CISSP | CCSP | GCIH | AZ-900", center=True, size=10)
P("Austin, Texas, USA  |  +1 512 470 7050  |  ericrennie@hotmail.com",
  center=True, size=10)

# --- Professional Summary ---
H("PROFESSIONAL SUMMARY")
P(
    "AI-augmented Senior Technical Marketing Engineer and Pre-Sales Solutions "
    "Architect with 30+ years in cybersecurity, networking, and customer-facing "
    "technical leadership. Specialist in Network Detection and Response (NDR), "
    "Extended Detection and Response (XDR), Cloud Detection and Response (CDR), "
    "SIEM (Splunk Enterprise Security), and network telemetry (NetFlow, IPFIX, "
    "VPC Flow Logs). Directly supported $24.4M+ in Cisco Secure Network "
    "Analytics deal revenue over the last 24 months and leads a 3-person TME "
    "team serving global sales, partners, and product management. Designs and "
    "ships LLM-powered tools end-to-end — including a Model Context Protocol "
    "(MCP) server for Cisco Secure Network Analytics, a Splunk HEC ingestion "
    "pipeline that streams Cisco Live Detect detections into Splunk Enterprise "
    "Security, and a Nexus 9300v OVA repackaging utility — built with Anthropic "
    "Claude (Claude Code), OpenAI Codex, and GitHub Copilot inside Visual "
    "Studio Code. Cisco Generative AI Green and Blue Belt (2025); actively "
    "expanding into AI security and governance (OWASP LLM Top 10, MITRE ATLAS, "
    "NIST AI RMF) and targeting Microsoft Azure AI Engineer Associate (AI-102) "
    "and IAPP AI Governance Professional (AIGP) certifications. Targeting AI "
    "Security Solutions Architect and Pre-Sales roles."
)

# --- Core Skills ---
H("CORE SKILLS")
SKILLS = [
    "Pre-Sales Engineering & Technical Marketing: product demos, POCs, "
    "RFP/RFI, BOM creation, customer presentations, executive briefings",
    "Generative AI & LLM Application Development: Model Context Protocol "
    "(MCP) servers, Retrieval-Augmented Generation (RAG), prompt engineering, "
    "agentic workflows, Anthropic Claude Code, OpenAI Codex, GitHub Copilot",
    "AI Security & Threat Modelling: OWASP Top 10 for LLM Applications, "
    "MITRE ATLAS adversarial-ML matrix, prompt-injection and data-exfiltration "
    "patterns, LLM red-teaming, content-safety / prompt-shield controls",
    "AI Governance & Risk: NIST AI Risk Management Framework (AI RMF 1.0), "
    "ISO/IEC 42001, EU AI Act awareness; preparing for IAPP AIGP",
    "Network Detection & Response (NDR): Cisco Secure Network Analytics "
    "(Stealthwatch), Cisco Telemetry Broker, ExtraHop / Vectra AI / Darktrace "
    "competitive positioning",
    "Extended Detection & Response (XDR): Cisco XDR, incident correlation, "
    "telemetry integration",
    "Cloud Detection & Response (CDR): Cisco Secure Cloud Analytics across "
    "AWS, Azure, GCP, and Kubernetes (GKE)",
    "SIEM: Splunk, Splunk Enterprise Security, Splunk HEC ingestion, SPL "
    "dashboard development",
    "Identity & Policy: Cisco ISE, TrustSec, SD-Access (SDA)",
    "Network Telemetry: NetFlow v5/v9, IPFIX, sFlow, VPC Flow Logs, NSG Flow "
    "Logs, syslog",
    "Application & Network Performance: Riverbed/OPNET (ARX, ATX, AMX, ASX), "
    "NetQoS/CA",
    "Packet Analysis & Troubleshooting: Wireshark, Riverbed Pilot, Cascade "
    "Shark",
    "Routing & Switching: BGP, OSPF, EIGRP, ISIS, RIP, MPLS, IPsec, SNMP",
    "Cloud Platforms: Microsoft Azure (AZ-900 certified; AI-102 in progress, "
    "Azure OpenAI Service, content safety, RAG), AWS (Solutions Architect "
    "Associate and Security Specialty experience), GCP",
    "Containers & Virtualization: Kubernetes (GKE), Docker, VMware ESXi, "
    "VirtualBox",
    "Python Automation: 60+ scripts for lab build-out, document generation, "
    "Splunk HEC ingestion, competitive analysis",
    "Programming & Scripting: Python, Bash, PowerShell, YAML, JSON",
    "Certifications: CISSP, CCSP, GCIH, Microsoft AZ-900, AWS Security "
    "Specialty (expired), AWS Solutions Architect Associate (expired)",
]
for s in SKILLS:
    B(s)

# --- Professional Experience ---
H("PROFESSIONAL EXPERIENCE")

role("Global Technical Marketing Engineer (Technical Leader) — Network Security",
     "Cisco Systems, Austin, Texas, USA  |  Jul 2022 – Present")
EXP_CISCO_TME = [
    "Lead a 3-person Technical Marketing team for Cisco Secure Network "
    "Analytics (NDR) and Cisco Telemetry Broker, owning collateral, labs, "
    "RFI/RFP responses, POCs, and BOM support across global sales (2022–present).",
    "Directly supported $24.4M+ in closed and active NDR pipeline over the "
    "last 24 months across enterprise customers in financial services, "
    "energy/utilities, transportation, and defense.",
    "Built a Model Context Protocol (MCP) server for Cisco Secure Network "
    "Analytics using Anthropic Claude Code, enabling LLM clients to query "
    "flows, hosts, alarms, and detections via natural language; adopted "
    "internally across the TD&R team (2025).",
    "Designed and shipped a Splunk HEC ingestion pipeline (with companion UI) "
    "that converts Cisco Live Detect detections into JSON and posts them to "
    "Splunk Enterprise Security, plus authored Live Detect, Salt/Volt Typhoon, "
    "and DEMO_ORG SPL dashboards (2025).",
    "Developed a Nexus 9300v OVA conversion / repackaging utility with Claude "
    "Code, fixing and re-bundling N9Kv OVA images; adopted by at least one "
    "additional Cisco lab outside the TME team (2025).",
    "Reduced lab build time by ~39% and saved the TME team ~20 hours per week "
    "through AI-assisted automation, scripted demo generation, and reusable "
    "lab templates (2024–2026).",
    "Authored 60+ Python automation scripts covering Cat8000v / N9Kv / "
    "flat-L2 / core-gateway lab build-out, connectivity testing, and "
    "automated generation of deployment guides, engagement summaries, "
    "competitive decks, and solution briefs (2023–2026).",
    "Delivered 10 customer POCs per year for Secure Network Analytics and "
    "Telemetry Broker, accelerating deal cycles and de-risking customer "
    "adoption.",
    "Produced 6 webinars per year on SNA roadmap, upgrades, and features, "
    "reaching audiences of 50–100+ technical attendees per session.",
    "Delivered 2 breakout sessions at Cisco Live (US and Amsterdam, "
    "2024–2025), building lab content and presentations for paying delegates.",
    "Authored 4 competitive assets — SNA vs ExtraHop, SNA vs Vectra AI, SNA "
    "vs Darktrace, and an NDR market overview — used by sales for executive "
    "briefings and competitive displacements.",
    "Maintain 4 always-on demo environments (2 in Cisco dCloud for global "
    "sales, 2 in the TME lab) plus scripted Navattic guided demos for every "
    "SNA and CTB solution.",
    "Provide Alpha customer technical support for Cisco Live Detect across 5 "
    "enterprise customers in financial services and telecom "
    "(2025–2026).",
    "Developed a Flow-Per-Second Estimator application (VS Code + GitHub "
    "Copilot) used by sales engineers and TMEs for SNA sizing.",
    "Built a local macOS file-search application to index document contents, "
    "cutting research and retrieval time for the TME team.",
    "Run quarterly TME town-hall meetings, manage the official collateral "
    "publication pipeline for internal and partner audiences, and represent "
    "the team to product management on roadmap and go-to-market initiatives.",
    "Earned Cisco Generative AI Green Belt and Blue Belt (2025); completed "
    "Splunk Bootcamp, Using Splunk ES, and Administering Splunk ES (2025); "
    "SANS GIAC Certified Incident Handler — GCIH (Jul 2024).",
]
for b in EXP_CISCO_TME:
    B(b)

role("Regional Senior Technical Solutions Architect — Cyber Security Sales, "
     "ASEAN, ANZ & Korea",
     "Cisco Systems, Singapore  |  Nov 2016 – Jun 2022")
EXP_CISCO_SG = [
    "Achieved 187% of sales target with $9.5M in NDR/XDR/CDR revenue across "
    "India, ASEAN, and ROK (FY2019); $3.5M (FY2018); $2.5M (FY2017).",
    "Delivered ~20 customer POCs per year across private cloud, public cloud "
    "(AWS, Azure, GCP), and Kubernetes (GKE) environments, installing and "
    "tuning Stealthwatch / Secure Network Analytics appliances and producing "
    "customer-facing assessment reports.",
    "Trained ~10 customers and partners per year via Cisco Test Drive "
    "sessions on XDR, NDR, and CDR products.",
    "Presented at AWS Summit Singapore 2019 to 500+ attendees; speaker at "
    "Cisco Connect events across multiple ASEAN countries.",
    "Lead technical facilitator between Cisco partners and XDR/NDR "
    "opportunities, accelerating partner-led pipeline.",
    "Awards: FY19 Sales Champion (top 10%), APJC Award (2018 & 2019), APJ "
    "GSSO Award (2018 & 2019), Global Stealthwatch CSE of the Quarter (2019).",
    "Promoted to Senior grade (2018); attended Talos Champions Residency "
    "(2019); achieved Cisco SDA PoV Certification (2019).",
    "Earned CCSP (2022), AWS Security Specialty (2021), Microsoft AZ-900 "
    "(2021), AWS Solutions Architect Associate (2020), CISSP (2017).",
]
for b in EXP_CISCO_SG:
    B(b)

role("Consulting Systems Engineer — Cyber Threat Defence",
     "Cisco Systems, Reading, UK  |  Jan 2015 – Oct 2016")
for b in [
    "Served as Cyber Threat Defence (CTD) architect for Lancope, NaaS/NaaE, "
    "ISE, and TrustSec opportunities across Cisco UK & Ireland within the "
    "Global Security Sales Organisation (GSSO).",
    "Built labs, delivered demos, created BOMs, and managed Cisco/Lancope "
    "security POCs from scoping through to customer assessment report.",
    "Enabled Cisco SEs and sales teams across multiple UK&I theatres to "
    "confidently articulate the Cisco/Lancope security value proposition, "
    "becoming a trusted technical advisor across regional teams.",
]:
    B(b)

role("Senior Sales Engineer",
     "Entuity, London, UK  |  Sep 2013 – Jan 2015")
for b in [
    "Reported to the Global Technical Director and WW VP Sales, delivering "
    "pre-sales technical and consultative support across EMEA to "
    "enterprises, telecom manufacturers, and service providers.",
    "Scoped solutions, ran product demos and POCs, and delivered "
    "architectural designs that drove network management sales growth across "
    "the EMEA region.",
    "Built and led customer enablement and training programmes that "
    "established Entuity as a credible network management alternative in "
    "EMEA accounts.",
]:
    B(b)

role("Systems Engineer",
     "Riverbed Technology, Slough, UK  |  Jul 2011 – Sep 2013")
for b in [
    "Delivered pre-sales and POC support for Riverbed OPNET (Cascade, "
    "AppResponse Xpert, AppTransaction Xpert, Pilot) across UK enterprise "
    "and government accounts.",
    "Acted as technical leader at seminars, conferences, and customer "
    "engagement events; built strong relationships with leading enterprises, "
    "government agencies, and telecom providers.",
]:
    B(b)

role("Senior Services Architect — CA Service Assurance (EMEA)",
     "Computer Associates (CA Technologies), Slough, UK  |  Jul 2007 – Jul 2011")
for b in [
    "One of only two NetQoS product experts across EMEA following CA's "
    "acquisition of NetQoS.",
    "Delivered implementation, integration, audit, and consulting "
    "engagements across the full CA/NetQoS Service Assurance suite "
    "(ReporterAnalyzer/NPC, SuperAgent, NetVoyant, NetAnalyst, GigaStor, "
    "VoIP Monitor, Anomaly Detector).",
    "Built and delivered internal training for CA sales and services teams "
    "plus external training for customers and partners across EMEA.",
]:
    B(b)

H("EARLIER CAREER (1990 – 2007)")
for b in [
    "Network Designer — Global Crossing, Basingstoke, UK (Jan 2005 – Jul "
    "2007): Designed MPLS and secure DSL networks for enterprise and UK "
    "Government customers; achieved UK SC security clearance.",
    "Product Consultant — Radiant Networks, Little Chesterford, UK (Jan 2001 "
    "– Jan 2005): Pre-sales and product consulting for fixed-wireless mesh "
    "networking.",
    "Systems Engineer — NTL, Winchester, UK (Sep 1998 – Jan 2001).",
    "Principal Network Design Engineer — Racal Telecom Networks, "
    "Basingstoke, UK (Apr 1996 – Sep 1998).",
    "Communications Systems Design Engineer — UK Ministry of Defence, RAF "
    "Signals Engineering Establishment, RAF Henlow, UK (Sep 1992 – Apr 1996).",
    "Graduate Engineer — UK Ministry of Defence, Defence Engineering "
    "Service, Bath, UK (Sep 1990 – Sep 1992).",
]:
    B(b)

# --- Education ---
H("EDUCATION")
for b in [
    "BEng (Hons) Electrical & Electronic Engineering — University of "
    "Brighton (Brighton Polytechnic), United Kingdom (1987 – 1990).",
    "BTEC National Diploma in Technology (Engineering) — Cardiff "
    "Metropolitan University (SGIHE) Llandaff, United Kingdom (1985 – 1987).",
]:
    B(b)

# --- Certifications ---
H("CERTIFICATIONS & PROFESSIONAL DEVELOPMENT")
P("Current:", bold=True)
for b in [
    "Chartered Engineer (CEng), UK Engineering Council, no. 483454.",
    "Member of the Institution of Engineering and Technology (MIET), "
    "no. 24517041.",
    "CISSP — Certified Information Systems Security Professional "
    "(ISC2 no. 589243, 2017).",
    "CCSP — Certified Cloud Security Professional (2022).",
    "GCIH — SANS GIAC Certified Incident Handler (Jul 2024).",
    "Microsoft Azure Fundamentals — AZ-900 (2021).",
    "Cisco Generative AI Green Belt and Blue Belt (2025).",
    "Splunk: Bootcamp / Using Splunk ES / Administering Splunk ES (2025).",
]:
    B(b)

P("In progress (2026):", bold=True)
for b in [
    "Microsoft Certified: Azure AI Engineer Associate (AI-102).",
    "IAPP Artificial Intelligence Governance Professional (AIGP).",
]:
    B(b)

P("Previously held (expired):", bold=True)
for b in [
    "AWS Certified Security – Specialty (2021); AWS Certified Solutions "
    "Architect – Associate (2020).",
    "Cisco: CCIE R&S (written 2006, 2009), CCIP, CCNP, CCDP, CCDA, CCNA "
    "(1999–2018).",
    "Riverbed Certified Solutions Associate / Professional – NPM (2013).",
    "Lancope Stealthwatch SNO / SSO / ICBS (2015).",
]:
    B(b)

# --- Additional ---
H("ADDITIONAL INFORMATION")
for b in [
    "Nationality / Work Authorisation: British citizen; US Lawful Permanent "
    "Resident (Green Card).",
    "Driving Licence: Full clean UK and US (Texas) licences.",
    "Availability: Two weeks notice.",
    "References available on request.",
]:
    B(b)

doc.save(str(OUT))
print(f"Saved: {OUT}  ({OUT.stat().st_size} bytes)")
