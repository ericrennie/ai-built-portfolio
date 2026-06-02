"""Collapse the three AI-related Key Skills bullets into a single line."""
from docx import Document

PATH = "Eric_Rennie_CV_Resume.docx"
doc = Document(PATH)

prefixes_to_remove = ("Python Automation:", "AI Application Development:", "AI-Assisted Development:")
summary = (
    "AI & Python Automation: Skilled in leveraging OpenAI Codex, Anthropic Claude (Claude Code), "
    "and ChatGPT within Visual Studio Code to build AI-powered applications (Secure Network Analytics "
    "MCP server, Nexus 9300v OVA converter/repackaging tool, Splunk HEC Live Detect JSON pipeline), "
    "60+ Python automation scripts, and customer-facing collateral."
)

targets = [p for p in doc.paragraphs if p.text.startswith(prefixes_to_remove)]
if len(targets) != 3:
    raise SystemExit(f"Expected 3 target bullets, found {len(targets)}")

# Replace text of the first; remove the other two
first = targets[0]
# Reuse first run's formatting
src_run = first.runs[0] if first.runs else None
for r in list(first.runs):
    r.text = ""
run = first.add_run(summary)
if src_run is not None:
    run.bold = src_run.bold
    run.italic = src_run.italic
    run.underline = src_run.underline
    if src_run.font.name:
        run.font.name = src_run.font.name
    if src_run.font.size:
        run.font.size = src_run.font.size

for p in targets[1:]:
    p._element.getparent().remove(p._element)

doc.save(PATH)
print("Updated:", PATH)
