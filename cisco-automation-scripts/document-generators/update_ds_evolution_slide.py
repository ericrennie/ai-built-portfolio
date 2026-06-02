#!/usr/bin/env python3
"""
Update the DataStoreEvoluation.pptx slide to add version steps for
7.5.0, 7.5.1, 7.5.2, 7.5.3, and 7.6.0 with Data Store-specific features.
"""

from pptx import Presentation
from pptx.util import Emu, Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

INPUT_FILE = "DataStoreEvoluation.pptx"
OUTPUT_FILE = "DataStoreEvoluation.pptx"

# Data Store features per version (only DS-related features)
VERSION_FEATURES = [
    {
        "version": "7.5.0",
        "features": [
            "Data Store Backup",
            "NVM on Data Store",
            "Zeek Detections",
        ]
    },
    {
        "version": "7.5.1",
        "features": [
            "FC VE Storage Increase",
            "Report Scheduling",
            "M4 End of Support",
        ]
    },
    {
        "version": "7.5.2",
        "features": [
            "DS Certificate Mgmt",
            "Zeek Telemetry",
            "Alerts View (Analytics)",
        ]
    },
    {
        "version": "7.5.3",
        "features": [
            "Inter-Data Node Encryption",
            "DS Database Password Policy",
            "SSH Streamlined for DNs",
        ]
    },
    {
        "version": "7.6.0",
        "features": [
            "M8 HW Support",
            "IPv6 for Data Nodes",
            "Enhanced DS Cert Mgmt",
            "Dual Stack DN Sync",
        ]
    },
]


def add_version_textbox(slide, left, top, width, height, version, features,
                        is_current=False):
    """Add a version text box to the slide matching the existing style."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True

    # Version number paragraph
    p_ver = tf.paragraphs[0]
    p_ver.alignment = PP_ALIGN.LEFT
    run_ver = p_ver.add_run()
    run_ver.text = version
    if is_current:
        run_ver.font.size = Pt(21.3)  # ~270891 EMU like 7.4.2
        run_ver.font.bold = True
        run_ver.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    else:
        run_ver.font.size = Pt(20)  # ~254000 EMU like existing versions
        run_ver.font.bold = False
        run_ver.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    # Feature lines
    for feat in features:
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = feat
        run.font.size = Pt(13.33)  # ~169291 EMU like existing
        run.font.bold = False
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    return txBox


def main():
    prs = Presentation(INPUT_FILE)
    slide = prs.slides[0]

    # Current layout analysis:
    # The timeline goes from bottom-left to upper-right
    # 7.3.0: L=421378,  T=4956992  (bottom-left)
    # 7.3.1: L=1925175, T=4285097
    # 7.3.2: L=3890981, T=3329343
    # 7.4.0: L=5838317, T=2407114
    # 7.4.1: L=7739873, T=1914413
    # 7.4.2: L=9474201, T=566981   (upper-right, highlighted)
    #
    # The slide is 13.33" x 7.50" (12192000 x 6858000 EMU)
    #
    # We need to add 5 more versions. The current slide won't fit them
    # in the same row, so we'll continue the timeline extending rightward
    # by making the slide wider, or we can scale down and reposition.
    #
    # Better approach: extend the slide width to accommodate the new versions.
    # Each version box is ~1965807 wide with ~1800000 spacing between left edges.
    # Let's extend the slide and continue the diagonal timeline.

    # Calculate spacing from existing boxes
    # Left positions: 421378, 1925175, 3890981, 5838317, 7739873, 9474201
    # Avg spacing: ~1810000 EMU between each
    # Top positions go up by ~500000-900000 per step

    # Strategy: Since we're adding 5 more, extend the slide width
    # New versions will continue right from 7.4.2
    # But 7.4.2 is already at the top - so we need to shift the pattern

    # Alternative: Add a second row below, going left to right
    # This is cleaner for the existing slide layout.
    # Place 7.5.0-7.6.0 in a row below the staircase.

    # Actually, looking at the design more carefully, the staircase goes up
    # representing evolution. Let's continue the upward theme but extend
    # the slide width.

    # Current slide width: 12192000 EMU (13.33")
    # We need ~5 more positions at ~1900000 spacing = ~9500000 more
    # New width: ~21700000 EMU (~23.75")
    # This is a widescreen-plus format that PowerPoint supports.

    # Extend slide width
    new_width = 24000000  # ~26.25 inches - plenty of room
    prs.slide_width = new_width

    # Extend the freeform/arrow shape and picture if needed
    # We'll position the new boxes continuing the diagonal

    # Starting from 7.4.2 position: L=9474201, T=566981
    # We'll continue stepping right, but since we're near the top,
    # we'll step slightly down or keep at same level

    # For the new versions, continue rightward at similar heights
    # Create a "second tier" of the staircase going right
    box_width = 2100000    # slightly wider than existing (1965807)
    box_height = 1700000   # enough for version + 3-4 features
    h_spacing = 2200000    # horizontal spacing between boxes

    # Starting position for new boxes
    start_left = 9474201 + h_spacing  # after 7.4.2
    # Step down slightly for each to create a gentle downward slope
    # (representing the timeline continuing)
    base_top = 700000

    for i, ver_info in enumerate(VERSION_FEATURES):
        left = start_left + (i * h_spacing)
        # Slight stagger - keep relatively flat
        top = base_top + (i * 150000)

        is_current = (ver_info["version"] == "7.6.0")
        add_version_textbox(
            slide, left, top, box_width, box_height,
            ver_info["version"], ver_info["features"],
            is_current=is_current
        )

    prs.save(OUTPUT_FILE)
    print(f"Updated presentation saved to: {OUTPUT_FILE}")
    print(f"New slide width: {new_width} EMU ({Emu(new_width).inches:.1f} inches)")
    print(f"\nVersions added:")
    for v in VERSION_FEATURES:
        print(f"  {v['version']}: {', '.join(v['features'])}")


if __name__ == "__main__":
    main()
