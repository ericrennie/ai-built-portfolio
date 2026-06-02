"""Generate a Word document summarizing the SNRA Cloud Deployment Document."""
from docx import Document
from docx.shared import Pt

doc = Document()

doc.add_heading('SNRA Cloud Deployment Document — Executive Summary', level=0)

doc.add_heading('Executive Summary', level=1)
doc.add_paragraph(
    "The document is the Secure Network Reference Architecture (SNRA) Cloud Deployment Guide — "
    "a Cisco validated deployment guide for Cloud-Managed Secure Networking. Its purpose is to "
    "give network architects and implementation engineers a single, repeatable, step-by-step "
    "blueprint for deploying a modern, cloud-managed campus network using the Cisco Meraki "
    "Dashboard as the control plane and Cisco Cloud Fabric as the underlying foundation."
)
doc.add_paragraph(
    "It aligns to Cisco's SNRA 5-layer model (Secure Network Infrastructure, Scalable Fabric "
    "Segmentation, Zero Trust Access & Common Policy, Unified Management & Agentic Operations, "
    "Extended Ecosystem) and walks the reader through five deployment steps:"
)
steps = [
    "Step 1 — Deploy routed underlay (Layer 3 conversion, OSPF, RPVST+).",
    "Step 2 — Deploy overlay fabric networks (VXLAN, MP-BGP EVPN; reference designs for Cloud Campus MIA10, SD-WAN Branch BOS, Unified Branch DEN).",
    "Step 3 — Enable segmentation and policy (VRF macro-segmentation; campus↔branch, internet, and DC firewall policies).",
    "Step 4 — Integrate security services (ISE, SNA + XDR, ThousandEyes, policy extension across domains).",
    "Step 5 — Validate deployment end-to-end.",
]
for s in steps:
    doc.add_paragraph(s, style='List Number')

doc.add_paragraph(
    "It also covers reference IP/VLAN/DHCP, BGP/OSPF parameters, Day-2 operations, design "
    "variations, scaling considerations, and a bill of materials. The overall ask of the reader "
    "is to follow the guide to stand up a medium-scale, policy-driven, cloud-managed campus "
    "fabric with integrated security and assurance."
)

doc.add_heading('Action Items — Cisco Secure Network Analytics (SNA) and Extended Detection and Response (XDR)', level=1)
doc.add_paragraph(
    "This section sits inside Step 4: Integrate security services. It first explains the value: "
    "SNA delivers deep network telemetry and behavioral detection (including encrypted traffic "
    "analytics without decryption), while XDR is a cloud-native platform that correlates "
    "telemetry across network, endpoint, firewall, email, identity, DNS, and cloud applications, "
    "enriched by Talos threat intelligence and AI-driven prioritization. Together they provide "
    "end-to-end detection, investigation, and response."
)

doc.add_heading('High-Level Integrations Required', level=2)
for item in [
    "Integrate Cisco SNA with the Meraki dashboard.",
    "Integrate Cisco SNA with the SD-WAN dashboard.",
    "Integrate Cisco SNA with the SCC (Security Cloud Control) dashboard.",
    "Integrate Cisco SNA with Cisco XDR (detailed steps below).",
]:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('SNA-to-XDR Integration Procedure', level=2)
xdr_steps = [
    "Browse to https://security.cisco.com and log in to Security Cloud Control (SCC).",
    "Navigate to Platform services → Identity Intelligence → Integrations, then click Add Integration.",
    "Scroll to the API clients tile → Add API Client → enter a name → Save and generate credentials.",
    "Click Copy all to capture the API credentials to a secure location (they cannot be retrieved later), then click Finish.",
    "In the SNA Manager, go to Configure → Integrations → Cisco XDR → Device Registration → New Device Registration. Select the appropriate region and choose automatic enrollment (preferred) or manual.",
    "If using manual enrollment: log in to the Security Services Exchange (SSX) at https://admin.sse.itd.cisco.com.",
    "In SSX, click Cloud Services and enable both Cisco XDR and Eventing. Optionally use the gear icon to tune Talos data sharing or filter intrusion events.",
    "In SSX, click the Devices tab → + icon to add a device. Specify the device count and token expiration interval; copy the generated token.",
    "Paste the token into the SNA Manager Device Registration screen to complete manual registration.",
    "In SNA, go to Configure → Integrations → Cisco XDR → Cisco XDR Configuration → Add New Configuration.",
]
for s in xdr_steps:
    doc.add_paragraph(s, style='List Number')

doc.add_heading('Telemetry Exports to Define', level=2)
doc.add_paragraph('Cisco Switching export from Campus & Branch sites:', style='List Bullet')
for site in ['MIA10', 'BOS', 'DEN']:
    doc.add_paragraph(site, style='List Bullet 2')
doc.add_paragraph('Cisco Routing export from Branch & Hub sites:', style='List Bullet')
for site in ['NYC100', 'NNJ200', 'BOS', 'DEN']:
    doc.add_paragraph(site, style='List Bullet 2')
doc.add_paragraph('Cisco Firewall export from DC/Hub sites:', style='List Bullet')
doc.add_paragraph('NYC100', style='List Bullet 2')

doc.add_heading('Validation Flows to Demonstrate', level=2)
for flow in [
    "Campus (MIA10) → Branch (BOS) flows.",
    "Branch (BOS) → Internet / Secure Access (NYC100) flows.",
    "Campus (MIA10) → DC / Firewall (NYC100) flows.",
]:
    doc.add_paragraph(flow, style='List Bullet')

doc.add_heading('Net Effect', level=2)
doc.add_paragraph(
    "SNA collects NetFlow/IPFIX telemetry from all campus, branch, hub, and firewall sites and "
    "is registered to Cisco XDR via SCC. Its detections feed XDR's cross-domain correlation "
    "(endpoint, email, identity, DNS, and cloud), enabling unified, evidence-backed incident "
    "response across the SNRA-deployed environment."
)

out = 'SNRA_Executive_Summary.docx'
doc.save(out)
print(f'Wrote {out}')
