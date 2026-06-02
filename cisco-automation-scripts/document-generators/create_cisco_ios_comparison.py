#!/usr/bin/env python3
"""
Create a Word document comparing Cisco IOS versions
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_ios_comparison_doc():
    """Create a Word document with Cisco IOS version comparisons"""
    
    doc = Document()
    
    # Title
    title = doc.add_heading('Cisco IOS Versions Comparison', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # IOS Classic
    doc.add_heading('Cisco IOS (Classic/Traditional)', level=1)
    doc.add_paragraph('Platform: Older routers and switches (2960, 3560, etc.)', style='List Bullet')
    doc.add_paragraph('Architecture: Monolithic - single process running all features', style='List Bullet')
    doc.add_paragraph('Memory: Single shared memory space', style='List Bullet')
    doc.add_paragraph('Use Case: Small to medium enterprise networks', style='List Bullet')
    doc.add_paragraph('Status: Legacy, being phased out', style='List Bullet')
    
    # IOS XE
    doc.add_heading('Cisco IOS XE', level=1)
    doc.add_paragraph('Platform: Modern enterprise routers/switches (Catalyst 9000 series, ISR 4000, ASR 1000)', style='List Bullet')
    doc.add_paragraph('Architecture: Linux-based with modular daemon processes', style='List Bullet')
    
    doc.add_paragraph('Key Features:', style='List Bullet')
    doc.add_paragraph('Separates control plane from data plane', style='List Bullet 2')
    doc.add_paragraph("More stable (one process crash doesn't bring down the system)", style='List Bullet 2')
    doc.add_paragraph('Supports modern features like APIs, NETCONF, RESTCONF, gRPC', style='List Bullet 2')
    doc.add_paragraph('Runs on x86 hardware', style='List Bullet 2')
    
    doc.add_paragraph('Use Case: Enterprise campus, branch, WAN routing', style='List Bullet')
    
    # IOS XR
    doc.add_heading('Cisco IOS XR', level=1)
    doc.add_paragraph('Platform: Service provider routers (NCS, ASR 9000, 8000 series)', style='List Bullet')
    doc.add_paragraph('Architecture: Fully modular, microkernel-based', style='List Bullet')
    
    doc.add_paragraph('Key Features:', style='List Bullet')
    doc.add_paragraph('Designed for carrier-grade reliability (5 nines uptime)', style='List Bullet 2')
    doc.add_paragraph('In-Service Software Upgrades (ISSU)', style='List Bullet 2')
    doc.add_paragraph('Massive scale (millions of routes)', style='List Bullet 2')
    doc.add_paragraph('Process isolation and restartability', style='List Bullet 2')
    
    doc.add_paragraph('Use Case: Service provider core/edge, large-scale routing', style='List Bullet')
    
    # NX-OS
    doc.add_heading('Cisco NX-OS', level=1)
    doc.add_paragraph('Platform: Data center switches (Nexus series)', style='List Bullet')
    doc.add_paragraph('Architecture: Linux-based, modular', style='List Bullet')
    
    doc.add_paragraph('Key Features:', style='List Bullet')
    doc.add_paragraph('Virtual Device Contexts (VDCs) - virtualization', style='List Bullet 2')
    doc.add_paragraph('Optimized for data center features (VXLAN, FabricPath)', style='List Bullet 2')
    doc.add_paragraph('High-density 10/25/40/100G ports', style='List Bullet 2')
    
    doc.add_paragraph('Use Case: Data center networking', style='List Bullet')
    
    # Comparison Table
    doc.add_page_break()
    doc.add_heading('Key Differences Summary', level=1)
    
    # Create table
    table = doc.add_table(rows=7, cols=5)
    table.style = 'Light Grid Accent 1'
    
    # Header row
    headers = ['Feature', 'IOS', 'IOS XE', 'IOS XR', 'NX-OS']
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        cell.paragraphs[0].runs[0].font.bold = True
    
    # Data rows
    data = [
        ['Architecture', 'Monolithic', 'Linux + Modular', 'Microkernel', 'Linux + Modular'],
        ['In-Service Updates', 'No', 'Limited', 'Yes (ISSU)', 'Yes'],
        ['API Support', 'Minimal', 'Full', 'Full', 'Full'],
        ['Target Market', 'SMB Enterprise', 'Enterprise', 'Service Provider', 'Data Center'],
        ['Scalability', 'Low', 'Medium', 'Very High', 'High'],
        ['CLI Style', 'Classic', 'Classic (compatible)', 'XR-specific', 'NX-specific']
    ]
    
    for row_idx, row_data in enumerate(data, start=1):
        for col_idx, cell_data in enumerate(row_data):
            table.rows[row_idx].cells[col_idx].text = cell_data
    
    # Summary
    doc.add_paragraph()
    doc.add_heading('Evolution Path', level=1)
    summary = doc.add_paragraph()
    summary.add_run('Classic IOS → IOS XE').bold = True
    summary.add_run(' (enterprise evolution)')
    
    summary2 = doc.add_paragraph()
    summary2.add_run('Separate branches: ')
    summary2.add_run('IOS XR').bold = True
    summary2.add_run(' (carrier) and ')
    summary2.add_run('NX-OS').bold = True
    summary2.add_run(' (data center) based on different requirements.')
    
    # Save document
    filename = 'Cisco_IOS_Versions_Comparison.docx'
    doc.save(filename)
    print(f"✓ Document created successfully: {filename}")
    
    return filename

if __name__ == '__main__':
    create_ios_comparison_doc()
