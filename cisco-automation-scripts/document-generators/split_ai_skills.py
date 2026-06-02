"""Revert the consolidated AI skill back into three separate bullets."""
from copy import deepcopy
from docx import Document
from docx.text.paragraph import Paragraph

PATH = "Eric_Rennie_CV_Resume.docx"
doc = Document(PATH)

combined_prefix = "AI & Python Automation:"
bullets = [
    "Python Automation: Authored 60+ Python applications covering network/lab automation, Splunk dashboard and HEC ingestion tooling, document and presentation generation, and competitive analysis — predominantly co-developed with Claude Code and OpenAI Codex.",
    "AI Application Development: Designed and built AI-powered applications including a Model Context Protocol (MCP) server for Cisco Secure Network Analytics, a Nexus 9300v OVA converter / repackaging tool, and a Splunk HEC pipeline that converts Live Detect detections into JSON for ingestion into Splunk Enterprise Security.",
    "AI-Assisted Development: Skilled in leveraging OpenAI Codex, Anthropic Claude (Claude Code), and ChatGPT within Visual Studio Code as the primary IDE to rapidly build internal tools, automation scripts, MCP servers, and customer-facing collateral.",
]

target = next((p for p in doc.paragraphs if p.text.startswith(combined_prefix)), None)
if target is None:
    raise SystemExit("Consolidated AI bullet not found")

src_run = target.runs[0] if target.runs else None


def apply_run_format(run):
    if src_run is None:
        return
    run.bold = src_run.bold
    run.italic = src_run.italic
    run.underline = src_run.underline
    if src_run.font.name:
        run.font.name = src_run.font.name
    if src_run.font.size:
        run.font.size = src_run.font.size


# Replace first bullet text with bullets[0]
for r in list(target.runs):
    r.text = ""
apply_run_format(target.add_run(bullets[0]))

# Insert bullets[1] and bullets[2] AFTER target, preserving order
W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
prev_elem = target._element
for text in bullets[1:]:
    new_el = deepcopy(target._element)
    for r in list(new_el.findall(f"{W_NS}r")):
        new_el.remove(r)
    prev_elem.addnext(new_el)
    np = Paragraph(new_el, target._parent)
    apply_run_format(np.add_run(text))
    prev_elem = new_el

doc.save(PATH)
print("Updated:", PATH)
