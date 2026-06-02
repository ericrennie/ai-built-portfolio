"""Generate the 'Cisco Live Protect Explainer' Word document.

Captures the two Q&A sections:
  1. What Live Protect is and what a 'shield' is.
  2. Implementation detail: Tetragon / eBPF, kernel vs OS, control vs data plane.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT = "Cisco_Live_Protect_Explainer.docx"

CISCO_BLUE = RGBColor(0x00, 0x51, 0x9F)
BODY_FONT = "Calibri"
MONO_FONT = "Consolas"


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


def add_note(doc: Document, text: str, label: str = "Note") -> None:
    p = doc.add_paragraph()
    run = p.add_run(f"{label}: ")
    run.bold = True
    run.font.color.rgb = CISCO_BLUE
    p.add_run(text).italic = True


def add_table(doc: Document, header: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = h
        for run in hdr[i].paragraphs[0].runs:
            run.bold = True
    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val


def build() -> None:
    doc = Document()
    set_base_style(doc)

    # ----- Title -----
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Cisco Live Protect — Explainer")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = CISCO_BLUE

    sub = doc.add_paragraph()
    sub_run = sub.add_run(
        "How Live Protect works, what a 'shield' is, and what it actually protects "
        "(kernel vs OS, control plane vs data plane)"
    )
    sub_run.italic = True
    sub_run.font.size = Pt(11)
    sub_run.font.color.rgb = CISCO_BLUE

    add_note(
        doc,
        "Cisco has not fully documented every internal of Live Protect publicly. Parts of "
        "this explainer are reasoned from the architectures Cisco has described (Hypershield, "
        "the Isovalent / Tetragon acquisition, and the IOS-XE / NX-OS / IOS-XR security "
        "frameworks) rather than from a single definitive datasheet. Treat the "
        "platform-by-platform implementation detail as informed analysis, not Cisco's "
        "authoritative wording.",
        label="Caveat",
    )

    # ========== Part 1 ==========
    add_heading(doc, "1. What Live Protect is", level=1)
    add_paragraph(
        doc,
        "Live Protect is Cisco's 'virtual patching' capability for network infrastructure "
        "(Catalyst switches, Nexus, IOS-XR, ASR, Catalyst 8000V, plus Hypershield-managed "
        "Linux endpoints). When a CVE lands against an IOS-XE / NX-OS / IOS-XR feature, "
        "the normal response is to qualify a new image, schedule a maintenance window and "
        "upgrade — weeks to months. Live Protect closes the window between disclosure and "
        "upgrade by pushing a runtime mitigation to the device itself, with no code upgrade "
        "and (usually) no reload. Think of it as a Cisco-signed, in-the-data-plane 'WAF for "
        "network devices' that knows about specific CVEs.",
    )

    add_heading(doc, "What a 'shield' is", level=2)
    add_paragraph(
        doc,
        "A shield is one signed mitigation package that targets one specific vulnerability "
        "(one CVE, or a small family of related CVEs). Each shield contains:"
    )
    add_bullets(doc, [
        "Trigger logic — a packet / protocol-state signature that recognises the exploit "
        "attempt (e.g. the malformed IS-IS PDU for CVE-2025-20241, or the crafted packet "
        "for the IOS-XR DoS).",
        "Action — what to do when it matches. Two modes:  Monitor (log/telemetry only — "
        "use for soak-testing) and Protect (drop / rate-limit / reset so the vulnerable "
        "code path is never reached).",
        "Scope — which platform families / software trains / features the shield applies "
        "to (Nexus 3000/9000, Catalyst, OmniSwitch 6450 S, DOCSIS modem, etc.).",
        "Cisco signature — the device only accepts shields signed by Cisco PSIRT, so an "
        "attacker can't push a fake one.",
        "Lifecycle metadata — advisory level (Critical / High / Medium / Low), CVSS, "
        "publication date, end-of-support date. When you upgrade past the fixed release, "
        "the shield is auto-retired.",
    ])
    add_paragraph(
        doc,
        "A shield is NOT an IPS signature in a separate appliance. It runs inside the "
        "device that has the bug, right in front of the vulnerable feature.",
    )

    add_heading(doc, "The four-step workflow (matches the Live Protect UI)", level=2)
    add_bullets(doc, [
        "1. Identify Affected Assets — Catalyst Center / the Live Protect service "
        "correlates new PSIRT CVEs against your inventory (image, features enabled, "
        "modules present) and tells you which devices actually need protection. The "
        "'devices with vulnerable CVEs' tile is that correlation, not just 'running "
        "version X'.",
        "2. Deploy Vulnerability Shields — for each applicable CVE choose Monitor or "
        "Protect and push the shield in bulk. Deployment is hot — no reload — and is "
        "tracked per device. Critical / High / Medium / Low buckets show coverage depth.",
        "3. Monitor Shield Activity — deployed shields report hit counts and outcomes "
        "back to Catalyst Center. 'Undeployed critical shields' highlights gaps. On a "
        "deployed shield you also see whether the exploit was attempted, from where, "
        "and against which interface.",
        "4. Patch and Auto-retire Shields — shields are explicitly bridging mitigations, "
        "not replacements for the fix. When the device is finally upgraded past the "
        "fixed release, Live Protect removes the shield automatically. The 'end of "
        "support in 90 days' panel is the reminder to schedule that patching window.",
    ])

    add_heading(doc, "Where it sits in the bigger picture", level=2)
    add_bullets(doc, [
        "Source of truth for CVEs: Cisco PSIRT — publishes both the advisory and the "
        "matching shield(s).",
        "Brain / UI: Catalyst Center (and/or Cisco XDR threat-intel surfaces) is where "
        "you pick Monitor/Protect, push, and monitor.",
        "Enforcement point: the network device itself — the shield is loaded into the "
        "device's data plane, so the mitigation is at line rate and works even for "
        "traffic that never leaves that hop.",
        "Difference vs. an IPS: an IPS only catches what flows past it. A Live Protect "
        "shield runs on every shielded device, so east-west / control-plane / "
        "management-plane exploits (IS-IS, BGP, SSH, NETCONF, sandbox escapes) are "
        "covered without re-architecting the network.",
    ])

    add_heading(doc, "Quick mental model", level=2)
    add_bullets(doc, [
        "CVE = the disease.",
        "New image = the cure (takes time to roll out).",
        "Shield = the temporary vaccine — small, targeted, signed, reversible, "
        "hot-installed, and auto-removed once the cure is applied.",
    ])
    add_paragraph(
        doc,
        "Live Protect's value is letting security and network ops act on day-0 / day-1 "
        "disclosures without waiting on the change-management cycle for a full software "
        "upgrade.",
    )

    # ========== Part 2 ==========
    add_heading(doc, "2. Implementation detail — Tetragon, kernel/OS, control vs data plane", level=1)

    add_heading(doc, "Is the shield deployed using Tetragon (eBPF)?", level=2)
    add_paragraph(doc, "It depends on the platform.", bold=True)
    add_paragraph(
        doc,
        "On Linux-based platforms — Hypershield enforcement nodes, Catalyst 8000V, some "
        "Catalyst Center / cloud agents, Linux servers running the Hypershield agent — "
        "yes: eBPF + Tetragon is the enforcement substrate. Cisco bought Isovalent in 2024 "
        "specifically to bring Cilium / Tetragon under the Cisco umbrella, and "
        "Hypershield's 'kernel-level enforcement, no reboot, hot-patchable' pitch is "
        "literally Tetragon. On those endpoints a shield is a Tetragon policy "
        "(LSM / kprobe / tracepoint hooks) that watches syscalls and kernel events for the "
        "CVE's exploit pattern and blocks/kills/audits the offending process or "
        "connection.",
    )
    add_paragraph(
        doc,
        "On classic network OSes — IOS-XE, NX-OS, IOS-XR — it is NOT Tetragon. Those are "
        "not general-purpose Linux from a data-path perspective:"
    )
    add_bullets(doc, [
        "IOS-XE has a Linux control-plane kernel, but the forwarding path is FED / QFP / "
        "UADP ASICs or x86 fast-path (CPP).",
        "NX-OS also runs on a Linux kernel, but forwarding is on the Nexus ASICs.",
        "IOS-XR is a QNX / Linux hybrid with NPUs doing forwarding.",
    ])
    add_paragraph(
        doc,
        "On these, a 'shield' is more accurately a Cisco-signed mitigation package that "
        "the device's existing security / inspection plumbing loads at runtime — things "
        "like:"
    )
    add_bullets(doc, [
        "CoPP / control-plane ACL updates,",
        "protocol-parser guards in the relevant subsystem (IS-IS, BGP, SSH, NETCONF, etc.),",
        "NBAR2 / Snort / FTD-style packet-pattern matches on platforms that have that "
        "engine,",
        "feature-disable knobs or rate-limiters in the vulnerable module,",
        "on platforms with on-device telemetry agents, a Tetragon-style hook — but only "
        "for the control-plane Linux kernel, not the forwarding ASIC.",
    ])
    add_paragraph(
        doc,
        "Mental model: Hypershield endpoints → Tetragon/eBPF in the Linux kernel. "
        "Network devices → a Cisco-signed runtime mitigation loaded by the device's "
        "existing security framework, not a kernel module. Cisco markets both under the "
        "Live Protect umbrella, which is why the question is genuinely ambiguous.",
        bold=False,
    )

    add_heading(doc, "Kernel only, or kernel + OS?", level=2)
    add_bullets(doc, [
        "On Hypershield / Linux endpoints: enforcement is in kernel space (eBPF / LSM "
        "hooks), but the policy reasons about userspace events too — process exec, file "
        "opens, network connect/accept, syscall arguments. In practice it protects both "
        "the kernel and the OS / application layer; the hook just lives in the kernel for "
        "performance and tamper-resistance.",
        "On network devices: a shield protects whatever subsystem the CVE lives in. For "
        "most network-device CVEs that is the control-plane process (e.g. the IS-IS / "
        "BGP / SSH / NETCONF / Python sandbox process), not the kernel. A few platform "
        "CVEs touch the kernel; in those cases the shield is loaded into the relevant "
        "low-level path. There is no general 'we hook every syscall on a Catalyst' — the "
        "ASIC sees the packets, not the kernel.",
    ])

    add_heading(doc, "Management plane only, or data plane too?", level=2)
    add_paragraph(doc, "Both, but with different mechanisms:")
    add_bullets(doc, [
        "Control / management plane (most common today) — SSH, NETCONF, RESTCONF, SNMP, "
        "gRPC, the routing protocols themselves, image-signing / sandbox bugs (e.g. the "
        "NX-OS Python Sandbox Escape), AAA, web UIs. A shield can pattern-match the "
        "malformed PDU, drop it at CoPP, rate-limit the offending source, or refuse the "
        "specific syscall / API call that triggers the bug. The IS-IS DoS shield is a "
        "control-plane example: it watches IS-IS hellos / LSPs entering the routing "
        "process and drops the malformed PDU before the buggy parser sees it.",
        "Data plane (transit traffic) — yes, when the CVE is in something the data path "
        "actually parses: MPLS / SR-MPLS / GTP-U / IPv6 EH / ERSPAN / VXLAN parser bugs, "
        "packet-of-death issues, NAT / PBR exploits, etc. Here the shield is installed "
        "into the platform's data-path inspection engine — Snort / FTD module on routers "
        "that have it, QFP microcode update on ASR / Catalyst 8000, ASIC-level ACL or "
        "rate-limiter on Nexus / Catalyst. Coverage depends on whether the platform has a "
        "programmable inspection point in front of the vulnerable code; that is why "
        "shield catalogues are platform-scoped.",
        "What is NOT protected by a shield — arbitrary application-layer traffic crossing "
        "the device (HTTP, DNS payloads, etc.) when there is no CVE involved. That is "
        "still Secure Firewall / Snort / SNA's job. Live Protect is CVE-targeted, not a "
        "generic IDS.",
    ])

    add_heading(doc, "Summary table", level=2)
    add_table(
        doc,
        ["Surface", "Engine", "What gets protected"],
        [
            [
                "Hypershield agent on Linux servers / VMs / containers / Catalyst 8000V "
                "Linux dataplane",
                "Tetragon + eBPF in the Linux kernel",
                "Kernel + userspace processes + east-west connections on that host",
            ],
            [
                "IOS-XE / NX-OS / IOS-XR network devices",
                "Cisco-signed runtime mitigation loaded into the device's existing "
                "security / inspection plumbing (CoPP, protocol parsers, Snort module, "
                "ASIC ACLs, microcode) — NOT Tetragon",
                "Mostly the control plane (the vulnerable process), plus data plane when "
                "the CVE is in a path the device's inspection engine sees",
            ],
        ],
    )

    add_note(
        doc,
        "For a definitive 'Live Protect uses Tetragon on platform X' statement in an "
        "external document, pull it from the PSIRT advisory page for one of your shields "
        "and the platform's Live Protect datasheet — the engine used is usually called "
        "out in the Workaround / Mitigation section of the advisory.",
        label="Sourcing tip",
    )

    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
