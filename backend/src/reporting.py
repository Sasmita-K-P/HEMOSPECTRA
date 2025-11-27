"""
Clinical Report Generation Module
Generates PDF reports for clinicians
"""

import logging
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

logger = logging.getLogger(__name__)


def generate_pdf_report(scan_id: str) -> Path:
    """
    Generate PDF clinical report
    
    Args:
        scan_id: Scan ID
        
    Returns:
        Path to generated PDF
    """
    try:
        # Create reports directory
        storage_root = Path(__file__).parent.parent.parent / "storage"
        reports_dir = storage_root / "reports"
        reports_dir.mkdir(exist_ok=True, parents=True)
        
        # PDF path
        pdf_path = reports_dir / f"hemoscan_report_{scan_id}.pdf"
        
        # Create PDF document
        doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
        story = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#0d9488'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        # Title
        story.append(Paragraph("HemoScan AI Clinical Report", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Report metadata
        story.append(Paragraph(f"<b>Scan ID:</b> {scan_id}", styles['Normal']))
        story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))
        
        # Disclaimer
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.grey,
            fontStyle='italic'
        )
        story.append(Paragraph(
            "<b>Disclaimer:</b> This report is for screening purposes only and is not a standalone diagnostic tool. "
            "Please consult with a healthcare professional for clinical decisions.",
            disclaimer_style
        ))
        story.append(Spacer(1, 0.3*inch))
        
        # Results section
        story.append(Paragraph("<b>Results</b>", styles['Heading2']))
        story.append(Spacer(1, 0.1*inch))
        
        # In production, load actual results from database
        # For now, create placeholder
        results_data = [
            ['Parameter', 'Value'],
            ['Hemoglobin Estimate', 'N/A (load from database)'],
            ['Anemia Stage', 'N/A'],
            ['Confidence', 'N/A']
        ]
        
        results_table = Table(results_data, colWidths=[3*inch, 3*inch])
        results_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d9488')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(results_table)
        
        # Build PDF
        doc.build(story)
        
        logger.info(f"Generated PDF report: {pdf_path}")
        return pdf_path
        
    except Exception as e:
        logger.error(f"Failed to generate PDF report: {e}")
        raise

