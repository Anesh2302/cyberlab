import json
import os
import sqlite3
from datetime import datetime

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.colors import HexColor, black, white
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'cyberlab.db')


def export_json(scan_id: int = None) -> dict:
    """Export scan data as JSON."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    if scan_id:
        scans = conn.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchall()
    else:
        scans = conn.execute("SELECT * FROM scans ORDER BY created_at DESC LIMIT 50").fetchall()

    bugs = conn.execute("SELECT * FROM bug_tracker ORDER BY created_at DESC").fetchall()
    audit = conn.execute("SELECT * FROM audit_log ORDER BY created_at DESC LIMIT 100").fetchall()
    conn.close()

    def row_to_dict(row):
        d = dict(row)
        for k, v in d.items():
            if isinstance(v, str):
                try:
                    d[k] = json.loads(v)
                except:
                    pass
        return d

    return {
        "generated_at": datetime.now().isoformat(),
        "platform": "CyberLab v1.0 - Bug Hunting & Vulnerability Analysis Platform",
        "scans": [row_to_dict(s) for s in scans],
        "bug_tracker": [row_to_dict(b) for b in bugs],
        "audit_log": [row_to_dict(a) for a in audit]
    }


def generate_pdf_report(scan_id: int = None) -> str:
    """Generate a professional PDF report."""
    if not REPORTLAB_AVAILABLE:
        return None

    data = export_json(scan_id)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    filename = os.path.join(reports_dir, f"cyberlab_report_{timestamp}.pdf")

    doc = SimpleDocTemplate(filename, pagesize=A4,
                            rightMargin=0.75*inch, leftMargin=0.75*inch,
                            topMargin=0.75*inch, bottomMargin=0.75*inch)

    styles = getSampleStyleSheet()
    story = []

    # Colors
    dark_bg = HexColor('#0a0e1a')
    accent = HexColor('#00ff88')
    danger = HexColor('#ff3366')
    text_color = HexColor('#e0e0e0')

    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                  textColor=danger, fontSize=24, spaceAfter=6,
                                  fontName='Helvetica-Bold', alignment=TA_CENTER)
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
                                    textColor=HexColor('#888888'), fontSize=11,
                                    alignment=TA_CENTER, spaceAfter=20)
    section_style = ParagraphStyle('Section', parent=styles['Heading2'],
                                   textColor=danger, fontSize=14,
                                   fontName='Helvetica-Bold', spaceBefore=16, spaceAfter=8)
    body_style = ParagraphStyle('Body', parent=styles['Normal'],
                                textColor=HexColor('#333333'), fontSize=10, spaceAfter=6)

    # Title
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("⬡ CYBERLAB", title_style))
    story.append(Paragraph("Bug Hunting & Vulnerability Analysis Report", subtitle_style))
    story.append(Paragraph(f"Generated: {data['generated_at']}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor('#ff3366')))
    story.append(Spacer(1, 0.2*inch))

    # Executive Summary
    story.append(Paragraph("1. Executive Summary", section_style))
    scans = data.get('scans', [])
    bugs = data.get('bug_tracker', [])
    story.append(Paragraph(
        f"This report contains results from <b>{len(scans)}</b> scan(s) performed by CyberLab. "
        f"A total of <b>{len(bugs)}</b> bugs are being tracked in the vulnerability tracker. "
        f"This is a simulated security assessment report generated for educational purposes.",
        body_style
    ))
    story.append(Spacer(1, 0.1*inch))

    # Scans table
    if scans:
        story.append(Paragraph("2. Scan Results", section_style))
        table_data = [['Target', 'Risk Score', 'Severity', 'Open Ports', 'Date']]
        for scan in scans[:20]:
            ports = scan.get('open_ports', [])
            port_count = len(ports) if isinstance(ports, list) else 0
            table_data.append([
                str(scan.get('target', ''))[:30],
                str(scan.get('risk_score', 'N/A')),
                str(scan.get('severity', 'N/A') if isinstance(scan.get('severity'), str) else 'N/A'),
                str(port_count),
                str(scan.get('created_at', ''))[:19]
            ])

        t = Table(table_data, colWidths=[2.2*inch, 0.9*inch, 0.9*inch, 0.8*inch, 1.5*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1a1a2e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#00ff88')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#333333')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f8f8f8'), white]),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.2*inch))

    # Bug Tracker
    if bugs:
        story.append(Paragraph("3. Bug Tracker", section_style))
        bug_table = [['Title', 'Target', 'Severity', 'Status', 'CVE Ref']]
        for bug in bugs:
            bug_table.append([
                str(bug.get('title', ''))[:35],
                str(bug.get('target', ''))[:25],
                str(bug.get('severity', '')),
                str(bug.get('status', '')).upper(),
                str(bug.get('cve_ref', 'N/A'))
            ])

        bt = Table(bug_table, colWidths=[2.0*inch, 1.5*inch, 0.8*inch, 0.8*inch, 1.3*inch])
        bt.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1a1a2e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#00ff88')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#333333')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f8f8f8'), white]),
        ]))
        story.append(bt)
        story.append(Spacer(1, 0.2*inch))

    # Footer
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor('#333333')))
    story.append(Spacer(1, 0.1*inch))
    story.append(Paragraph("⚠ DISCLAIMER: This report is generated for educational and authorized testing purposes only. "
                             "Unauthorized use of these techniques against systems you do not own is illegal.",
                             ParagraphStyle('disclaimer', parent=styles['Normal'],
                                            textColor=HexColor('#999999'), fontSize=8, alignment=TA_CENTER)))

    doc.build(story)
    return filename
