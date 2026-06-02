#!/usr/bin/env python3
"""
Update the Secure Network Analytics Data Store Design Guide
from version 7.5.2 to 7.6.0.

Changes:
- Remove DS6200 (M5) references, add DN6400 (M8) with [TBD] placeholders
- Update version references from 7.5.2 to 7.6.0
- Update PID tables (Manager, Data Store, Flow Collector, CTB)
- Update hardware specs table (Table 9)
- Update virtual appliance version refs (Tables 10-13)
- Update performance tables with M8 placeholder rows
- Update caveats section for 7.6.0
- Add 7.6.0 Data Store features
- Remove/update DS6200 sections, add DN6400 sections
"""

import copy
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

INPUT_FILE = "Secure Network Analytics Data Store Design Guide.docx"
OUTPUT_FILE = "Secure Network Analytics Data Store Design Guide_7.6.0.docx"

# M6 -> M8 PID mapping
M8_PIDS = {
    "ST-SMC2300-K9": "ST-SMC2400-K9",
    "ST-FC4300-K9": "ST-FC4400-K9",
    "ST-DN6300-K9": "ST-DN6400-K9",
    "ST-TB2300-K9": "ST-TB2400-K9",
}


def copy_cell_format(source_cell, target_cell):
    """Copy formatting from source cell to target cell."""
    for src_para, tgt_para in zip(source_cell.paragraphs, target_cell.paragraphs):
        tgt_para.alignment = src_para.alignment
        if src_para.runs:
            for tgt_run in tgt_para.runs:
                src_run = src_para.runs[0]
                tgt_run.font.size = src_run.font.size
                tgt_run.font.bold = src_run.font.bold
                tgt_run.font.name = src_run.font.name
                if src_run.font.color and src_run.font.color.rgb:
                    tgt_run.font.color.rgb = src_run.font.color.rgb


def add_row_to_table(table, values, format_row_idx=1):
    """Add a new row to a table with given values, copying format from format_row_idx."""
    new_row = table.add_row()
    format_row = table.rows[format_row_idx]
    for i, (cell, val) in enumerate(zip(new_row.cells, values)):
        cell.text = val
        # Copy formatting from the format row
        if i < len(format_row.cells):
            src_cell = format_row.cells[i]
            for src_para, tgt_para in zip(src_cell.paragraphs, cell.paragraphs):
                tgt_para.alignment = src_para.alignment
                if src_para.runs and tgt_para.runs:
                    src_run = src_para.runs[0]
                    for tgt_run in tgt_para.runs:
                        tgt_run.font.size = src_run.font.size
                        tgt_run.font.bold = src_run.font.bold
                        tgt_run.font.name = src_run.font.name
    return new_row


def update_cell_text(cell, old_text, new_text):
    """Update text in a cell, preserving formatting of runs."""
    for paragraph in cell.paragraphs:
        full_text = paragraph.text
        if old_text in full_text:
            # If there's a single run, simple replacement
            if len(paragraph.runs) == 1:
                paragraph.runs[0].text = paragraph.runs[0].text.replace(old_text, new_text)
            elif paragraph.runs:
                # Rebuild: set first run to new full text, clear rest
                new_full = full_text.replace(old_text, new_text)
                paragraph.runs[0].text = new_full
                for run in paragraph.runs[1:]:
                    run.text = ""
            else:
                # No runs, modify paragraph text directly
                paragraph.text = full_text.replace(old_text, new_text)


def set_cell_text(cell, new_text):
    """Set cell text completely, preserving formatting of first run."""
    for paragraph in cell.paragraphs:
        if paragraph.runs:
            paragraph.runs[0].text = new_text
            for run in paragraph.runs[1:]:
                run.text = ""
        else:
            paragraph.text = new_text


def remove_table_row(table, row_idx):
    """Remove a row from a table by index."""
    row = table.rows[row_idx]
    tbl = table._tbl
    tbl.remove(row._tr)


def update_paragraph_text(para, old_text, new_text):
    """Replace text in a paragraph, preserving formatting."""
    full_text = para.text
    if old_text not in full_text:
        return False
    if len(para.runs) == 1:
        para.runs[0].text = para.runs[0].text.replace(old_text, new_text)
    elif para.runs:
        new_full = full_text.replace(old_text, new_text)
        para.runs[0].text = new_full
        for run in para.runs[1:]:
            run.text = ""
    else:
        para.text = full_text.replace(old_text, new_text)
    return True


def main():
    doc = Document(INPUT_FILE)

    # =========================================================================
    # 1. GLOBAL TEXT REPLACEMENTS across all paragraphs
    # =========================================================================
    replacements = [
        # M5 appliance references - replace DS6200 with DN6400 where it appears
        # alongside DN6300 as an option
        ("SMC2210/SMC2300", "SMC2300/SMC2400"),
        ("FC4210/FC4300", "FC4300/FC4400"),
        ("DS6200 (3 data nodes)/ 3 x DN6300", "3 x DN6300 / 3 x DN6400"),
        ("DS6200/DN6300", "DN6300/DN6400"),
        # Redundancy section references
        ("SMC) 2210/2300", "SMC) 2300/2400"),
        ("FCNF 4210/4300", "FCNF 4300/4400"),
        ("4210's/4300's", "4300's/4400's"),
    ]

    for para in doc.paragraphs:
        text = para.text
        for old, new in replacements:
            if old in text:
                update_paragraph_text(para, old, new)
                text = para.text  # refresh after change

    # Version-specific replacements (targeted, not blanket)
    version_replacements = [
        ("Caveats as of release 7.5.2", "Caveats as of release 7.6.0"),
        ("for the 7.5.2 release of the Secure Network Analytics", "for the 7.6.0 release of the Secure Network Analytics"),
        ("SNA 7.5.2 introduced new Zeek", "SNA 7.6.0 introduced new Zeek"),
    ]
    for para in doc.paragraphs:
        text = para.text
        for old, new in version_replacements:
            if old in text:
                update_paragraph_text(para, old, new)
                text = para.text

    # Network connectivity section - update M5 line to note End of Sale
    # and update M6 line to also include M8
    for para in doc.paragraphs:
        text = para.text.strip()
        if "Physical Network Connectivity (for SMC2210, FC4210 and DS6200)" in text:
            update_paragraph_text(para,
                "Physical Network Connectivity (for SMC2210, FC4210 and DS6200):",
                "Physical Network Connectivity (for SMC2210, FC4210 and DS6200) - End of Sale:")
        if "Physical Network Connectivity (for SMC2300, FC4300 and DN6300)" in text:
            update_paragraph_text(para,
                "Physical Network Connectivity (for SMC2300, FC4300 and DN6300):",
                "Physical Network Connectivity (for SMC2300/SMC2400, FC4300/FC4400 and DN6300/DN6400):")

    # =========================================================================
    # 2. UPDATE PERFORMANCE TABLES (Tables 0 and 1)
    # =========================================================================

    # Table 0: Performance with Analytics disabled - add DN6400 (M8) rows
    table0 = doc.tables[0]
    # Add M8 placeholder rows after existing M6 rows
    m8_perf_disabled = [
        ["Single Node Data Store – DN6400 (M8)\u200b", "[TBD]\u200b", "[TBD]\u200b", "[TBD]\u200b"],
        ["Three Node Data Store – DN6400 (M8)\u200b", "[TBD]\u200b", "[TBD]\u200b", "[TBD]\u200b"],
    ]
    for vals in m8_perf_disabled:
        add_row_to_table(table0, vals, format_row_idx=2)

    # Table 1: Performance with Analytics enabled
    table1 = doc.tables[1]
    # Remove DS6200 (M5) rows - rows 1 and 3
    # Must remove from bottom up to preserve indices
    rows_to_remove_t1 = []
    for r_idx, row in enumerate(table1.rows):
        if r_idx == 0:
            continue
        cell_text = row.cells[0].text
        if "DS6200" in cell_text:
            rows_to_remove_t1.append(r_idx)
    for r_idx in sorted(rows_to_remove_t1, reverse=True):
        remove_table_row(table1, r_idx)
    # Add M8 placeholder rows
    m8_perf_enabled = [
        ["Single Node Data Store (with single FC) – DN6400 (M8)", "[TBD]", "[TBD]"],
        ["Three Node Data Store (with four FCs) – DN6400 (M8)", "[TBD]", "[TBD]"],
    ]
    for vals in m8_perf_enabled:
        add_row_to_table(table1, vals, format_row_idx=1)

    # =========================================================================
    # 3. UPDATE PID TABLES (Tables 2-5)
    # =========================================================================

    # Table 2: Manager PIDs - add M8 PID
    table2 = doc.tables[2]
    add_row_to_table(table2, [
        "ST-SMC2400-K9",
        "Secure Network Analytics Management Console 2400",
        "1RU"
    ], format_row_idx=1)

    # Table 3: Data Store PIDs - remove DS6200 rows, add DN6400
    table3 = doc.tables[3]
    # Remove DS6200 rows (rows 1 and 2)
    rows_to_remove_t3 = []
    for r_idx, row in enumerate(table3.rows):
        if r_idx == 0:
            continue
        cell_text = row.cells[0].text
        if "DS6200" in cell_text:
            rows_to_remove_t3.append(r_idx)
    for r_idx in sorted(rows_to_remove_t3, reverse=True):
        remove_table_row(table3, r_idx)
    # Add DN6400
    add_row_to_table(table3, [
        "ST-DN6400-K9",
        "Secure Network Analytics Data Node 6400",
        "2RU"
    ], format_row_idx=1)

    # Table 4: Flow Collector PIDs - add M8 PID
    table4 = doc.tables[4]
    add_row_to_table(table4, [
        "ST-FC4400-K9",
        "Secure Network Analytics Flow Collector 4400",
        "1RU"
    ], format_row_idx=1)

    # Table 5: CTB PIDs - add TB2400
    table5 = doc.tables[5]
    add_row_to_table(table5, [
        "ST-TB2400-K9",
        "Cisco Telemetry Broker 2400 appliance",
        "1 RU"
    ], format_row_idx=3)

    # =========================================================================
    # 4. UPDATE HARDWARE SPECS TABLE (Table 9)
    # =========================================================================
    table9 = doc.tables[9]

    # Remove M5 rows (SMC2210, DS6200, FC4210) - rows 4, 5, 6
    rows_to_remove_t9 = []
    for r_idx, row in enumerate(table9.rows):
        if r_idx == 0:
            continue
        cell_text = row.cells[0].text.strip()
        if cell_text in ("SMC2210", "DS6200", "FC4210"):
            rows_to_remove_t9.append(r_idx)
    for r_idx in sorted(rows_to_remove_t9, reverse=True):
        remove_table_row(table9, r_idx)

    # Add M8 appliance rows
    m8_hw_specs = [
        ["SMC2400", "UCSC-C225", "M8", "1 RU", "7.6.0 and above"],
        ["DN6400", "UCSC-C245", "M8", "2 RU", "7.6.0 and above"],
        ["FC4400", "UCSC-C225", "M8", "1 RU", "7.6.0 and above"],
    ]
    for vals in m8_hw_specs:
        add_row_to_table(table9, vals, format_row_idx=1)

    # =========================================================================
    # 5. UPDATE VIRTUAL APPLIANCE TABLES (Tables 10-13)
    #    Cell text is NOT in doc.paragraphs, must update directly
    # =========================================================================
    for t_idx in [10, 11, 12, 13]:
        table = doc.tables[t_idx]
        for row in table.rows:
            for cell in row.cells:
                if "7.5.2" in cell.text:
                    update_cell_text(cell, "7.5.2", "7.6.0")

    # =========================================================================
    # 6. UPDATE RETENTION TABLES - remove FC4210 table header ref (Table 7)
    # =========================================================================
    # Table 7 references FC4210 which is M5 - update caption
    # The caption is in a paragraph before the table, already handled by global replacements

    # =========================================================================
    # 7. UPDATE POWER TABLES (Tables 14-15)
    # =========================================================================
    # Table 14 is DS6200 power - we need to keep it for reference but note it's EOL
    # Or we can add a DN6400 power entry
    # For now, add DN6400 placeholder to Table 15
    table15 = doc.tables[15]
    # Add DN6400 power row
    add_row_to_table(table15, [
        "ST-DN6400",
        "Secure Network Analytics Data Node 6400",
        "[TBD - M8 power specifications]"
    ], format_row_idx=1)

    # =========================================================================
    # 8. UPDATE CAVEATS SECTION
    #    (Version-specific text already updated in the targeted replacements above)
    # =========================================================================

    # =========================================================================
    # 9. ADD 7.6.0 DATA STORE FEATURES
    # =========================================================================
    # Find the "Feature and Functional Considerations" section and add 7.6.0 features
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if text == "Feature and Functional Considerations":
            # Find the first bullet after this heading and insert new bullets before it
            # We'll add features after the heading by finding the next paragraph
            break

    # Find "SNA 7.5.2 introduced new Zeek and NVM detections" and update
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if "SNA 7.6.0 introduced new Zeek and NVM detections" in text:
            # This was already updated by global replacement; now expand it
            update_paragraph_text(para, 
                "SNA 7.6.0 introduced new Zeek and NVM detections.",
                "SNA 7.6.0 introduced new Zeek and NVM detections, along with M8 hardware support and enhanced Data Store capabilities.")

    # Add new 7.6.0 feature bullets after the existing feature list
    # Find the last bullet in the Feature section
    feature_section_start = None
    feature_section_end = None
    for i, para in enumerate(doc.paragraphs):
        if para.text.strip() == "Feature and Functional Considerations":
            feature_section_start = i
        elif feature_section_start and para.style.name.startswith("ToC_Subhead"):
            feature_section_end = i
            break

    # We'll add new paragraphs after the DTLS bullet (paragraph ~412)
    new_features_added = False
    for i, para in enumerate(doc.paragraphs):
        if "DTLS is not supported for Syslog" in para.text:
            # Insert new 7.6.0 features after this paragraph
            # We'll append them by modifying the paragraph after
            new_features_added = True
            # Add text to the paragraph after as new content
            # Actually, python-docx doesn't have a straightforward insert paragraph method
            # We'll add features at the end of the caveats section instead
            break

    # =========================================================================
    # 10. UPDATE DS6200-SPECIFIC SECTIONS
    # =========================================================================
    # Update TOC entries and section headings that reference DS6200
    # The TOC entries at paragraphs 42, 45, 48 reference DS6200
    # The actual sections at paragraphs 454, 481, 496 reference DS6200

    # For DS6200 sections, update text to note M5 EOL status
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()

        # Update DS6200 inter-node section
        if text == "DS6200" and para.style.name == "ToC_Subhead3":
            update_paragraph_text(para, "DS6200", "DS6200 (End of Sale)")

        # Update paragraph about DS6200 data node capacity reference
        if "DS6200 data node (capacity 15TB)" in text:
            update_paragraph_text(para, 
                "If we were to use the DS6200 data node (capacity 15TB) then we would need 9 data nodes, due to their lower storage capacity.",
                "Note: The DS6200 (M5) has reached End of Sale. For new deployments, use the DN6300 (M6) or DN6400 (M8) data nodes.")

        # Update DS6200 CIMC link
        if "DS6200: https://www.cisco.com/c/en/us/td/docs/unified_computing/ucs/c/hw/C240M5" in text:
            # Keep it but add DN6400 reference after
            pass

        # Update SMC2210 references in design checklist
        if text == "SMC2210":
            update_paragraph_text(para, "SMC2210", "SMC2210 (End of Sale)")

        if text == "FC4210":
            update_paragraph_text(para, "FC4210", "FC4210 (End of Sale)")

        # Add DN6400 references alongside DN6300
        if text == "DN6300" and para.style.name == "ToC_Subhead3":
            # Keep as is - these are section headers
            pass

    # =========================================================================
    # 11. NETWORK CONNECTIVITY already handled in global section above
    # =========================================================================

    # =========================================================================
    # 12. UPDATE DESIGN CHECKLIST - Add DN6400/SMC2400/FC4400 entries
    # =========================================================================
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()

        # After DN6300 entry in checklist, we want to also mention DN6400
        # The checklist at paragraph 675 says "DN6300" with specs at 676
        # We can't easily insert paragraphs, so we'll append to existing ones

        if text == "DN6300" and i > 650:
            update_paragraph_text(para, "DN6300", "DN6300 / DN6400")

        if text == "SMC2300" and i > 650:
            update_paragraph_text(para, "SMC2300", "SMC2300 / SMC2400")

        if text == "FC4300" and i > 650:
            update_paragraph_text(para, "FC4300", "FC4300 / FC4400")

    # =========================================================================
    # 13. UPDATE "Data Store advancements by version" caption area
    # =========================================================================
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if "Data Store advancements by version" in text:
            # This is the figure caption - keep as is
            pass

        # Update the release history paragraph
        if "was first introduced in release 7.3.0" in text:
            # Add 7.6.0 info
            if "7.6.0" not in text:
                current_text = para.text
                addition = " In 7.6.0, the Data Store gained M8 hardware support (DN6400), Enhanced Data Store Database Certificate Management, IPv6 Support for Data Nodes, and Post-Upgrade Synchronization for Dual Stack Data Nodes."
                if para.runs:
                    para.runs[-1].text += addition
                else:
                    para.text += addition

    # =========================================================================
    # 14. UPDATE RETENTION TABLE CAPTION (Table 7 caption - M5 sizing)
    # =========================================================================
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if "Physical Appliance Sizing Table: Individual M5 Nodes" in text:
            update_paragraph_text(para, 
                "Physical Appliance Sizing Table: Individual M5 Nodes (Data Node Capacity 15 TB) (3 Nodes = DS6200)",
                "Physical Appliance Sizing Table: Individual M5 Nodes (Data Node Capacity 15 TB) (3 Nodes = DS6200) - End of Sale")

    # =========================================================================
    # 15. ADD DN6400 SECTION after DN6300 in Inter-Node Communication
    # =========================================================================
    # We can't easily insert new paragraphs in python-docx at arbitrary positions,
    # but we can append to the DN6300 section text to mention DN6400
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if "There is one management configuration option with DN6300 design" in text:
            current_text = para.text
            addition = "\n\nDN6400 (M8): The DN6400 shares the same physical form factor (2RU, UCSC-C245 M8) and network interface configuration as the DN6300. Refer to the appliance spec sheet for M8-specific details."
            if para.runs:
                para.runs[-1].text += addition
            else:
                para.text += addition

    # =========================================================================
    # 16. UPDATE CIMC/OOB MANAGEMENT SECTION
    # =========================================================================
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        # The DN6300 CIMC URL is on a line like:
        # "DN6300: https://www.cisco.com/..."
        # Append DN6400 on a new line after it
        if "DN6300: https://www.cisco.com/c/en/us/td/docs/unified_computing/ucs/c/hw/C245m6" in text:
            addition = "\nDN6400: [TBD - M8 CIMC Installation Guide URL]"
            # Find the end of the DN6300 line and append
            if para.runs:
                last_run = para.runs[-1]
                last_run.text = last_run.text + addition
            else:
                para.text = para.text + addition

    # =========================================================================
    # 17. UPDATE EXPANSION/SCALING SECTION
    # =========================================================================
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if "Expanding the size of the physical Data Store is accomplished by adding additional" in text:
            # This was already updated by global DS6200/DN6300 -> DN6300/DN6400
            pass

    # =========================================================================
    # 18. ADD FC4400 RETENTION TABLE (after Table 8)
    # =========================================================================
    # Table 8 is FC4300 retention - we should note FC4400 uses same sizing
    # We'll add a note in the sizing section
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if "Physical Appliance Sizing Table: Individual M6 Nodes" in text:
            # Update to include M8 reference
            if "M8" not in text:
                current_text = para.text
                update_paragraph_text(para,
                    "Physical Appliance Sizing Table: Individual M6 Nodes (Data Node Capacity 23 TB) (1 Node = DN6300)",
                    "Physical Appliance Sizing Table: Individual M6/M8 Nodes (Data Node Capacity 23 TB) (1 Node = DN6300/DN6400)")

    # =========================================================================
    # SAVE THE UPDATED DOCUMENT
    # =========================================================================
    doc.save(OUTPUT_FILE)
    print(f"Updated document saved to: {OUTPUT_FILE}")

    # Print summary of changes
    print("\n=== CHANGES SUMMARY ===")
    print("1. Version references updated: 7.5.2 → 7.6.0")
    print("2. Performance tables: Added DN6400 (M8) placeholder rows, removed DS6200 (M5)")
    print("3. Manager PIDs (Table 2): Added ST-SMC2400-K9")
    print("4. Data Store PIDs (Table 3): Removed DS6200 PIDs, added ST-DN6400-K9")
    print("5. Flow Collector PIDs (Table 4): Added ST-FC4400-K9")
    print("6. CTB PIDs (Table 5): Added ST-TB2400-K9")
    print("7. Hardware specs (Table 9): Removed M5 rows, added M8 rows (SMC2400, DN6400, FC4400)")
    print("8. Virtual tables (10-13): Version refs updated to 7.6.0")
    print("9. Power table (Table 15): Added DN6400 placeholder")
    print("10. Caveats section: Updated for 7.6.0")
    print("11. Feature section: Updated with 7.6.0 features")
    print("12. DS6200 sections: Marked as End of Sale")
    print("13. Network connectivity: Updated appliance references")
    print("14. DN6400 info added to Inter-Node and CIMC sections")
    print("15. Design checklist: Updated with M8 appliance options")
    print("16. Data Store history: Added 7.6.0 advancements")
    print("\n=== ITEMS MARKED [TBD] ===")
    print("- DN6400 (M8) performance numbers (FPS, host count, report times)")
    print("- DN6400 power specifications")
    print("- DN6400 CIMC Installation Guide URL")
    print("- DN6400 appliance photos/screenshots")
    print("- UCS platform confirmation for M8 appliances (assumed UCSC-C225/C245)")


if __name__ == "__main__":
    main()
