#!/usr/bin/env python3
"""
Create a PowerPoint presentation summarizing Cisco Isovalent, Hypershield, and LiveProtect
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_title_slide(prs, title, subtitle):
    """Create a title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title_shape = slide.shapes.title
    subtitle_shape = slide.placeholders[1]
    
    title_shape.text = title
    subtitle_shape.text = subtitle
    
    # Style the title
    title_shape.text_frame.paragraphs[0].font.size = Pt(44)
    title_shape.text_frame.paragraphs[0].font.bold = True
    title_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 116, 200)  # Cisco blue

def create_content_slide(prs, title, content_points):
    """Create a content slide with bullet points"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title_shape = slide.shapes.title
    title_shape.text = title
    title_shape.text_frame.paragraphs[0].font.size = Pt(32)
    title_shape.text_frame.paragraphs[0].font.bold = True
    title_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 116, 200)
    
    body_shape = slide.placeholders[1]
    text_frame = body_shape.text_frame
    text_frame.clear()
    
    for point in content_points:
        p = text_frame.add_paragraph()
        p.text = point
        p.level = 0
        p.font.size = Pt(18)
        p.space_after = Pt(12)

def create_two_column_slide(prs, title, left_title, left_points, right_title, right_points):
    """Create a two-column slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # Blank layout
    
    # Add title
    left = Inches(0.5)
    top = Inches(0.5)
    width = Inches(9)
    height = Inches(0.8)
    
    title_box = slide.shapes.add_textbox(left, top, width, height)
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(32)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = RGBColor(0, 116, 200)
    
    # Left column
    left = Inches(0.5)
    top = Inches(1.5)
    width = Inches(4.5)
    height = Inches(5)
    
    left_box = slide.shapes.add_textbox(left, top, width, height)
    left_frame = left_box.text_frame
    left_frame.word_wrap = True
    
    # Add left title
    p = left_frame.paragraphs[0]
    p.text = left_title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0, 116, 200)
    p.space_after = Pt(12)
    
    # Add left points
    for point in left_points:
        p = left_frame.add_paragraph()
        p.text = "• " + point
        p.font.size = Pt(16)
        p.space_after = Pt(8)
    
    # Right column
    left = Inches(5.5)
    right_box = slide.shapes.add_textbox(left, top, width, height)
    right_frame = right_box.text_frame
    right_frame.word_wrap = True
    
    # Add right title
    p = right_frame.paragraphs[0]
    p.text = right_title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0, 116, 200)
    p.space_after = Pt(12)
    
    # Add right points
    for point in right_points:
        p = right_frame.add_paragraph()
        p.text = "• " + point
        p.font.size = Pt(16)
        p.space_after = Pt(8)

def main():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Title Slide
    create_title_slide(
        prs,
        "Cisco Security & Networking Solutions",
        "Isovalent, Hypershield & LiveProtect Overview"
    )
    
    # Overview Slide
    create_content_slide(
        prs,
        "Solution Overview",
        [
            "Isovalent: Cloud-native networking and security powered by eBPF and Cilium",
            "Hypershield: AI-powered autonomous security for distributed environments",
            "LiveProtect: Real-time threat detection and response for enterprise networks",
            "",
            "Together, these solutions provide comprehensive security across:",
            "  • Cloud-native and container environments",
            "  • Distributed data centers and endpoints",
            "  • Traditional enterprise networks"
        ]
    )
    
    # ====== ISOVALENT ======
    
    # Isovalent: Key Features
    create_content_slide(
        prs,
        "Cisco Isovalent: Key Features",
        [
            "eBPF-Powered Performance: Kernel-level networking without kernel modules",
            "Kubernetes Networking: Native CNI for seamless pod-to-pod communication",
            "Zero Trust Security: Identity-based network policies at Layer 3/4 and Layer 7",
            "Multi-Cloud Connectivity: Connect Kubernetes clusters across clouds and on-premises",
            "Deep Observability: Flow visibility, service maps, and real-time metrics",
            "API-Aware Security: HTTP, gRPC, Kafka protocol visibility and enforcement",
            "Service Mesh Capabilities: Sidecar-free service mesh with eBPF"
        ]
    )
    
    # Isovalent: Use Cases & Why Use It
    create_two_column_slide(
        prs,
        "Cisco Isovalent: Use Cases & Value",
        "Primary Use Cases",
        [
            "Kubernetes networking and security",
            "Multi-cloud cluster connectivity",
            "Zero trust microservices security",
            "Network observability and troubleshooting",
            "API gateway and service mesh",
            "Compliance and audit logging"
        ],
        "Why Use Isovalent?",
        [
            "Superior performance with eBPF",
            "No sidecar proxies needed",
            "Fine-grained API-level security",
            "Seamless multi-cloud networking",
            "Deep visibility without agents",
            "Open source foundation (Cilium)",
            "Reduced complexity and overhead"
        ]
    )
    
    # ====== HYPERSHIELD ======
    
    # Hypershield: Key Features
    create_content_slide(
        prs,
        "Cisco Hypershield: Key Features",
        [
            "AI-Driven Autonomous Security: Self-learning threat detection and response",
            "Distributed Security Enforcement: Protection at every node, workload, and endpoint",
            "Exploit Prevention: Proactive vulnerability shielding without patches",
            "Microsegmentation: Automatic policy creation and enforcement",
            "Zero-Day Protection: AI models detect novel attack patterns",
            "Cloud-Scale Performance: Designed for hyperscale distributed environments",
            "Integration with XDR: Unified threat intelligence and response platform"
        ]
    )
    
    # Hypershield: Use Cases & Why Use It
    create_two_column_slide(
        prs,
        "Cisco Hypershield: Use Cases & Value",
        "Primary Use Cases",
        [
            "Protecting distributed workloads",
            "Zero-day exploit prevention",
            "Autonomous threat response",
            "Data center microsegmentation",
            "Cloud and hybrid security",
            "Reducing attack surface",
            "Compliance automation"
        ],
        "Why Use Hypershield?",
        [
            "AI-powered autonomous protection",
            "Shields vulnerabilities instantly",
            "No manual policy creation needed",
            "Scales to millions of workloads",
            "Stops lateral movement",
            "Reduces security team workload",
            "Proactive vs. reactive security"
        ]
    )
    
    # ====== LIVEPROTECT ======
    
    # LiveProtect: Key Features
    create_content_slide(
        prs,
        "Cisco LiveProtect: Key Features",
        [
            "Real-Time Threat Detection: Continuous monitoring of network traffic and behavior",
            "Advanced Analytics: Machine learning for anomaly and threat detection",
            "Automated Response: Immediate containment and remediation actions",
            "Network Visibility: Complete visibility across on-premises and cloud",
            "Threat Intelligence Integration: Global threat feeds and Talos intelligence",
            "Forensics and Investigation: Historical data for incident analysis",
            "Compliance Reporting: Automated compliance monitoring and reporting"
        ]
    )
    
    # LiveProtect: Use Cases & Why Use It
    create_two_column_slide(
        prs,
        "Cisco LiveProtect: Use Cases & Value",
        "Primary Use Cases",
        [
            "Enterprise network monitoring",
            "Threat hunting and detection",
            "Incident response automation",
            "Compliance and audit support",
            "Insider threat detection",
            "Network forensics",
            "Security operations center (SOC)"
        ],
        "Why Use LiveProtect?",
        [
            "Real-time threat visibility",
            "Reduces mean time to detect (MTTD)",
            "Automated threat response",
            "Comprehensive network coverage",
            "Integrates with Cisco SecureX",
            "Reduces manual investigation time",
            "Improves security posture"
        ]
    )
    
    # Comparison and Integration Slide
    create_content_slide(
        prs,
        "Solution Comparison & Integration",
        [
            "Isovalent: Best for cloud-native/Kubernetes environments requiring high-performance networking",
            "Hypershield: Best for distributed environments needing autonomous, AI-driven protection",
            "LiveProtect: Best for enterprise networks requiring real-time monitoring and SOC operations",
            "",
            "Integration Benefits:",
            "  • Isovalent provides network telemetry to Hypershield and LiveProtect",
            "  • Hypershield enforces policies discovered by LiveProtect analytics",
            "  • All three integrate with Cisco SecureX for unified security orchestration"
        ]
    )
    
    # Deployment Scenarios
    create_two_column_slide(
        prs,
        "When to Deploy Each Solution",
        "Choose Isovalent If:",
        [
            "Running Kubernetes at scale",
            "Need multi-cloud connectivity",
            "Require API-level security",
            "Want sidecar-free service mesh",
            "Need deep network observability",
            "Modernizing to cloud-native"
        ],
        "Choose Hypershield If:",
        [
            "Have distributed workloads",
            "Need autonomous security",
            "Want zero-day protection",
            "Struggle with policy management",
            "Have large attack surface",
            "Need to scale security ops"
        ]
    )
    
    create_content_slide(
        prs,
        "When to Deploy LiveProtect",
        [
            "Choose LiveProtect If:",
            "  • Operating traditional enterprise networks",
            "  • Need real-time threat monitoring",
            "  • Running a Security Operations Center (SOC)",
            "  • Require compliance reporting and audit trails",
            "  • Need network forensics capabilities",
            "  • Want to integrate with existing SIEM/SOAR tools",
            "",
            "Best Combined With:",
            "  • Cisco SecureX for orchestration",
            "  • Cisco Talos for threat intelligence",
            "  • Cisco XDR for comprehensive detection and response"
        ]
    )
    
    # Summary Slide
    create_content_slide(
        prs,
        "Key Takeaways",
        [
            "Modern Security Requires Multiple Layers:",
            "  • Isovalent: Cloud-native networking foundation with built-in security",
            "  • Hypershield: AI-driven autonomous protection for distributed systems",
            "  • LiveProtect: Real-time detection and response for enterprise networks",
            "",
            "These solutions address different but complementary needs:",
            "  • Isovalent excels in Kubernetes and multi-cloud environments",
            "  • Hypershield provides autonomous, proactive security at scale",
            "  • LiveProtect delivers enterprise-wide visibility and threat response",
            "",
            "Together, they create a comprehensive security architecture for modern enterprises"
        ]
    )
    
    # Save the presentation
    filename = "Cisco_Security_Solutions_Overview.pptx"
    prs.save(filename)
    print(f"✅ Presentation created successfully: {filename}")
    print(f"\nThe presentation includes:")
    print(f"  • Overview of all three solutions")
    print(f"  • Key features for each product")
    print(f"  • Use cases and deployment scenarios")
    print(f"  • Why you would choose each solution")
    print(f"  • Integration and comparison insights")

if __name__ == "__main__":
    main()
