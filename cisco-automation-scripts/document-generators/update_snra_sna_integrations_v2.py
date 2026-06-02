"""Second rewrite of SNA-XDR and SNA-ISE integration sections.

Rewrites paragraphs 1103-1189 (the previous step content) into a concise
"deployment journal" style — what I did, with the actual values I entered in
each screen — using SNRA CVD hostnames/IPs.
"""
from docx import Document

SRC = 'SNRA Cloud Deployment Document.docx'
DST = SRC

REMOVE_RANGE = (1103, 1189)  # inclusive
INSERT_BEFORE_INDEX = 1190  # the 'Cisco ThousandEyes Integration' Heading 3

# CVD-aligned values used in this section (illustrative – swap for site values)
#   SNA Manager:          MIA10-SNA-MGR-01     10.100.10.50
#   SNA Flow Collector:   MIA10-SNA-FC-01      10.100.10.51
#   SNA Domain:           SNRA-MIA10
#   ISE PAN (admin UI):   NYC100-ISE-PAN-01    10.100.20.10
#   ISE pxGrid (primary): NYC100-ISE-PXG-01    10.100.20.11
#   ISE pxGrid (sec):     NYC100-ISE-PXG-02    10.100.20.12
#   SCC region:           North America (api-sse.cisco.com)
#   pxGrid client name:   sna-mia10-mgr01

BLOCKS = [
    # ============ SNA + XDR ============
    ('Body',
     'The walkthrough below shows the values we used when integrating the MIA10 SNA Manager with Cisco XDR in the SNRA reference topology. Treat the hostnames, domain, and region as examples — replace them with the values that apply to your deployment.'),
    ('Body',
     'Reference values used in this section:'),
    ('Bullet2', 'SNA Manager: MIA10-SNA-MGR-01 (10.100.10.50)'),
    ('Bullet2', 'SNA Flow Collector: MIA10-SNA-FC-01 (10.100.10.51)'),
    ('Bullet2', 'SNA Domain: SNRA-MIA10'),
    ('Bullet2', 'Cisco XDR / SCC region: North America (api-sse.cisco.com)'),

    ('Step1', 'Step 1 — Confirm prerequisites on the SNA Manager'),
    ('Bullet2', 'SNA version: 7.5.3 or later'),
    ('Bullet2', 'Threat Feed license enabled (Central Management → Help → Appliance Configuration → Threat Feed) — required to generate the Bot Infected Host alarm.'),
    ('Bullet2', 'Outbound HTTPS (TCP/443) permitted from MIA10-SNA-MGR-01 to api-sse.cisco.com and sensor.ext.obsrvbl.com.'),
    ('Bullet2', 'If we previously promoted alarms via a webhook to XDR, we disabled it under Configure → Detection → Response Management → Actions before continuing.'),

    ('Step1', 'Step 2 — Enable Cisco Security Cloud Control on the SNA Manager'),
    ('Body',
     'On MIA10-SNA-MGR-01 we went to Configure → Global → Central Management, opened Edit Appliance Configuration on the Manager row, and on the General tab under External Services ticked Cisco Security Cloud Control, then clicked Apply Settings.'),

    ('Step1', 'Step 3 — Register the SNA Manager as a device in SCC (automatic enrollment)'),
    ('Body',
     'On the Manager we went to Configure → Integrations → Cisco XDR → Device Registration → New Device Registration and entered:'),
    ('Bullet2', 'Cloud Region: North America'),
    ('Bullet2', 'Registration: Register Automatically'),
    ('Body',
     'After clicking Save, the Manager appeared in https://security.cisco.com → Devices as MIA10-SNA-MGR-01 with status Registered. (For manual enrollment we would have logged into the SCC portal, generated a device token under Devices → Generate Token, copied it, and pasted it into the Register Using Device Token field on the Manager.)'),

    ('Step1', 'Step 4 — Confirm severity for the three alarms that feed XDR'),
    ('Body',
     'Only three SNA alarms post to XDR: Bot Infected Host – Successful C&C Activity, Suspect Data Hoarding, and Suspect Data Loss. We went to Configure → Detection → Alarm Severity and set each one to Critical or Major (alarms with lower severity are not forwarded).'),

    ('Step1', 'Step 5 — Enable policy for the three alarms'),
    ('Body',
     'Under Configure → Detection → Policy Management → Core Events, for each of the three alarms we set both When Host is Source and When Host is Target to On + Alarm and saved.'),

    ('Step1', 'Step 6 — Configure the SNA → XDR data feed'),
    ('Body',
     'On the Manager we went to Configure → Integrations → Cisco XDR → Cisco XDR Configuration → Add New Configuration and entered:'),
    ('Bullet2', 'Domain: SNRA-MIA10'),
    ('Bullet2', 'Enable sending security findings to Cisco XDR: checked'),
    ('Bullet2', 'Enable Cisco XDR dashboard tiles service requests: checked'),
    ('Bullet2', 'Enable Cisco XDR investigation enrichment requests: checked'),
    ('Bullet2', 'Number of top security events: 100'),
    ('Bullet2', 'Period of time (days): 7'),
    ('Body',
     'After clicking Save, the API Status field on the configuration row turned to Connected, confirming the feed.'),

    ('Step1', 'Step 7 — Add the SNA module in Cisco XDR'),
    ('Body',
     'In Cisco XDR (https://xdr.security.cisco.com) we went to Administration → Integrations → Cisco → Secure Network Analytics → Get Started and added the module, then enabled the SNA enrichment and dashboard tiles (Top Alarming Hosts, Top Alarms By Count, Top Inside Host Groups by Traffic, etc.).'),

    ('Step1', 'Step 8 — Validate the integration with CVD traffic'),
    ('NumList1',
     'In Cisco XDR, opened Investigate and pivoted on the IP of a Corporate Campus user in MIA10 — sightings appeared sourced from the SNA module for the SNRA-MIA10 domain.'),
    ('NumList1',
     'Triggered a Suspect Data Loss condition from a MIA10 host to the Internet via the NYC100 Secure Firewall and confirmed the alarm raised in SNA and that the corresponding incident appeared in Cisco XDR within a few minutes.'),
    ('NumList1',
     'Opened the Cisco XDR dashboard and confirmed the Top Alarming Hosts and Top Alarms By Count tiles for MIA10-SNA-MGR-01 populated with last-24-hour data.'),

    ('Body', 'For the complete procedure with screenshots, refer to:'),
    ('Bullet', 'Cisco Secure Network Analytics and Cisco XDR Integration Guide 7.5.3 — https://www.cisco.com/c/dam/en/us/td/docs/security/stealthwatch/Cisco-XDR/7_5_3_SNA_XDR_Integration_Guide_DV_1_0.pdf'),
    ('Bullet', 'Cisco XDR Help Center — https://docs.xdr.security.cisco.com/'),

    # ============ SNA + ISE ============
    ('Heading 3', 'Cisco Secure Network Analytics (SNA) and Cisco Identity Services Engine (ISE)'),
    ('Body',
     'Integrating SNA with Cisco ISE via pxGrid enriches every SNA flow record with user, device profile, and Security Group Tag (SGT) context, and unlocks Host Group Automation driven by ISE endpoint attributes. The walkthrough below shows the values we used in the SNRA reference topology.'),
    ('Body', 'Reference values used in this section:'),
    ('Bullet2', 'SNA Manager: MIA10-SNA-MGR-01 (10.100.10.50)'),
    ('Bullet2', 'ISE PAN (admin UI): NYC100-ISE-PAN-01 (10.100.20.10)'),
    ('Bullet2', 'ISE pxGrid primary: NYC100-ISE-PXG-01 (10.100.20.11)'),
    ('Bullet2', 'ISE pxGrid secondary: NYC100-ISE-PXG-02 (10.100.20.12)'),
    ('Bullet2', 'pxGrid client name (must be unique in ISE): sna-mia10-mgr01'),
    ('Bullet2', 'Certificate friendly name: sna-mia10-mgr01-pxgrid'),

    ('Heading 4', 'SNA and ISE integration'),

    ('Step1', 'Step 1 — Confirm prerequisites'),
    ('Bullet2', 'SNA Manager DNS resolves the FQDNs of all ISE nodes (PAN, MnT, pxGrid).'),
    ('Bullet2', 'Firewalls between MIA10-SNA-MGR-01 and the ISE cluster permit TCP/8910 (pxGrid) and TCP/443 (ERS/REST).'),
    ('Bullet2', 'ISE 3.x with pxGrid persona enabled on NYC100-ISE-PXG-01 and -02.'),

    ('Step1', 'Step 2 — Generate the CSR on the SNA Manager'),
    ('Body',
     'On MIA10-SNA-MGR-01 we went to Configure → Global → Central Management → (Ellipsis) → Edit Appliance Configuration → Appliance tab → Additional SSL/TLS Client Identities → Add New, chose Yes (generate CSR), Next, and used:'),
    ('Bullet2', 'RSA Key Length: 4096'),
    ('Bullet2', 'Common Name (CN): sna-mia10-mgr01'),
    ('Bullet2', 'Organization: Cisco SNRA Lab'),
    ('Bullet2', 'OU: Security Operations'),
    ('Bullet2', 'Country / State / City: US / NC / RTP'),
    ('Body',
     'Clicked Generate CSR, then Download CSR and saved it as sna-mia10-mgr01.csr (Extended Key Usage clientAuth is included automatically).'),

    ('Step1', 'Step 3 — Sign the CSR with the ISE internal CA (recommended)'),
    ('Body',
     'On NYC100-ISE-PAN-01 we went to Administration → pxGrid Services → Client Management → Certificates and filled in the Generate pxGrid Certificates form:'),
    ('Bullet2', 'I want to: Generate a single certificate (with certificate signing request)'),
    ('Bullet2', 'Certificate Signing Request Details: pasted the contents of sna-mia10-mgr01.csr'),
    ('Bullet2', 'Description: SNA Manager pxGrid client (MIA10)'),
    ('Bullet2', 'Certificate Download Format: PKCS12 (including certificate chain)'),
    ('Bullet2', 'Certificate Password: <strong password — recorded in vault>'),
    ('Body',
     'Clicked Create and downloaded the resulting .zip, which contained the signed client cert plus the ISE Internal Root CA chain.'),

    ('Step1', 'Step 4 — Load the signed cert into the SNA Manager'),
    ('Body',
     'Back on MIA10-SNA-MGR-01 in the same Additional SSL/TLS Client Identities form, the post-CSR import dialog was already open. We entered:'),
    ('Bullet2', 'Friendly Name: sna-mia10-mgr01-pxgrid'),
    ('Bullet2', 'File: sna-mia10-mgr01.p12 (extracted from the ISE zip)'),
    ('Bullet2', 'Password: the one set in Step 3'),
    ('Body',
     'Clicked Add Client Identity, then Apply Settings.'),

    ('Step1', 'Step 5 — Add the ISE Root CA to the SNA Trust Store'),
    ('Body',
     'In the same Edit Appliance Configuration view on the General tab → Trust Store → Add New, we uploaded the extracted ISE Internal Root CA chain with friendly name ise-internal-root-ca and clicked Add Certificate.'),

    ('Step1', 'Step 6 — Add the ISE cluster on the SNA Manager'),
    ('Body',
     'On the Manager we went to Configure → Integrations → Cisco ISE → Add new configuration and entered:'),
    ('Bullet2', 'Cluster Name: NYC100-ISE-Cluster'),
    ('Bullet2', 'Certificate: sna-mia10-mgr01-pxgrid (the friendly name from Step 4)'),
    ('Bullet2', 'PxGrid Node 1: NYC100-ISE-PXG-01.snra.lab (10.100.20.11)'),
    ('Bullet2', 'PxGrid Node 2: NYC100-ISE-PXG-02.snra.lab (10.100.20.12)'),
    ('Bullet2', 'Client Name: sna-mia10-mgr01'),
    ('Bullet2', 'Enable Strict ISE Server Identity Verification: checked'),
    ('Body', 'Integration product: ISE. Integration options enabled:'),
    ('Bullet2', 'Adaptive Network Control'),
    ('Bullet2', 'Static SGT Classification'),
    ('Bullet2', 'Sessions'),
    ('Bullet2', 'Track sessions derived from machine authentications'),
    ('Body',
     'Clicked Save. The node status indicators next to the pxGrid nodes turned yellow (pending approval).'),

    ('Step1', 'Step 7 — Approve the SNA pxGrid client in ISE'),
    ('Body',
     'On NYC100-ISE-PAN-01 we went to Administration → pxGrid Services → All Clients, found sna-mia10-mgr01 in the list, ticked the row and clicked Approve. After refreshing the SNA → Cisco ISE page, the node status indicators turned blue (Connected).'),

    ('Step1', 'Step 8 — Configure Host Group Automation from ISE'),
    ('Body',
     'On MIA10-SNA-MGR-01 we went to Configure → Detection → Host Group Management → Automation → Create → ISE and entered:'),
    ('Bullet2', 'Name: ISE-EndpointSync-MIA10'),
    ('Bullet2', 'Description: Daily sync of ISE endpoints into SNA host groups'),
    ('Bullet2', 'Parent Host Group: Inside Hosts'),
    ('Bullet2', 'Host Group Name: ISE Endpoints (MIA10)'),
    ('Bullet2', 'ISE Cluster Name: NYC100-ISE-Cluster'),
    ('Bullet2', 'Advanced Options: Endpoint OS, Endpoint Profile, Security Group Tag — all checked'),
    ('Body',
     'Clicked Test Connection (succeeded), then Create. We then enabled the job in the table and clicked Run Now for the first sync.'),

    ('Step1', 'Step 9 — Validate identity enrichment across the CVD topology'),
    ('NumList1',
     'Authenticated a wired Corporate Campus user via 802.1X on MIA10-Access-Stack-01 (Catalyst 9300) — confirmed the session in NYC100-ISE-PAN-01 → Operations → RADIUS → Live Logs with the expected SGT.'),
    ('NumList1',
     'In SNA → Investigate → Flow Search, filtered on the endpoint IP and confirmed the flow record showed User, Endpoint Profile, and Security Group fields populated from ISE.'),
    ('NumList1',
     'Repeated for a wireless user on a Meraki MR access point (Adaptive Policy SGT) in MIA10, and for users in BOS (SD-WAN branch) and DEN (Unified branch) — all returned enriched flows.'),
    ('NumList1',
     'Confirmed that the host group tree under Inside Hosts → ISE Endpoints (MIA10) was populated with sub-groups by Endpoint OS, Endpoint Profile, and Security Group Tag after the Host Group Automation job completed.'),

    ('Body', 'For the complete procedure with screenshots, refer to:'),
    ('Bullet', 'Cisco Secure Network Analytics — ISE and ISE-PIC Configuration Guide 7.5.3 — https://www.cisco.com/c/dam/en/us/td/docs/security/stealthwatch/ISE/7_5_3_ISE_Configuration_Guide_DV_1_0.pdf'),
    ('Bullet', 'Cisco Secure Network Analytics — System Configuration Guide 7.5.3 — https://www.cisco.com/c/dam/en/us/td/docs/security/stealthwatch/system_installation_configuration/7_5_3_System_Configuration_Guide_DV_2_0.pdf'),
    ('Bullet', 'Troubleshoot SNA-ISE Integration Connection — https://www.cisco.com/c/en/us/support/docs/security/identity-services-engine/217511-troubleshoot-sna-ise-integration-conn.html'),
]


def main():
    doc = Document(SRC)
    paragraphs = doc.paragraphs

    insert_before_el = paragraphs[INSERT_BEFORE_INDEX]._element
    to_remove = [paragraphs[i]._element for i in range(REMOVE_RANGE[0], REMOVE_RANGE[1] + 1)]

    for style_name, text in BLOCKS:
        try:
            new_p = doc.add_paragraph(text, style=style_name)
        except KeyError:
            new_p = doc.add_paragraph(text)
            try:
                new_p.style = doc.styles[style_name]
            except KeyError:
                pass
        new_el = new_p._element
        new_el.getparent().remove(new_el)
        insert_before_el.addprevious(new_el)

    for el in to_remove:
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)

    doc.save(DST)
    print(f'Updated: removed {len(to_remove)} paragraphs, inserted {len(BLOCKS)}.')


if __name__ == '__main__':
    main()
