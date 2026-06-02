"""Rewrite the 'SNA and XDR integration' section and add a new
'SNA and ISE integration' section in SNRA Cloud Deployment Document.docx.

- Replaces draft content currently at paragraphs ~1103-1178 with concise,
  CVD-specific deployment steps.
- Adds a new Heading 3 + Heading 4 for SNA <-> Cisco ISE integration.
- Preserves existing Heading 3, Heading 4, intro Body paragraphs (1095-1102).
"""
from copy import deepcopy
from docx import Document
from docx.oxml.ns import qn

SRC = 'SNRA Cloud Deployment Document.docx'
DST = 'SNRA Cloud Deployment Document.docx'  # in-place; back up before run

# Range of paragraphs to remove (inclusive, 0-based indices in current doc)
REMOVE_RANGE = (1103, 1178)
# Insert new content immediately before this paragraph (the empty Body before
# Heading 3 'Cisco ThousandEyes Integration').
INSERT_BEFORE_INDEX = 1179

# (style_name, text). None = blank paragraph using Normal style.
NEW_BLOCKS = [
    # ----- SNA <-> XDR integration: deployment steps -----
    ('Step1', 'Step 1 – Generate API client credentials in Security Cloud Control (SCC)'),
    ('Normal', 'Browse to https://security.cisco.com and log in to the Security Cloud Control (SCC) tenant that hosts Cisco XDR for the SNRA deployment.'),
    ('Normal', 'Navigate to Platform services → Identity Intelligence → Integrations.'),
    ('Normal', 'Click Add Integration in the upper right corner, scroll to the API clients tile, and click Add API Client.'),
    ('Normal', 'Name the client SNRA-MIA10-SNA-XDR and click Save and generate credentials.'),
    ('Normal', 'Click Copy all to capture the client ID and secret, then click Finish. Store the credentials securely – they will not be shown again.'),

    ('Step1', 'Step 2 – Register the SNA Manager with Cisco XDR'),
    ('Normal', 'Log in to the SNA Manager for the MIA10 cluster (MIA10-SNA-Manager) and navigate to Configure → Integrations → Cisco XDR.'),
    ('Normal', 'Under Device Registration, click New Device Registration, choose the XDR region that matches the SCC tenant, and select Automatic enrollment so the SNA cluster registers itself to SCC.'),
    ('Note_Indent', 'Note: For manual enrollment, generate a token at https://admin.sse.itd.cisco.com (Security Services Exchange) under Devices → "+" and paste it into the SNA Device Registration screen.'),

    ('Step1', 'Step 3 – Enable XDR cloud services for the SNA cluster'),
    ('Normal', 'In the Security Services Exchange (SSX) portal, click Cloud Services and enable Cisco XDR and Eventing for the registered MIA10-SNA-Manager.'),
    ('Normal', 'Optionally, click the gear icon to adjust Talos data sharing or to filter intrusion event categories before they are forwarded to XDR.'),

    ('Step1', 'Step 4 – Add the SNA Manager as a device in Cisco XDR'),
    ('Normal', 'In SSX, click the Devices tab and click + in the upper right to add a device.'),
    ('Normal', 'Enter device name MIA10-SNA-Cluster, set the number of devices and the token expiration interval, and copy the generated token.'),
    ('Normal', 'Paste the token into the Device Registration screen on the SNA Manager and confirm the device shows status Connected in SSX.'),

    ('Step1', 'Step 5 – Map CVD telemetry sources to the SNA cluster'),
    ('Body', 'Configure the SNA Flow Collectors in MIA10 to ingest NetFlow/IPFIX and security telemetry from every site in the SNRA reference topology. This ensures Cisco XDR receives correlated flow context across campus, branch, WAN-Edge, and firewall.'),
    ('Bullet2', 'Switching telemetry (NetFlow v9 / IPFIX, full flow):'),
    ('Bullet3', 'MIA10 (Cloud Campus) – Border-Spine-01/02, Leaf-01/02/03, Access-Stack-01/02/03/04 export NetFlow to MIA10-FC-01 (Flow Collector).'),
    ('Bullet3', 'BOS (SD-WAN Branch) – Meraki MS access switches export NetFlow via the Meraki Dashboard collector configuration to MIA10-FC-01.'),
    ('Bullet3', 'DEN (Unified Branch) – Catalyst 9300 access switches export NetFlow to MIA10-FC-01.'),
    ('Bullet2', 'Routing / WAN-Edge telemetry:'),
    ('Bullet3', 'NYC100 and NNJ200 (DC / Hub) – Catalyst 8000V cEdges export NetFlow on transport-side VRFs to MIA10-FC-01.'),
    ('Bullet3', 'BOS and DEN branch WAN-Edges export NetFlow on the service VPN.'),
    ('Bullet2', 'Firewall telemetry:'),
    ('Bullet3', 'NYC100 – Cisco Secure Firewall forwards Firewall Logs (eStreamer / SAL OnPrem ingest) to MIA10-FC-01 for Network Detections.'),

    ('Step1', 'Step 6 – Configure XDR posting from SNA'),
    ('Normal', 'On the SNA Manager, navigate to Configure → Integrations → Cisco XDR. Under Cisco XDR Configuration, click Add New Configuration.'),
    ('Normal', 'Confirm the destination region matches the SCC tenant created in Step 1, then enable alert posting so SNA alarms and Detection Pack findings are forwarded to XDR for correlation.'),

    ('Step1', 'Step 7 – Validate end-to-end visibility in Cisco XDR'),
    ('NumList1', 'Generate east-west traffic from a MIA10 campus user (e.g. Corporate Campus Users SGT) to a BOS branch user, and confirm the flow appears in the SNA Flow Search.'),
    ('NumList1', 'Generate north-south traffic from BOS to the Internet via Cisco Secure Access through NYC100 and confirm it is visible in SNA and posted to XDR.'),
    ('NumList1', 'Generate campus-to-DC traffic from MIA10 to the NYC100 application firewall and confirm correlated firewall + flow context in XDR.'),
    ('NumList1', 'In Cisco XDR, open Investigate → Incidents and confirm SNA-sourced observations and Detection Pack findings appear with the correct site, SGT, and flow attribution.'),

    ('Body', 'For more information on integrating Cisco SNA and Cisco XDR:'),
    ('Bullet', 'Cisco Secure Network Analytics – Cisco XDR Integration Guide: https://www.cisco.com/c/en/us/support/security/stealthwatch/products-installation-and-configuration-guides-list.html'),
    ('Bullet', 'Cisco XDR – Integrations & Onboarding: https://docs.xdr.security.cisco.com/'),
    ('Bullet', 'Cisco Security Cloud Control (SCC) documentation: https://docs.security.cisco.com/'),

    # ----- New Section: SNA + ISE -----
    ('Heading 3', 'Cisco Secure Network Analytics (SNA) and Cisco Identity Services Engine (ISE)'),
    ('Body', 'The Cisco SNA + Cisco ISE integration enriches every flow record with user, device, posture, and Security Group Tag (SGT) context learned through ISE pxGrid. In the SNRA cloud-fabric reference, this enables operators to investigate east-west and north-south flows by identity and SGT across MIA10 (campus), BOS (SD-WAN branch), and DEN (Unified branch), and to drive Host Group Automation in SNA from ISE attributes.'),

    ('Heading 4', 'SNA and ISE integration'),

    ('Step1', 'Step 1 – Prepare the ISE policy node for pxGrid'),
    ('Normal', 'Log in to the ISE Admin UI (PAN) used for the SNRA deployment.'),
    ('Normal', 'Navigate to Administration → System → Deployment, select the ISE PSN that will publish pxGrid topics, and confirm the pxGrid persona is enabled.'),
    ('Normal', 'Navigate to Administration → pxGrid Services → Settings and enable Auto-approve new certificate-based accounts during onboarding (disable after SNA is approved).'),
    ('Normal', 'Navigate to Administration → System → Settings → ERS Settings and enable ERS for Read/Write so SNA can query SGT and Endpoint group definitions.'),

    ('Step1', 'Step 2 – Generate the SNA pxGrid client certificate in ISE'),
    ('Normal', 'Navigate to Administration → pxGrid Services → Client Management → Certificates.'),
    ('Normal', 'Choose I want to → Generate a single certificate (without a certificate signing request). Common Name: MIA10-SNA-Manager. Description: SNA Manager pxGrid client.'),
    ('Normal', 'Certificate Download Format: PEM (cert) and PKCS8 PEM (key). Set a strong certificate password and click Create.'),
    ('Normal', 'Download the .zip and extract the SNA client cert, the private key, and the ISE pxGrid Root CA / Sub-CA certificates.'),

    ('Step1', 'Step 3 – Upload the pxGrid certificates into the SNA Manager Trust Store'),
    ('Normal', 'On the MIA10-SNA-Manager, navigate to Central Management → Inventory → Manager → Actions → Edit Appliance Configuration → General.'),
    ('Normal', 'Under Trust Store, upload the ISE pxGrid Root CA and Sub-CA certificates extracted in Step 2.'),
    ('Normal', 'Under Identity → Additional SSL/TLS Client Identities, upload the SNA client certificate and private key, entering the password set in Step 2.'),
    ('Normal', 'Apply the configuration and wait for the appliance services to redeploy.'),

    ('Step1', 'Step 4 – Configure the ISE integration in SNA'),
    ('Normal', 'On the SNA Manager, navigate to Configure → Integrations → Cisco ISE and click Add New Configuration.'),
    ('Normal', 'Provide the following CVD-specific values:'),
    ('Bullet2', 'Cluster name: MIA10-ISE-Cluster'),
    ('Bullet2', 'Certificate: select the SNA client identity uploaded in Step 3'),
    ('Bullet2', 'PxGrid node 1: FQDN of the primary ISE pxGrid PSN (and pxGrid node 2 for the secondary)'),
    ('Bullet2', 'MNT node: FQDN of the ISE Monitoring (MnT) node — required for RADIUS session enrichment'),
    ('Bullet2', 'Cisco ISE Client name: MIA10-SNA-Manager (must match the pxGrid client created in ISE)'),
    ('Normal', 'Enable the following pxGrid services on the integration:'),
    ('Bullet2', 'Adaptive Network Control (ANC) — for SNA-driven quarantine / un-quarantine actions'),
    ('Bullet2', 'Static SGT Classifications'),
    ('Bullet2', 'Session Directory — user / device enrichment of flow records'),
    ('Bullet2', 'TrustSec / SXP — to learn IP-to-SGT bindings from the fabric'),
    ('Normal', 'Click Save. The SNA Manager initiates a TLS pxGrid session to the configured ISE PSN(s).'),

    ('Step1', 'Step 5 – Approve the SNA pxGrid client in ISE'),
    ('Normal', 'In ISE, navigate to Administration → pxGrid Services → Client Management → Clients.'),
    ('Normal', 'Locate the MIA10-SNA-Manager pxGrid client and click Approve (if auto-approve was disabled in Step 1).'),
    ('Normal', 'Confirm that the SNA client subscribes to the TrustSecMetaData, SessionDirectory, and EndpointProfileMetaData topics.'),

    ('Step1', 'Step 6 – Validate identity enrichment across the CVD topology'),
    ('NumList1', 'Authenticate a wired user via 802.1X on MIA10-Access-Stack-01 (Catalyst 9300) and confirm the session appears in ISE Live Logs with an assigned SGT.'),
    ('NumList1', 'In SNA, open Investigate → Flow Search, filter by the test endpoint IP, and confirm the flow record displays User, Device, and SGT fields populated from ISE.'),
    ('NumList1', 'Authenticate a wireless user on a Meraki MR access point in MIA10 (Adaptive Policy environment) and repeat the validation.'),
    ('NumList1', 'Repeat for BOS (SD-WAN branch with C9300 access) and DEN (Unified branch with C9300 access) to confirm pxGrid enrichment across all sites.'),
    ('NumList1', 'In SNA, navigate to Configure → Host Group Management and verify that ISE-derived host groups (by SGT, Endpoint Profile, and AD Group) are populated via Host Group Automation.'),

    ('Body', 'For more information on integrating Cisco SNA and Cisco ISE:'),
    ('Bullet', 'Cisco Secure Network Analytics – ISE and ISE-PIC Configuration Guide: https://www.cisco.com/c/en/us/support/security/stealthwatch/products-installation-and-configuration-guides-list.html'),
    ('Bullet', 'Cisco Identity Services Engine – pxGrid Configuration Guide: https://www.cisco.com/c/en/us/td/docs/security/ise/'),
    ('Bullet', 'Cisco SNA – Host Group Automation with ISE: https://www.cisco.com/c/en/us/support/security/stealthwatch/series.html'),
]


def main():
    doc = Document(SRC)

    paragraphs = doc.paragraphs

    # 1) Capture references BEFORE any structural changes
    insert_before_p = paragraphs[INSERT_BEFORE_INDEX]
    insert_before_el = insert_before_p._element

    to_remove = [paragraphs[i]._element for i in range(REMOVE_RANGE[0], REMOVE_RANGE[1] + 1)]

    # 2) Add new paragraphs at the end of the document, then move them in front of insert_before_el
    for style_name, text in NEW_BLOCKS:
        try:
            new_p = doc.add_paragraph(text, style=style_name)
        except KeyError:
            # Fallback if style is missing for some reason
            new_p = doc.add_paragraph(text)
            try:
                new_p.style = doc.styles[style_name]
            except KeyError:
                pass
        # Move new paragraph to immediately before the anchor
        new_el = new_p._element
        new_el.getparent().remove(new_el)
        insert_before_el.addprevious(new_el)

    # 3) Remove the original draft paragraphs
    for el in to_remove:
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)

    doc.save(DST)
    print(f'Updated {DST}: removed {len(to_remove)} paragraphs, inserted {len(NEW_BLOCKS)}.')


if __name__ == '__main__':
    main()
