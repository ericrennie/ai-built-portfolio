"""Append an AI-focused sentence to the Professional Profile section."""
from docx import Document

PATH = "Eric_Rennie_CV_Resume.docx"
doc = Document(PATH)

target_prefix = "Holds a bachelor"
addition = (
    " Actively leaning into AI: uses Visual Studio Code with OpenAI Codex, "
    "Anthropic Claude (Claude Code), and ChatGPT to build AI-assisted tools, "
    "MCP servers, automation, and customer-facing collateral, and continuously "
    "upskills through Cisco Generative AI Green and Blue Belt programs (2025)."
)

for p in doc.paragraphs:
    if p.text.startswith(target_prefix):
        # Append text in a new run that inherits formatting from the last run
        src_run = p.runs[-1] if p.runs else None
        run = p.add_run(addition)
        if src_run is not None:
            run.bold = src_run.bold
            run.italic = src_run.italic
            run.underline = src_run.underline
            if src_run.font.name:
                run.font.name = src_run.font.name
            if src_run.font.size:
                run.font.size = src_run.font.size
        break
else:
    raise SystemExit("Profile paragraph not found")

doc.save(PATH)
print("Updated:", PATH)
