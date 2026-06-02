"""Insert AI-related additions into Eric Rennie's resume."""
from copy import deepcopy
from docx import Document

SRC = "Eric_Rennie_CV_Resume.docx"
DST = "Eric_Rennie_CV_Resume.docx"

doc = Document(SRC)
paras = doc.paragraphs


def find_idx(predicate, start=0):
    for i in range(start, len(paras)):
        if predicate(paras[i]):
            return i
    raise ValueError("not found")


def insert_clone_before(ref_para, text):
    """Insert a new paragraph before ref_para, cloning its style/format, with given text."""
    new_p = deepcopy(ref_para._element)
    # Clear existing runs
    for r in list(new_p.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r")):
        new_p.remove(r)
    ref_para._element.addprevious(new_p)
    # Wrap and set text using python-docx Paragraph API
    from docx.text.paragraph import Paragraph
    np = Paragraph(new_p, ref_para._parent)
    run = np.add_run(text)
    # Inherit run formatting from first run of ref if present
    src_runs = ref_para.runs
    if src_runs:
        sr = src_runs[0]
        run.bold = sr.bold
        run.italic = sr.italic
        run.underline = sr.underline
        if sr.font.name:
            run.font.name = sr.font.name
        if sr.font.size:
            run.font.size = sr.font.size
    return np


# ---- A. Key Skills additions (insert before paragraph 33 blank, after last List Paragraph item) ----
# Reference: paragraph 32 "Network Design..." is last List Paragraph; insert AFTER it (before 33).
ref_skill = paras[33]  # blank Normal paragraph after skills list
# Use a List Paragraph style ref instead so style copies correctly
list_ref = paras[32]

ai_skills = [
    "AI-Assisted Development: Skilled in leveraging OpenAI Codex, Anthropic Claude (Claude Code), and ChatGPT within Visual Studio Code as the primary IDE to rapidly build internal tools, automation scripts, MCP servers, and customer-facing collateral.",
    "AI Application Development: Designed and built AI-powered applications including a Model Context Protocol (MCP) server for Cisco Secure Network Analytics, a Nexus 9300v OVA converter / repackaging tool, and a Splunk HEC pipeline that converts Live Detect detections into JSON for ingestion into Splunk Enterprise Security.",
    "Python Automation: Authored 60+ Python applications covering network/lab automation, Splunk dashboard and HEC ingestion tooling, document and presentation generation, and competitive analysis — predominantly co-developed with Claude Code and OpenAI Codex.",
]
for s in reversed(ai_skills):  # insert each before ref_skill (the blank) so order is preserved
    new_p = insert_clone_before(ref_skill, s)
    # Force style from list_ref
    new_p.style = list_ref.style

# ---- B. Role & Responsibilities additions for current role (before paragraph 63 blank) ----
# Reload paragraphs since we inserted
paras = doc.paragraphs
# Locate the blank List Paragraph that ends the current Role & Responsibilities block (was index 63)
# It is the blank paragraph immediately before "Key achievements" heading
key_ach_idx = find_idx(lambda p: p.text.strip() == "Key achievements")
# Walk back to find the closing blank List Paragraph of the responsibilities list
resp_blank_idx = key_ach_idx - 1
resp_blank = paras[resp_blank_idx]
# Use the preceding non-blank list paragraph as a style template
resp_template = paras[resp_blank_idx - 1]

ai_resp = [
    "Apply generative AI (OpenAI Codex, Anthropic Claude Code, ChatGPT) inside Visual Studio Code to accelerate creation of demos, labs, collateral, competitive decks, webinar presentations, and internal engineering tools.",
    "Design and build AI-assisted applications and automation for the TD&R team, including a Secure Network Analytics MCP server, a Nexus 9300v OVA conversion/repackaging utility, and a Splunk HEC pipeline that posts Live Detect detections to Splunk Enterprise Security as JSON.",
]
for s in reversed(ai_resp):
    new_p = insert_clone_before(resp_blank, s)
    new_p.style = resp_template.style

# ---- C. Key Achievements additions for current role ----
paras = doc.paragraphs
# Locate first "Key achievements" heading
key_ach_idx = find_idx(lambda p: p.text.strip() == "Key achievements")
# The first existing achievement (No Spacing) is right after the heading
first_ach = paras[key_ach_idx + 1]  # FPS estimator bullet (No Spacing)
# Find the blank No Spacing paragraph that ends the current achievements block
end_blank_idx = key_ach_idx + 1
while end_blank_idx < len(paras) and paras[end_blank_idx].text.strip() != "":
    end_blank_idx += 1
end_blank = paras[end_blank_idx]
ach_template = paras[end_blank_idx - 1]  # last achievement, "No Spacing" style

ai_achievements = [
    "Built a Model Context Protocol (MCP) server for Cisco Secure Network Analytics using Claude Code, enabling LLM clients to query SNA flows, hosts, alarms, and detections through natural language.",
    "Developed a Nexus 9300v OVA converter / repackaging tool with Claude Code to fix and re-bundle N9Kv OVA images for lab deployment, including supporting deployment-fix and troubleshooting documentation.",
    "Built a Splunk HEC ingestion application (with companion UI) that converts Live Detect detections into JSON and posts them to Splunk Enterprise Security, plus generated multiple Splunk dashboards (Live Detect, Salt/Volt Typhoon, DEMO_ORG) and SPL content.",
    "Used generative AI (Claude Code, OpenAI Codex, ChatGPT) inside Visual Studio Code to produce competitive analysis collateral — SNA vs ExtraHop, SNA vs Vectra, NDR vendor comparisons — and to author webinar and customer-facing presentations on the Cisco PowerPoint template.",
    "Authored 60+ Python automation scripts covering lab build-out (Cat8000v, flat L2, core gateway, N9Kv nodes), connectivity testing, automated document generation (DDNM, engagement summaries, lab guides, solution briefs), and SNA bandwidth, baselining, and guardrails collateral.",
    "Adopted Visual Studio Code with Claude Code, OpenAI Codex, and ChatGPT as the daily IDE/AI stack for engineering and content work; continuously upskilling in AI by completing Cisco Generative AI Green and Blue Belt programs (2025) and actively experimenting with new AI tooling to stay current.",
]
for s in reversed(ai_achievements):
    new_p = insert_clone_before(end_blank, s)
    new_p.style = ach_template.style

doc.save(DST)
print("Saved:", DST)
