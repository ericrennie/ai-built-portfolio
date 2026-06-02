"""Generate a Word document for the 'Graceful Shutdown of the SNA Manager (SMC) from the CLI' guide."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT = "SNA_Manager_Graceful_Shutdown_Guide.docx"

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
    run = title.add_run("Graceful Shutdown of the SNA Manager (SMC) from the CLI")
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = CISCO_BLUE

    sub = doc.add_paragraph()
    sub_run = sub.add_run("Cisco Secure Network Analytics 7.4 / 7.5 — applies to SMC, Flow Collector, UDP Director, and Data Nodes")
    sub_run.italic = True
    sub_run.font.size = Pt(11)
    sub_run.font.color.rgb = CISCO_BLUE

    add_paragraph(
        doc,
        "The Manager runs PostgreSQL plus several Java services on top of CentOS/AlmaLinux. A power-pull "
        "will usually leave the database recoverable, but the correct, supported sequence is to stop the "
        "Lancope services first, sync disks, then shut down the OS. The same pattern applies to Flow "
        "Collectors and UDP Directors. In a Data Store deployment, shut down the Data Store nodes last.",
    )

    # Pre-flight
    add_heading(doc, "Pre-flight (Recommended)", level=1)
    add_numbered(doc, [
        "SSH in as sysadmin and elevate:",
    ])
    add_code(doc, "sudo -i")
    add_numbered(doc, ["Confirm there are no active backups, upgrades, or DB compactions:"])
    add_code(doc, (
        "/lancope/admin/bin/lc_backup_status\n"
        "/lancope/admin/bin/lc_upgrade_status\n"
        "ps -ef | egrep 'vacuum|backup|upgrade|swsyncd'"
    ))
    add_paragraph(doc, "Wait for any in-flight job to finish before proceeding.")
    add_numbered(doc, [
        "(Optional but recommended before a long outage) take a config backup.",
    ])
    add_bullets(doc, [
        "GUI: Central Management > Appliance Manager > Manager > Support > Backup/Restore Database > Create Backup.",
        "CLI:",
    ])
    add_code(doc, "/lancope/admin/bin/lc_backup -f /lancope/var/backup/smc-$(date +%F).tar")
    add_numbered(doc, ["Note who else might be logged in:"])
    add_code(doc, "who")

    # Step 1
    add_heading(doc, "Step 1 — Stop the Lancope Application Stack", level=1)
    add_paragraph(
        doc,
        "The shipped helper script stops services in the correct dependency order (UI -> engine -> DB):",
    )
    add_code(doc, "sudo /lancope/admin/bin/lc_services stop")
    add_paragraph(doc, "Or, equivalently, the systemd unit on 7.5+:")
    add_code(doc, "sudo systemctl stop lancope.target")
    add_paragraph(doc, "Verify everything is down:")
    add_code(doc, (
        "sudo /lancope/admin/bin/lc_services status\n"
        "sudo systemctl list-units --state=running | grep -iE 'lancope|postgres|tomcat'"
    ))
    add_paragraph(doc, "You want NO Lancope, Tomcat, or PostgreSQL processes running:")
    add_code(doc, "ps -ef | egrep -i 'postgres|tomcat|swsyncd|lc_' | grep -v grep")
    add_paragraph(
        doc,
        "If PostgreSQL is still up (it should not be after 'lc_services stop'), stop it explicitly:",
    )
    add_code(doc, (
        "sudo systemctl stop postgresql\n"
        "# or, on older builds:\n"
        "sudo /etc/init.d/postgresql stop"
    ))

    # Step 2
    add_heading(doc, "Step 2 — Flush Filesystem Buffers", level=1)
    add_code(doc, "sync; sync")

    # Step 3
    add_heading(doc, "Step 3 — Shut the OS Down Gracefully", level=1)
    add_code(doc, "sudo shutdown -h now")
    add_paragraph(
        doc,
        "'shutdown' (or 'systemctl poweroff') tells systemd to stop remaining units, unmount filesystems "
        "cleanly, and power off.",
    )
    add_note(
        doc,
        "Do NOT use 'halt -f', 'reboot -f', or the hypervisor's 'Power Off' — those skip the unmount and "
        "risk DB corruption. Use the hypervisor's 'Guest Shutdown' only if VMware Tools / "
        "qemu-guest-agent is installed and known good.",
    )

    # Restart-only
    add_heading(doc, "If You Only Want to Restart, Not Power Off", level=1)
    add_code(doc, (
        "sudo /lancope/admin/bin/lc_services stop\n"
        "sync; sync\n"
        "sudo shutdown -r now"
    ))
    add_paragraph(doc, "On boot the services come up automatically (lancope.target is enabled).")

    # Data Store
    add_heading(doc, "Special Case — Data Store Deployments", level=1)
    add_paragraph(doc, "If this Manager talks to a Data Store cluster, sequence matters:")
    add_numbered(doc, [
        "Stop services on ALL Flow Collectors first ('lc_services stop').",
        "Stop services on the Manager (this procedure).",
        "Stop the Data Store LAST, using the Vertica-aware helper:",
    ])
    add_code(doc, (
        "sudo /lancope/admin/bin/lc_datastore stop\n"
        "sudo /lancope/admin/bin/lc_datastore status   # confirm DOWN"
    ))
    add_numbered(doc, [
        "Then 'sudo shutdown -h now' on each Data Node.",
        "Power on in reverse order — Data Nodes first ('lc_datastore start'), then Manager, then Flow "
        "Collectors.",
    ])
    add_note(
        doc,
        "Powering off Data Nodes without 'lc_datastore stop' is the most common cause of corrupted "
        "projections — always use it.",
    )

    # Sanity checks
    add_heading(doc, "Sanity Checks Before Letting Users Back On", level=1)
    add_paragraph(doc, "After boot, before re-enabling access:")
    add_code(doc, (
        "sudo /lancope/admin/bin/lc_services status\n"
        "sudo /lancope/admin/bin/lc_health_check\n"
        "sudo tail -n 200 /lancope/var/sw/today/logs/sw.log\n"
        "sudo tail -n 200 /var/log/messages"
    ))
    add_paragraph(
        doc,
        "Look for 'started' on every Lancope service and no FATAL / PANIC lines in PostgreSQL or "
        "Vertica logs.",
    )

    # Don'ts
    add_heading(doc, "Don'ts", level=1)
    add_bullets(doc, [
        "Don't 'kill -9' PostgreSQL, Vertica, or Tomcat.",
        "Don't pull power, hard-reset the VM, or use ESXi 'Power Off'.",
        "Don't snapshot a running Data Node and call it a backup — use 'lc_backup' or the Data Store "
        "backup workflow.",
        "Don't shut down Data Nodes while the Manager or Flow Collectors are still writing.",
    ])

    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
