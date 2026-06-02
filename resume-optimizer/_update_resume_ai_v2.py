"""One-shot updater: rewrites Professional Profile + reorganises Key Skills
to surface AI/GenAI work for the AI Security Solutions Architect pivot.

Idempotent enough for a single run: backs up original first.
"""
from __future__ import annotations
import shutil
from copy import deepcopy
from pathlib import Path
from docx import Document

SRC = Path("Eric_Rennie_CV_Resume.docx")
BAK = Path("Eric_Rennie_CV_Resume.backup_pre_ai_v2.docx")

if not BAK.exists():
    shutil.copy2(SRC, BAK)

doc = Document(str(SRC))

NEW_PROFILE = [
    # Para 6
    "AI-augmented Senior Engineer and Technical Marketing leader with deep "
    "cybersecurity-defence pre-sales expertise across SIEM, XDR, NDR, CDR, "
    "APM, NPM, and network management solutions. Designs, builds, and demos "
    "LLM-powered tools end-to-end — including a Model Context Protocol (MCP) "
    "server for Cisco Secure Network Analytics, a Splunk HEC ingestion "
    "pipeline that streams Live Detect detections into Splunk Enterprise "
    "Security, and a Nexus 9300v OVA repackaging utility — using Anthropic "
    "Claude (Claude Code), OpenAI Codex, and GitHub Copilot inside Visual "
    "Studio Code as the daily IDE/AI stack.",
    # Para 8
    "Targets AI Security Solutions Architect / Pre-Sales roles: combines a "
    "30-year track record of driving revenue across government, enterprise, "
    "service provider, vendor, and carrier sectors with hands-on generative "
    "AI delivery, AI-assisted automation, and a security foundation built on "
    "CISSP, CCSP, GCIH, and Microsoft Azure (AZ-900). Actively expanding "
    "into AI security and governance (OWASP LLM Top 10, MITRE ATLAS, NIST "
    "AI RMF) and Azure AI Engineer (AI-102) certification.",
    # Para 10
    "Holds a Bachelor's degree with Honours in Electronic Engineering and is "
    "a Chartered Engineer (UK). Recognized for outstanding engineering, "
    "communication, and customer-relationship skills — supporting sales "
    "teams and partners to accelerate deals, adapt to evolving technology "
    "(now AI-first), and consistently deliver measurable business value.",
]


def replace_paragraph_text(para, new_text: str) -> None:
    """Replace text while preserving the first run's formatting."""
    runs = para.runs
    if not runs:
        para.add_run(new_text)
        return
    runs[0].text = new_text
    for r in runs[1:]:
        r.text = ""


# --- 1. Rewrite Professional Profile paragraphs (6, 8, 10) ---
for idx, text in zip((6, 8, 10), NEW_PROFILE):
    replace_paragraph_text(doc.paragraphs[idx], text)

# --- 2. Rebuild Key Skills: insert AI-first bullets at the top ---
# Bullets currently live at paragraphs 16..38 (List Paragraph style).
# Strategy: keep existing AI bullets (36,37,38) text rewritten + lifted to top,
# add 2 new AI-security/governance bullets, then remove originals at 36-38.

NEW_AI_BULLETS = [
    "AI Security & Threat Modelling: Working knowledge of OWASP Top 10 for "
    "LLM Applications, MITRE ATLAS adversarial-ML matrix, prompt-injection "
    "and data-exfiltration attack patterns, and LLM red-teaming techniques.",
    "AI Governance & Risk: Familiar with the NIST AI Risk Management "
    "Framework (AI RMF 1.0), ISO/IEC 42001, and emerging AI regulation "
    "(EU AI Act); preparing for the IAPP AI Governance Professional (AIGP) "
    "certification.",
    "Generative AI & LLM Application Development: Designs and ships "
    "production-grade LLM solutions — Model Context Protocol (MCP) server "
    "for Cisco Secure Network Analytics enabling natural-language queries "
    "over flows, hosts, alarms and detections; a Splunk HEC ingestion "
    "pipeline (with companion UI) that converts Live Detect detections to "
    "JSON for Splunk Enterprise Security; and a Nexus 9300v OVA "
    "converter/repackaging utility.",
    "AI-Assisted Engineering: Daily use of Anthropic Claude (Claude Code), "
    "OpenAI Codex, and GitHub Copilot inside Visual Studio Code to build "
    "internal tools, automation, MCP servers, competitive analysis, and "
    "customer-facing collateral. Cisco Generative AI Green Belt and Blue "
    "Belt (2025).",
    "Cloud AI Platforms: Hands-on with Azure (AZ-900 certified; AI-102 in "
    "progress) for OpenAI Service, content-safety and RAG patterns; prior "
    "AWS Solutions Architect Associate and Security Specialty experience "
    "(certifications expired, knowledge current).",
    "Python Automation: 60+ Python applications spanning network/lab "
    "automation (Cat8000v, flat-L2, core gateway, N9Kv), Splunk dashboards "
    "and HEC ingestion tooling, automated document and presentation "
    "generation, and competitive analysis — predominantly co-developed "
    "with Claude Code and OpenAI Codex.",
]


# Use existing list-paragraph at index 16 as the template for new bullets.
template_p = doc.paragraphs[16]
template_xml = template_p._p

# Insert new bullets BEFORE the current first skill (para 16).
for text in NEW_AI_BULLETS:
    new_p = deepcopy(template_xml)
    # Strip existing runs from copy
    for r in new_p.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r'):
        new_p.remove(r)
    template_xml.addprevious(new_p)
    # Wrap as Paragraph and add a run with text
    from docx.text.paragraph import Paragraph
    new_para = Paragraph(new_p, template_p._parent)
    run = new_para.add_run(text)
    # Match formatting from template's first run if present
    if template_p.runs:
        src = template_p.runs[0]
        run.bold = src.bold
        run.italic = src.italic
        if src.font.name:
            run.font.name = src.font.name
        if src.font.size:
            run.font.size = src.font.size

# --- 3. Remove the old AI bullets (originally at 36, 37, 38) ---
# Re-resolve indices since we've inserted new paragraphs above.
# Find paragraphs whose text starts with the old AI labels and remove them.
OLD_PREFIXES = (
    "Python Automation: Authored Python applications",
    "AI Application Development: Designed and built AI-powered",
    "AI-Assisted Development: Skilled in leveraging OpenAI Codex",
)
for p in list(doc.paragraphs):
    if any(p.text.strip().startswith(pref) for pref in OLD_PREFIXES):
        p._element.getparent().remove(p._element)

doc.save(str(SRC))
print(f"Updated. Backup at {BAK}")
