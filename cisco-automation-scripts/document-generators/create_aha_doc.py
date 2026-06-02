#!/usr/bin/env python3
"""Create a Word document with Aha! Epics/Features and Sprints explanations."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from pathlib import Path
import os


def set_cell_shading(cell, color):
    shading = cell._element.get_or_add_tcPr()
    shading_elm = shading.makeelement(qn("w:shd"), {
        qn("w:fill"): color,
        qn("w:val"): "clear",
    })
    shading.append(shading_elm)


def add_table_row(table, cells, bold=False, header=False):
    row = table.add_row()
    for i, text in enumerate(cells):
        cell = row.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.font.size = Pt(10)
        if bold or header:
            run.bold = True
        if header:
            set_cell_shading(cell, "2E75B6")
            run.font.color.rgb = RGBColor(255, 255, 255)


def main():
    doc = Document()

    # Title
    title = doc.add_heading("Aha! Product Management: Epics, Features & Sprints", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph("")

    # =====================================================
    # SECTION 1: Epics and Features
    # =====================================================
    doc.add_heading("Aha! Epics and Features", level=1)

    doc.add_paragraph(
        "Think of it like building a house:"
    )

    # Epic definition
    doc.add_heading("Epic", level=2)
    p = doc.add_paragraph("An Epic is a ")
    p.add_run("big goal").bold = True
    p.add_run(" or major chunk of work.")

    bullets = [
        "It's too large to do all at once",
        "It represents a significant capability or initiative",
        'Example: "Build the kitchen"',
    ]
    for b in bullets:
        doc.add_paragraph(b, style="List Bullet")

    # Feature definition
    doc.add_heading("Feature", level=2)
    p = doc.add_paragraph("A Feature is a ")
    p.add_run("specific deliverable").bold = True
    p.add_run(" that contributes to the Epic.")

    bullets = [
        "Small enough for a team to build and ship",
        "Concrete, measurable, and assignable",
        'Examples: "Install countertops", "Wire the electrical outlets", "Install the sink"',
    ]
    for b in bullets:
        doc.add_paragraph(b, style="List Bullet")

    # How They Relate
    doc.add_heading("How They Relate", level=2)

    lines = [
        "Product Goal",
        "    └── Epic (big initiative)",
        "          ├── Feature (specific deliverable)",
        "          ├── Feature",
        "          ├── Feature",
        "          └── Feature",
    ]
    for line in lines:
        p = doc.add_paragraph(line)
        p.style = doc.styles["No Spacing"]
        for run in p.runs:
            run.font.name = "Courier New"
            run.font.size = Pt(10)

    doc.add_paragraph("")

    doc.add_heading("Real Product Example", level=3)

    example_lines = [
        'Goal: "Launch mobile app"',
        '    └── Epic: "User Authentication"',
        "          ├── Feature: SSO login with Google",
        "          ├── Feature: Password reset flow",
        "          ├── Feature: Two-factor authentication",
        "          └── Feature: Session timeout handling",
        '    └── Epic: "Payment Processing"',
        "          ├── Feature: Credit card checkout",
        "          ├── Feature: Apple Pay integration",
        "          └── Feature: Invoice generation",
    ]
    for line in example_lines:
        p = doc.add_paragraph(line)
        p.style = doc.styles["No Spacing"]
        for run in p.runs:
            run.font.name = "Courier New"
            run.font.size = Pt(10)

    doc.add_paragraph("")

    # Key Differences table
    doc.add_heading("Key Differences", level=2)

    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"

    # Header row
    for i, text in enumerate(["", "Epic", "Feature"]):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "2E75B6")

    rows_data = [
        ["Size", "Large (weeks/months)", "Small (days/weeks)"],
        ["Scope", "Strategic — what we're achieving", "Tactical — how we deliver it"],
        ["Owner", "Product Manager", "Product Manager + Dev Team"],
        ["Tracks", "Business outcome", "Specific deliverable"],
        ["Status", "Done when all features ship", "Done when built, tested, released"],
    ]
    for row_data in rows_data:
        add_table_row(table, row_data, bold=False)
        # Bold the first cell
        table.rows[-1].cells[0].paragraphs[0].runs[0].bold = True

    doc.add_paragraph("")

    # In Aha! Specifically
    doc.add_heading("In Aha! Specifically", level=2)
    specifics = [
        "Epics live on the Strategy side — they tie to company goals and releases",
        "Features live on the Execution side — they get prioritized, estimated, and assigned to sprints",
        "Features can be linked to dev tools (Jira, Azure DevOps, GitHub) for engineering to build",
        "Each feature can have Requirements (sub-tasks) underneath it for even finer breakdown",
    ]
    for s in specifics:
        doc.add_paragraph(s, style="List Bullet")

    # The Flow in Practice
    doc.add_heading("The Flow in Practice", level=2)
    steps = [
        'Product Manager defines the goal ("increase retention by 20%")',
        'Breaks that into Epics ("Onboarding redesign", "In-app notifications")',
        'Breaks Epics into Features ("Welcome wizard", "Progress tracker", "Push notification opt-in")',
        "Features get prioritized, scored, scheduled into releases",
        "Dev team builds and ships them",
    ]
    for i, step in enumerate(steps, 1):
        doc.add_paragraph(f"{i}. {step}")

    p = doc.add_paragraph("")
    p.add_run(
        "It's essentially just a hierarchy for organizing work from big strategy down to shippable pieces."
    ).italic = True

    # Page break before Sprints section
    doc.add_page_break()

    # =====================================================
    # SECTION 2: Sprints
    # =====================================================
    doc.add_heading("Sprints in the Product Development Context", level=1)

    p = doc.add_paragraph("A sprint is a ")
    p.add_run("fixed time box").bold = True
    p.add_run(" (usually ")
    p.add_run("2 weeks").bold = True
    p.add_run(
        ") where the dev team picks a set of features/tasks and commits to completing them."
    )

    # How Sprints Fit
    doc.add_heading("How Sprints Fit the Hierarchy", level=2)
    hierarchy = [
        "Goal",
        "    └── Epic",
        "          └── Feature",
        "                └── Requirements (sub-tasks)",
        "                      └── Assigned to a SPRINT",
    ]
    for line in hierarchy:
        p = doc.add_paragraph(line)
        p.style = doc.styles["No Spacing"]
        for run in p.runs:
            run.font.name = "Courier New"
            run.font.size = Pt(10)

    doc.add_paragraph("")
    doc.add_paragraph(
        "The Product Manager prioritizes features. The dev team pulls them into sprints to actually build them."
    )

    # Analogy
    doc.add_heading("Simple Analogy", level=2)
    doc.add_paragraph("If building a house:")
    analogies = [
        'Epic = "Build the kitchen"',
        'Feature = "Install the sink"',
        'Sprint = "This two-week period, the plumber installs the sink and dishwasher hookup"',
    ]
    for a in analogies:
        doc.add_paragraph(a, style="List Bullet")

    # How a Sprint Works table
    doc.add_heading("How a Sprint Works", level=2)

    table2 = doc.add_table(rows=1, cols=2)
    table2.style = "Table Grid"

    for i, text in enumerate(["Phase", "What Happens"]):
        cell = table2.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "2E75B6")

    sprint_phases = [
        ["Planning", "Team picks features/tasks from the backlog that fit into 2 weeks"],
        ["Daily Standups", "Quick 15-min check-in: what did you do, what's next, any blockers?"],
        ["Execution", "Team builds, tests, and finishes the work"],
        ["Review/Demo", "Show what was built to stakeholders"],
        ["Retrospective", "What went well? What didn't? How do we improve?"],
    ]
    for row_data in sprint_phases:
        add_table_row(table2, row_data)
        table2.rows[-1].cells[0].paragraphs[0].runs[0].bold = True

    doc.add_paragraph("")

    # Sprint in Aha!
    doc.add_heading("Sprint in Aha! Specifically", level=2)
    aha_sprint = [
        "Aha! is where the Product Manager defines and prioritizes features",
        "Features get pushed to a dev tool (Jira, Azure DevOps, GitHub) where engineers organize them into sprints",
        "As sprint work progresses, status syncs back to Aha! so the PM sees progress without needing to be in Jira",
        "Aha! tracks the what and why; the sprint tool tracks the how and when",
    ]
    for item in aha_sprint:
        doc.add_paragraph(item, style="List Bullet")

    # Key Points
    doc.add_heading("Key Points", level=2)
    key_points = [
        "Sprints keep work small and predictable — no one disappears for 3 months",
        "At the end of each sprint, there should be something shippable (even if it's a piece of a bigger feature)",
        "If a feature is too big for one sprint, it gets split across multiple sprints",
        "Velocity (how much gets done per sprint) helps forecast when epics/releases will be ready",
    ]
    for kp in key_points:
        doc.add_paragraph(kp, style="List Bullet")

    # Save
    output_path = os.path.expanduser("~/Downloads/Aha_Epics_Features_Sprints.docx")
    doc.save(output_path)
    print(f"Document saved to: {output_path}")


if __name__ == "__main__":
    main()
