"""Generate SNA_756_Analytics_Memory_Cgroup_OOM_Guide.docx."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

CISCO_BLUE = RGBColor(0x00, 0x51, 0x9F)
OUT = "SNA_756_Analytics_Memory_Cgroup_OOM_Guide.docx"


def set_base_style(doc):
    s = doc.styles["Normal"]
    s.font.name = "Calibri"
    s.font.size = Pt(11)


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = CISCO_BLUE
        r.font.name = "Calibri"
    return h


def add_paragraph(doc, text, bold=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    return p


def add_bullets(doc, items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def add_numbered(doc, items):
    for it in items:
        doc.add_paragraph(it, style="List Number")


def add_code(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(10)
    return p


def add_note(doc, text):
    p = doc.add_paragraph()
    r = p.add_run("Note: ")
    r.bold = True
    r.font.color.rgb = CISCO_BLUE
    p.add_run(text)


def add_table(doc, headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        run = c.paragraphs[0].add_run(h)
        run.bold = True
    for r_idx, row in enumerate(rows, start=1):
        for c_idx, val in enumerate(row):
            t.rows[r_idx].cells[c_idx].text = val
    return t


def build():
    doc = Document()
    set_base_style(doc)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = title.add_run("SNA 7.5.6 Manager — \"Memory cgroup out of memory\" in kern.log with Analytics Enabled")
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = CISCO_BLUE

    add_paragraph(doc, "Diagnostic and remediation guide for Cisco Secure Network Analytics 7.5.6 Manager appliances logging cgroup OOM-kill events when Analytics is enabled.")

    add_heading(doc, "What it means", 1)
    add_paragraph(doc, "Analytics on 7.5.x runs as containerized services (the analytics pod / sw-analytics containers managed by magctl). Each container is launched inside a Linux cgroup with a hard memory limit. When the JVM/native heap inside the container grows past that limit, the kernel's OOM killer fires inside the cgroup and writes entries like:")
    add_code(doc,
             "Memory cgroup out of memory: Killed process <pid> (java) total-vm:... anon-rss:... ...\n"
             "oom-kill:constraint=CONSTRAINT_MEMCG,nodemask=(null),cpuset=/...,mems_allowed=0,"
             "oom_memcg=/kubepods/burstable/pod<uuid>/<container>")
    add_paragraph(doc, "Two important points:")
    add_numbered(doc, [
        "This is not the host running out of RAM — it is the container's cgroup limit being exceeded. free -h on the appliance will look fine.",
        "On 7.5.6 specifically, Analytics ML/inference workloads (entity modeling, encrypted-traffic, alert correlation) push the analytics containers harder than 7.4.x ever did. Undersized Managers (especially virtual SMCs deployed against the minimum spec, not the recommended Analytics spec) hit this routinely.",
    ])

    add_heading(doc, "Step 1 — Confirm it is the Analytics pod", 1)
    add_paragraph(doc, "SSH to the Manager as root (or sysadmin -> sudo -i):")
    add_code(doc,
             "grep -E \"oom-kill|Killed process\" /var/log/kern.log | tail -50\n"
             "grep -E \"oom_memcg|oom-kill\" /var/log/kern.log | awk -F'oom_memcg=' '{print $2}' | sort -u")
    add_paragraph(doc, "The oom_memcg= path tells you which container died. For Analytics you will see something like .../pod<uuid>/sw-analytics-... or a path containing analytics, flink, or druid.")
    add_paragraph(doc, "Cross-check the pod state:")
    add_code(doc,
             "magctl service status\n"
             "magctl service status analytics\n"
             "magctl service logs analytics | tail -200\n"
             "kubectl -n sw get pods | grep -Ei \"analytics|flink|druid\"\n"
             "kubectl -n sw describe pod <analytics-pod-name> | grep -A2 -E \"Last State|Reason|Exit Code|OOMKilled\"")
    add_paragraph(doc, "OOMKilled with Exit Code: 137 is the smoking gun.")

    add_heading(doc, "Step 2 — Check the appliance is on the correct Analytics spec", 1)
    add_paragraph(doc, "This is the #1 root cause on 7.5.6. Compare actual vs. required:")
    add_code(doc,
             "# CPU + RAM the OS sees\n"
             "nproc\n"
             "free -h\n"
             "# Lancope-reported sizing\n"
             "cat /lancope/services/version.txt\n"
             "/lancope/admin/bin/lc_sysinfo 2>/dev/null | head -40")
    add_paragraph(doc, "For 7.5.x, Manager with Analytics enabled requires the larger VM profile (per the SNA 7.5 Virtual Edition Appliance Installation Guide — generally min 12 vCPU / 96 GB RAM for the Analytics-enabled Manager VE; check the exact figure for your build). The non-Analytics Manager spec (e.g., 64 GB) will OOM the analytics container on 7.5.6.")
    add_paragraph(doc, "If you are under-spec: power down using the graceful shutdown procedure, raise vCPU/RAM in vCenter/KVM, power on, and let magctl service status settle. That alone resolves the majority of these tickets.")

    add_heading(doc, "Step 3 — If sized correctly, check container limits and actual usage", 1)
    add_code(doc,
             "# Live per-pod memory\n"
             "kubectl -n sw top pods --sort-by=memory\n"
             "# Limits set on analytics containers\n"
             "kubectl -n sw get pod <analytics-pod> -o jsonpath='{range .spec.containers[*]}"
             "{.name}{\"\\t\"}{.resources.limits.memory}{\"\\n\"}{end}'\n"
             "# Recent OOMs from the kubelet/runtime\n"
             "journalctl -k --since \"24 hours ago\" | grep -i oom\n"
             "journalctl -u kubelet --since \"24 hours ago\" | grep -i oom")
    add_paragraph(doc, "If a container is consistently sitting at >=95% of its limit, that is a Cisco-side tuning issue, not something you change with kubectl edit — Cisco does not support hand-editing pod manifests on SNA. Open a TAC case with:")
    add_bullets(doc, [
        "magctl diagnostics create bundle",
        "/var/log/kern.log*",
        "Output of the commands above",
        "Which Analytics features are enabled (Settings -> Analytics & Detections)",
    ])

    add_heading(doc, "Step 4 — Workarounds until the root cause is fixed", 1)
    add_paragraph(doc, "Pick the least-invasive option that gets you stable:")
    add_numbered(doc, [
        "Disable specific Analytics detections you do not use — Central Management -> Manager -> Analytics & Detections (or Dashboards -> Analytics -> Settings depending on build). Turning off unused entity-modeling categories drops the working set noticeably.",
        "Confirm Flow Sensor / Telemetry volume is not above your Manager's flows-per-second rating — over-ingest amplifies analytics memory pressure. Check Central Management -> Appliance Status -> FPS.",
        "Reduce concurrent reporting/API load during the incident window (long custom security-event queries and large flow searches share heap with analytics workers on the Manager).",
        "Graceful restart of just the analytics stack to clear leaked heap (see command below).",
    ])
    add_code(doc, "magctl service restart analytics")
    add_paragraph(doc, "Watch with magctl service status analytics until Running. This is non-disruptive to flow collection (FCs keep ingesting), but Analytics detections pause for a few minutes.")

    add_heading(doc, "Step 5 — Known-issue check", 1)
    add_paragraph(doc, "Before deep troubleshooting, search the Cisco bug tracker and the 7.5.6 release notes for your exact symptom — there have been a few CSCxx defects in the 7.5.x line specifically about analytics containers OOM-killing on minimum-spec Managers. If your build matches a fixed defect, the fix is to move to the patched maintenance release rather than resize.")

    add_heading(doc, "Quick triage summary", 1)
    add_table(doc,
              ["Check", "Command / Location", "Indicates"],
              [
                  ["Cgroup OOM events", "grep -E \"oom-kill|Killed process\" /var/log/kern.log", "Confirms cgroup-level OOM"],
                  ["Killed container", "awk -F'oom_memcg=' on kern.log", "Identifies analytics/flink/druid"],
                  ["Pod state", "kubectl -n sw describe pod <pod>", "OOMKilled, Exit Code 137"],
                  ["Appliance spec", "nproc; free -h", "Under-spec vs Analytics VE guide"],
                  ["Live usage", "kubectl -n sw top pods --sort-by=memory", "Sustained >=95% of limit"],
                  ["Ingest load", "Central Management -> Appliance Status", "FPS above Manager rating"],
                  ["Quick recovery", "magctl service restart analytics", "Clears leaked heap"],
              ])

    add_note(doc, "Do not hand-edit pod manifests, container memory limits, or JVM Xmx flags on an SNA Manager — these changes are unsupported and will be reverted on upgrade. Resize the VM or open a TAC case instead.")

    doc.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
