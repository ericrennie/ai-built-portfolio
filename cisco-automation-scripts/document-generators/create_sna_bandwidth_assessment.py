#!/usr/bin/env python3
"""
SNA Bandwidth Assessment Excel Generator
Exports the Cisco SNA end-to-end bandwidth framework to a formatted spreadsheet.
"""

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter
from openpyxl.styles.numbers import FORMAT_NUMBER_COMMA_SEPARATED1

# ── Color palette (Cisco-ish) ────────────────────────────────────────────────
CISCO_BLUE   = "00467F"
CISCO_TEAL   = "00BCEB"
HEADER_GRAY  = "D9D9D9"
LIGHT_BLUE   = "DEEAF1"
LIGHT_GREEN  = "E2EFDA"
LIGHT_YELLOW = "FFF2CC"
LIGHT_ORANGE = "FCE4D6"
LIGHT_PURPLE = "EAD1DC"
WHITE        = "FFFFFF"
DARK_TEXT    = "1F3864"

def header_font(size=11, bold=True, color=WHITE):
    return Font(name="Calibri", size=size, bold=bold, color=color)

def body_font(size=10, bold=False, color="000000"):
    return Font(name="Calibri", size=size, bold=bold, color=color)

def fill(hex_color):
    return PatternFill("solid", fgColor=hex_color)

def center():
    return Alignment(horizontal="center", vertical="center", wrap_text=True)

def left():
    return Alignment(horizontal="left", vertical="center", wrap_text=True)

def thin_border():
    s = Side(style="thin", color="AAAAAA")
    return Border(left=s, right=s, top=s, bottom=s)

def set_col_width(ws, col_letter, width):
    ws.column_dimensions[col_letter].width = width

def merge_header(ws, cell_range, text, bg=CISCO_BLUE, fg=WHITE, size=12):
    ws.merge_cells(cell_range)
    top_left = ws[cell_range.split(":")[0]]
    top_left.value = text
    top_left.font = header_font(size=size, color=fg)
    top_left.fill = fill(bg)
    top_left.alignment = center()

def write_row(ws, row, values, bg=None, bold=False, center_cols=None, fmt=None):
    """Write a list of values starting at column A for the given row."""
    for col_idx, val in enumerate(values, start=1):
        cell = ws.cell(row=row, column=col_idx, value=val)
        cell.font = body_font(bold=bold)
        cell.border = thin_border()
        if bg:
            cell.fill = fill(bg)
        if center_cols and col_idx in center_cols:
            cell.alignment = center()
        else:
            cell.alignment = left()
        if fmt and col_idx in fmt:
            cell.number_format = fmt[col_idx]


# ════════════════════════════════════════════════════════════════════════════
# Sheet 1 — Overview & Architecture
# ════════════════════════════════════════════════════════════════════════════
def build_overview(wb):
    ws = wb.create_sheet("Overview & Architecture")
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 36

    # Title
    merge_header(ws, "A1:G1",
                 "Cisco Secure Network Analytics — End-to-End Bandwidth Assessment",
                 bg=CISCO_BLUE, size=14)

    # Sub-title
    ws.merge_cells("A2:G2")
    c = ws["A2"]
    c.value = "Comprehensive bandwidth framework covering all SNA solution segments"
    c.font = body_font(size=10, color=DARK_TEXT)
    c.fill = fill(LIGHT_BLUE)
    c.alignment = center()
    ws.row_dimensions[2].height = 20

    ws.append([])  # blank row 3

    # Architecture diagram (text-based)
    merge_header(ws, "A4:G4", "SNA Data Flow Architecture", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[4].height = 22

    arch_rows = [
        ["Flow (left to right)", "Network Devices", "→", "CTB (optional)", "→", "Flow Collector(s)", "→ DS Cluster"],
        ["Processing applied",   "Generate raw\nNetFlow/IPFIX",
         "",
         "Dedup, filter,\nrate-limit",
         "",
         "Dedup + stitch\n+ normalize",
         "Store, index,\nreplicate"],
        ["Bandwidth profile",    "Source",
         "",
         "50–80% of raw",
         "",
         "25–45% of FC\ninput",
         "Per-node full\nwrite stream"],
    ]
    row_colors = [HEADER_GRAY, LIGHT_BLUE, LIGHT_YELLOW]
    for i, (arch_row, col) in enumerate(zip(arch_rows, row_colors), start=5):
        write_row(ws, i, arch_row, bg=col, bold=(i == 5), center_cols={2,3,4,5,6,7})
        ws.row_dimensions[i].height = 32

    ws.append([])  # blank

    # Segment summary table
    merge_header(ws, "A9:G9", "Bandwidth Segment Summary", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[9].height = 22

    seg_headers = ["Segment", "From", "To", "Protocol/Port",
                   "Reduction vs Upstream", "Min Link", "Recommended Link"]
    write_row(ws, 10, seg_headers, bg=HEADER_GRAY, bold=True, center_cols=set(range(1,8)))
    ws.row_dimensions[10].height = 22

    segments = [
        ["1 — Device → FC",     "Network Device",   "Flow Collector",  "UDP 2055 / 9995",  "Baseline (raw)",       "100 Mbps", "1 Gbps"],
        ["2 — CTB → FC",        "Telemetry Broker", "Flow Collector",  "UDP 2055",         "50–80% of raw",        "1 Gbps",   "10 Gbps"],
        ["3 — FC → DS",         "Flow Collector",   "Data Store",      "TCP (proprietary)","25–45% of FC input",   "1 Gbps",   "10 Gbps (>200K fps)"],
        ["4 — DS Cluster Replication","Data Store node","DS cluster peers","TCP (internal)", "N × FC→DS bandwidth","1 Gbps",   "10 Gbps"],
        ["5 — SMC ↔ DS",        "SMC / Analysts",   "Data Store",      "HTTPS / API",      "Query-driven (low)",   "100 Mbps", "1 Gbps"],
        ["6 — Mgmt Network",    "All SNA components","Management VLAN", "Various",          "N/A",                  "100 Mbps", "1 Gbps"],
    ]
    seg_colors = [LIGHT_BLUE, LIGHT_YELLOW, LIGHT_GREEN, LIGHT_ORANGE, LIGHT_PURPLE, LIGHT_BLUE]
    for i, (seg, col) in enumerate(zip(segments, seg_colors), start=11):
        write_row(ws, i, seg, bg=col, center_cols={4,5,6,7})
        ws.row_dimensions[i].height = 20

    # Column widths
    for col, w in zip("ABCDEFG", [26, 20, 20, 22, 26, 14, 28]):
        set_col_width(ws, col, w)


# ════════════════════════════════════════════════════════════════════════════
# Sheet 2 — Flow Format Reference
# ════════════════════════════════════════════════════════════════════════════
def build_flow_formats(wb):
    ws = wb.create_sheet("Flow Format Reference")
    ws.sheet_view.showGridLines = False

    merge_header(ws, "A1:F1", "Segment 1 — Flow Format Specifications (Network Device → FC)",
                 bg=CISCO_BLUE, size=13)
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:F2")
    c = ws["A2"]
    c.value = ("Raw NetFlow/IPFIX/sFlow bytes-per-record values used to calculate device→FC bandwidth. "
               "Add ~5–10% for UDP/IP/Ethernet framing.")
    c.font = body_font(size=9, color=DARK_TEXT)
    c.fill = fill(LIGHT_BLUE)
    c.alignment = left()
    ws.row_dimensions[2].height = 18

    ws.append([])

    hdrs = ["Format", "Bytes / Record", "Record Size Notes", "Use Case", "SNA Support", "Relative BW vs v5"]
    write_row(ws, 4, hdrs, bg=HEADER_GRAY, bold=True, center_cols={2,5,6})
    ws.row_dimensions[4].height = 22

    rows = [
        ["NetFlow v5",  48,  "Fixed 48 bytes — most predictable", "Legacy routers/switches", "Yes", "1.0× (baseline)"],
        ["NetFlow v7",  52,  "Fixed 52 bytes — Catalyst switches", "Catalyst layer-2 devices", "Yes", "1.1×"],
        ["NetFlow v9", 150,  "Variable 100–200 bytes (avg 150) — template-based", "Modern IOS/IOS-XE/NX-OS", "Yes (preferred)", "3.1×"],
        ["IPFIX",      150,  "Variable 100–200 bytes (avg 150) — IETF standard", "IOS-XE, FTD, Stealthwatch", "Yes (preferred)", "3.1×"],
        ["sFlow",      300,  "Variable 200–400 bytes (avg 300) — packet sampling", "Non-Cisco, data center switches", "Limited", "6.3×"],
    ]
    row_colors = [LIGHT_BLUE, LIGHT_BLUE, LIGHT_GREEN, LIGHT_GREEN, LIGHT_YELLOW]
    for i, (r, col) in enumerate(zip(rows, row_colors), start=5):
        write_row(ws, i, r, bg=col, center_cols={2,5,6})
        ws.row_dimensions[i].height = 22

    ws.append([])

    # Formula section
    merge_header(ws, "A11:F11", "Bandwidth Formula — Device to FC", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[11].height = 22

    formula_rows = [
        ["Bandwidth (bps)",  "=",  "Flow Rate (fps)  ×  Bytes/Record  ×  8"],
        ["Bandwidth (Mbps)", "=",  "Bandwidth (bps)  ÷  1,000,000"],
        ["With framing OH",  "≈",  "Bandwidth (Mbps)  ×  1.07  (adds ~7% UDP/IP/Eth overhead)"],
    ]
    for i, fr in enumerate(formula_rows, start=12):
        ws.merge_cells(f"C{i}:F{i}")
        write_row(ws, i, [fr[0], fr[1], fr[2]], bg=WHITE, bold=False, center_cols={2})
        ws.row_dimensions[i].height = 20
        ws.cell(row=i, column=3).font = Font(name="Courier New", size=10)

    for col, w in zip("ABCDEF", [18, 6, 40, 28, 14, 22]):
        set_col_width(ws, col, w)


# ════════════════════════════════════════════════════════════════════════════
# Sheet 3 — FC to DS Calculation
# ════════════════════════════════════════════════════════════════════════════
def build_fc_ds(wb):
    ws = wb.create_sheet("FC to DS Calculation")
    ws.sheet_view.showGridLines = False

    merge_header(ws, "A1:G1",
                 "Segment 3 — Flow Collector to Data Store Bandwidth",
                 bg=CISCO_BLUE, size=13)
    ws.row_dimensions[1].height = 30

    # ── Processing reduction table ───────────────────────────────────────
    ws.append([])
    merge_header(ws, "A3:G3", "FC Processing Reduction Factors", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[3].height = 22

    proc_hdrs = ["Processing Step", "What It Does", "Typical Reduction", "Low Estimate", "High Estimate",
                 "Depends On", "Notes"]
    write_row(ws, 4, proc_hdrs, bg=HEADER_GRAY, bold=True, center_cols={3,4,5})
    ws.row_dimensions[4].height = 22

    proc_rows = [
        ["Deduplication",
         "Removes duplicate flow records exported from multiple observation points for the same flow",
         "30–50%", "30%", "50%",
         "Network topology, redundant export paths",
         "Higher dedup ratio when exporters see the same traffic from multiple vantage points"],
        ["Flow Stitching",
         "Merges unidirectional (ingress + egress) flow records into a single bidirectional conversation",
         "30–40%", "30%", "40%",
         "Percentage of symmetric (bidirectional) flows",
         "Most TCP flows are bidirectional; UDP/ICMP may be lower"],
        ["Normalization / Optimization",
         "Standardizes fields across different NetFlow versions; removes redundant template data",
         "10–15%", "10%", "15%",
         "Mix of NetFlow versions in environment",
         "Primarily reduces overhead from repeated template records in v9/IPFIX"],
        ["Net combined reduction",
         "Dedup × stitch × normalization applied cumulatively",
         "55–75%", "55%", "75%",
         "All of the above",
         "Conservative planning: use 55% reduction (i.e. multiply raw FC input by 0.45)"],
    ]
    proc_colors = [LIGHT_BLUE, LIGHT_GREEN, LIGHT_YELLOW, LIGHT_ORANGE]
    for i, (r, col) in enumerate(zip(proc_rows, proc_colors), start=5):
        write_row(ws, i, r, bg=col, center_cols={3,4,5})
        ws.row_dimensions[i].height = 38

    # ── Rule of thumb ────────────────────────────────────────────────────
    ws.append([])
    merge_header(ws, "A10:G10", "Cisco Sizing Rule of Thumb — FC to DS", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[10].height = 22

    rot_hdrs = ["Metric", "Value", "Unit", "Notes", "", "", ""]
    write_row(ws, 11, rot_hdrs, bg=HEADER_GRAY, bold=True)
    ws.row_dimensions[11].height = 20

    rot_rows = [
        ["DS ingestion rate",       "0.5 – 1.0",  "Mbps per 10,000 fps",
         "For IPFIX/NFv9 input at FC; use 1.0 Mbps for conservative sizing", "", "", ""],
        ["FC→DS reduction factor",  "0.25 – 0.45", "multiplier of FC input BW",
         "Apply to the raw FC ingestion bandwidth calculated in Sheet 2", "", "", ""],
        ["Internal DS record size", "100 – 120",   "bytes",
         "Cisco SNA proprietary format (compressed, normalized)", "", "", ""],
        ["Burst headroom",          "+20 – 30%",   "above calculated average",
         "Always add headroom for peak traffic and conversation explosions", "", "", ""],
    ]
    rot_colors = [LIGHT_BLUE, LIGHT_GREEN, LIGHT_BLUE, LIGHT_YELLOW]
    for i, (r, col) in enumerate(zip(rot_rows, rot_colors), start=12):
        write_row(ws, i, r, bg=col)
        ws.row_dimensions[i].height = 28

    # ── Worked example ───────────────────────────────────────────────────
    ws.append([])
    merge_header(ws, "A17:G17", "Worked Example — 100,000 fps IPFIX Input", bg=CISCO_BLUE, size=11)
    ws.row_dimensions[17].height = 22

    ex_rows = [
        ["Step", "Description", "Formula / Value", "Result", "", "", ""],
        ["1", "Raw FPS at FC input",              "Given",                       "100,000 fps", "", "", ""],
        ["2", "Bytes per record (IPFIX avg)",     "150 bytes",                   "150 B/flow", "", "", ""],
        ["3", "Raw FC ingestion bandwidth",       "100,000 × 150 × 8 / 1,000,000", "120 Mbps", "", "", ""],
        ["4", "Dedup + stitch factor (moderate)", "0.40",                        "×0.40", "", "", ""],
        ["5", "Processed FPS sent to DS",         "100,000 × 0.40",              "40,000 fps", "", "", ""],
        ["6", "DS internal record size",          "110 bytes",                   "110 B/flow", "", "", ""],
        ["7", "FC → DS bandwidth",                "40,000 × 110 × 8 / 1,000,000","35.2 Mbps", "", "", ""],
        ["8", "Add 25% burst headroom",           "35.2 × 1.25",                 "44 Mbps", "", "", ""],
        ["9", "Recommended link",                 "Round up to next tier",       "1 Gbps dedicated", "", "", ""],
    ]
    ex_colors = [HEADER_GRAY] + [LIGHT_BLUE if i % 2 == 0 else WHITE for i in range(9)]
    for i, (r, col) in enumerate(zip(ex_rows, ex_colors), start=18):
        write_row(ws, i, r, bg=col, bold=(i == 18))
        ws.row_dimensions[i].height = 22

    for col, w in zip("ABCDEFG", [28, 46, 38, 22, 4, 4, 4]):
        set_col_width(ws, col, w)


# ════════════════════════════════════════════════════════════════════════════
# Sheet 4 — DS Cluster Sizing
# ════════════════════════════════════════════════════════════════════════════
def build_ds_cluster(wb):
    ws = wb.create_sheet("DS Cluster Sizing")
    ws.sheet_view.showGridLines = False

    merge_header(ws, "A1:F1",
                 "Segment 4 — Data Store Cluster Bandwidth & Replication",
                 bg=CISCO_BLUE, size=13)
    ws.row_dimensions[1].height = 30

    ws.append([])

    # Cluster topology
    merge_header(ws, "A3:F3", "DS Cluster Topology Options", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[3].height = 22

    topo_hdrs = ["DS Nodes", "Architecture", "FC→DS Write Target",
                 "Total DS Ingest BW", "Min Inter-DS Link", "Notes"]
    write_row(ws, 4, topo_hdrs, bg=HEADER_GRAY, bold=True, center_cols={1,3,4,5})
    ws.row_dimensions[4].height = 22

    topo_rows = [
        [1,  "Single DS node (small)",    "All data to 1 node",
         "= FC→DS BW",           "N/A",     "Dev/lab only; no HA"],
        [2,  "2-node cluster",            "Each node gets full write stream",
         "= FC→DS × 2",          "1 Gbps",  "Basic HA; doubles write capacity"],
        [3,  "3-node cluster (common)",   "Each node gets full write stream",
         "= FC→DS × 3",          "10 Gbps", "Recommended production minimum"],
        [5,  "5-node cluster (maximum)",  "Each node gets full write stream",
         "= FC→DS × 5",          "10 Gbps", "Large enterprise / high fps deployments"],
    ]
    topo_colors = [LIGHT_YELLOW, LIGHT_BLUE, LIGHT_GREEN, LIGHT_ORANGE]
    for i, (r, col) in enumerate(zip(topo_rows, topo_colors), start=5):
        write_row(ws, i, r, bg=col, center_cols={1,3,4,5})
        ws.row_dimensions[i].height = 24

    ws.append([])

    # Key notes
    merge_header(ws, "A10:F10", "Key Design Considerations", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[10].height = 22

    notes = [
        ["Each DS node receives the FULL write stream from every FC — not a shard."],
        ["Plan FC → DS bandwidth per FC, then multiply by total number of FCs feeding the DS cluster."],
        ["DS nodes should be on a dedicated 10 Gbps segment isolated from production user traffic."],
        ["For >200,000 fps aggregate, 10 Gbps links between FC and DS are strongly recommended."],
        ["SMC queries fan out to all DS nodes simultaneously — query bandwidth scales with node count."],
    ]
    note_colors = [LIGHT_BLUE, LIGHT_YELLOW, LIGHT_GREEN, LIGHT_ORANGE, LIGHT_PURPLE]
    for i, (note, col) in enumerate(zip(notes, note_colors), start=11):
        ws.merge_cells(f"A{i}:F{i}")
        c = ws.cell(row=i, column=1, value=note[0])
        c.font = body_font(size=10)
        c.fill = fill(col)
        c.alignment = left()
        c.border = thin_border()
        ws.row_dimensions[i].height = 22

    for col, w in zip("ABCDEF", [12, 30, 30, 22, 18, 40]):
        set_col_width(ws, col, w)


# ════════════════════════════════════════════════════════════════════════════
# Sheet 5 — Bandwidth Calculator (interactive)
# ════════════════════════════════════════════════════════════════════════════
def build_calculator(wb):
    ws = wb.create_sheet("Bandwidth Calculator")
    ws.sheet_view.showGridLines = False

    merge_header(ws, "A1:E1",
                 "SNA Bandwidth Calculator — Fill Yellow Cells",
                 bg=CISCO_BLUE, size=13)
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:E2")
    c = ws["A2"]
    c.value = "Enter values in yellow cells. Results update automatically via Excel formulas."
    c.font = body_font(size=9, color=DARK_TEXT)
    c.fill = fill(LIGHT_BLUE)
    c.alignment = center()
    ws.row_dimensions[2].height = 18

    input_fill  = fill("FFFF99")   # bright yellow for input cells
    result_fill = fill(LIGHT_GREEN)

    def section(row, title, bg=CISCO_TEAL):
        ws.merge_cells(f"A{row}:E{row}")
        c = ws.cell(row=row, column=1, value=title)
        c.font   = header_font(size=11, color="000000")
        c.fill   = fill(bg)
        c.alignment = center()
        ws.row_dimensions[row].height = 22

    def label_input(row, label, default_val, unit="", hint=""):
        ws.cell(row=row, column=1, value=label).font    = body_font(bold=True)
        ws.cell(row=row, column=1).alignment            = left()
        ws.cell(row=row, column=1).fill                 = fill(HEADER_GRAY)
        ws.cell(row=row, column=1).border               = thin_border()

        inp = ws.cell(row=row, column=2, value=default_val)
        inp.fill   = input_fill
        inp.border = thin_border()
        inp.alignment = center()
        inp.font   = body_font(bold=True)

        ws.cell(row=row, column=3, value=unit).font      = body_font()
        ws.cell(row=row, column=3).alignment             = left()
        ws.cell(row=row, column=3).border                = thin_border()

        ws.merge_cells(f"D{row}:E{row}")
        ws.cell(row=row, column=4, value=hint).font      = body_font(size=9, color="555555")
        ws.cell(row=row, column=4).alignment             = left()
        ws.cell(row=row, column=4).border                = thin_border()

        ws.row_dimensions[row].height = 20

    def result_row(row, label, formula, unit=""):
        ws.cell(row=row, column=1, value=label).font     = body_font(bold=True)
        ws.cell(row=row, column=1).alignment             = left()
        ws.cell(row=row, column=1).fill                  = result_fill
        ws.cell(row=row, column=1).border                = thin_border()

        res = ws.cell(row=row, column=2, value=formula)
        res.fill   = result_fill
        res.border = thin_border()
        res.alignment = center()
        res.number_format = "#,##0.00"

        ws.cell(row=row, column=3, value=unit).font      = body_font()
        ws.cell(row=row, column=3).alignment             = left()
        ws.cell(row=row, column=3).border                = thin_border()
        ws.merge_cells(f"D{row}:E{row}")
        ws.cell(row=row, column=4).border                = thin_border()

        ws.row_dimensions[row].height = 20

    # ── SECTION A: Inputs ────────────────────────────────────────────────
    section(4, "INPUTS — Network Device to Flow Collector")
    label_input(5,  "Raw Flow Rate at FC",    100000, "fps",
                "Total flows per second ingested by the FC")
    label_input(6,  "Flow Format (bytes/rec)", 150,   "bytes",
                "v5=48, v7=52, v9/IPFIX=150 (avg), sFlow=300")
    label_input(7,  "Framing overhead",        1.07,  "multiplier",
                "UDP/IP/Eth overhead (~7%); use 1.07")

    # ── SECTION B: Device→FC result ─────────────────────────────────────
    section(9, "RESULTS — Device to FC Bandwidth", bg="4472C4")
    result_row(10, "Raw FC ingestion bandwidth",
               "=B5*B6*8/1000000",             "Mbps")
    result_row(11, "With framing overhead",
               "=B10*B7",                       "Mbps")
    result_row(12, "Daily data volume (raw)",
               "=B10/8*86400/1073741824",       "GB/day")

    ws.append([])

    # ── SECTION C: FC processing ─────────────────────────────────────────
    section(14, "INPUTS — FC Processing (Dedup + Stitch + Normalize)")
    label_input(15, "Dedup reduction factor",   0.40,  "multiplier",
                "0.30–0.50; use 0.40 for moderate dedup")
    label_input(16, "Stitch reduction factor",  0.65,  "multiplier",
                "0.60–0.70; use 0.65 for typical bidirectional mix")
    label_input(17, "Normalization factor",     0.90,  "multiplier",
                "0.85–0.90; removes redundant template overhead")
    label_input(18, "DS internal record size",  110,   "bytes",
                "Cisco internal format ~100–120 bytes")
    label_input(19, "Burst headroom multiplier",1.25,  "multiplier",
                "1.20–1.30; accounts for peak traffic bursts")

    section(21, "RESULTS — FC to Data Store Bandwidth", bg="4472C4")
    result_row(22, "Combined reduction factor",
               "=B15*B16*B17",                  "multiplier")
    result_row(23, "Processed FPS sent to DS",
               "=B5*B22",                        "fps")
    result_row(24, "FC → DS bandwidth (avg)",
               "=B23*B18*8/1000000",             "Mbps")
    result_row(25, "FC → DS with burst headroom",
               "=B24*B19",                       "Mbps")

    ws.append([])

    # ── SECTION D: DS cluster ────────────────────────────────────────────
    section(27, "INPUTS — Data Store Cluster")
    label_input(28, "Number of DS nodes",    3,   "nodes",
                "SNA supports 1–5 DS nodes; 3 is common")
    label_input(29, "Number of FCs feeding DS", 1, "FCs",
                "Total Flow Collectors writing to this DS cluster")

    section(31, "RESULTS — Total DS Cluster Ingestion", bg="4472C4")
    result_row(32, "Total DS ingestion (all nodes)",
               "=B25*B28*B29",                  "Mbps")
    result_row(33, "Per DS-node ingestion",
               "=B25*B29",                       "Mbps")
    result_row(34, "Recommended DS link tier",
               "=IF(B32<500,\"1 Gbps\",IF(B32<5000,\"10 Gbps\",\"25 Gbps+\"))",
               "")
    ws.cell(row=34, column=2).number_format = "@"

    # Column widths
    for col, w in zip("ABCDE", [38, 16, 14, 40, 6]):
        set_col_width(ws, col, w)


# ════════════════════════════════════════════════════════════════════════════
# Sheet 6 — Link Sizing Guide
# ════════════════════════════════════════════════════════════════════════════
def build_link_sizing(wb):
    ws = wb.create_sheet("Link Sizing Guide")
    ws.sheet_view.showGridLines = False

    merge_header(ws, "A1:G1",
                 "Recommended Link Sizing — All SNA Segments",
                 bg=CISCO_BLUE, size=13)
    ws.row_dimensions[1].height = 30

    ws.append([])

    # Full sizing table
    merge_header(ws, "A3:G3", "Link Sizing by Segment and Deployment Scale",
                 bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[3].height = 22

    sz_hdrs = ["Segment", "Small (<50K fps)", "Medium (50–200K fps)",
               "Large (200K–500K fps)", "Enterprise (>500K fps)", "Protocol", "Port(s)"]
    write_row(ws, 4, sz_hdrs, bg=HEADER_GRAY, bold=True, center_cols=set(range(1,8)))
    ws.row_dimensions[4].height = 22

    sz_rows = [
        ["Network Devices → FC",   "100 Mbps", "1 Gbps",  "1 Gbps",   "10 Gbps",  "UDP",  "2055, 9995, 6343"],
        ["CTB → FC",               "1 Gbps",   "1 Gbps",  "10 Gbps",  "10 Gbps",  "UDP",  "2055"],
        ["FC → Data Store",        "1 Gbps",   "1 Gbps",  "10 Gbps",  "10 Gbps",  "TCP",  "Proprietary"],
        ["DS node ↔ DS node",      "1 Gbps",   "10 Gbps", "10 Gbps",  "25 Gbps+", "TCP",  "Internal"],
        ["SMC ↔ DS (queries)",     "100 Mbps", "1 Gbps",  "1 Gbps",   "10 Gbps",  "HTTPS","443"],
        ["Management network",     "100 Mbps", "1 Gbps",  "1 Gbps",   "1 Gbps",   "Various","22, 443, 514"],
    ]
    row_colors = [LIGHT_BLUE, LIGHT_YELLOW, LIGHT_GREEN, LIGHT_ORANGE, LIGHT_PURPLE, LIGHT_BLUE]
    for i, (r, col) in enumerate(zip(sz_rows, row_colors), start=5):
        write_row(ws, i, r, bg=col, center_cols=set(range(2,8)))
        ws.row_dimensions[i].height = 22

    ws.append([])

    # Best practices
    merge_header(ws, "A12:G12", "Network Design Best Practices", bg=CISCO_TEAL, fg="000000", size=11)
    ws.row_dimensions[12].height = 22

    bp_rows = [
        ["QoS",           "Mark NetFlow exports as AF11/CS1 (lower priority than production traffic) on device-to-FC links."],
        ["Dedicated VLAN", "Place all SNA appliances (FC, DS, SMC) on a dedicated management/out-of-band VLAN."],
        ["Sampling",      "On 10G+ uplinks, use 1:1000 or 1:100 sampling to limit raw FPS at FC; adjust dedup factor accordingly."],
        ["Redundancy",    "Use dual-homed FCs and DS nodes with LACP/port-channel for HA on critical segments."],
        ["Monitoring",    "Set interface utilization alerts at 60% to trigger capacity review before saturation."],
        ["DS isolation",  "Never route production user traffic through the FC→DS or DS cluster segments."],
        ["Buffer headroom","Always provision FC→DS links at ≤50% sustained utilization to absorb bursts."],
    ]
    bp_hdrs = ["Topic", "Guidance"]
    write_row(ws, 13, bp_hdrs, bg=HEADER_GRAY, bold=True)
    ws.row_dimensions[13].height = 20

    bp_colors = [LIGHT_BLUE, LIGHT_GREEN, LIGHT_YELLOW, LIGHT_ORANGE, LIGHT_PURPLE, LIGHT_BLUE, LIGHT_GREEN]
    for i, (r, col) in enumerate(zip(bp_rows, bp_colors), start=14):
        ws.merge_cells(f"B{i}:G{i}")
        write_row(ws, i, r, bg=col)
        ws.row_dimensions[i].height = 28

    for col, w in zip("ABCDEFG", [28, 20, 18, 22, 24, 14, 22]):
        set_col_width(ws, col, w)


# ════════════════════════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════════════════════════
def main():
    wb = Workbook()
    wb.remove(wb.active)  # remove default empty sheet

    build_overview(wb)
    build_flow_formats(wb)
    build_fc_ds(wb)
    build_ds_cluster(wb)
    build_calculator(wb)
    build_link_sizing(wb)

    out_path = "/path/to/workspace/SNA_Bandwidth_Assessment.xlsx"
    wb.save(out_path)
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()
