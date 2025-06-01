#!/usr/bin/env python3

import sys
import os
sys.path.append('backend/src')

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Flowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER

def create_test_pdf():
    """Create a test PDF similar to the job description shown in the screenshot"""
    
    filename = "test_job_description.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Create custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
        spaceBefore=16,
        fontName='Helvetica-Bold'
    )
    
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=6,
        leftIndent=0
    )
    
    bullet_style = ParagraphStyle(
        'CustomBullet',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=4,
        leftIndent=20,
        bulletIndent=10
    )
    
    # Build the document content
    story = []
    
    # Title
    story.append(Paragraph("Advanced Support Engineer", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Job description paragraph
    job_desc = """We're looking for an Advanced Support Engineer who is a natural collaborator, a customer champion, and great at execution to join our advanced support engineering team. In this role, you'll solve customer problems by providing hands-on technical support. You will be an expert of the smallest details while expected to look at the big picture and to build tools and processes that will extend our already autonomous organization."""
    story.append(Paragraph(job_desc, body_style))
    story.append(Spacer(1, 0.1*inch))
    
    # Second paragraph
    second_para = """If you think about coding as craftsmanship, have a strong background in software engineering, and enjoy the thrill of a fast-paced and central role, you've come to the right place."""
    story.append(Paragraph(second_para, body_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Requirements heading
    story.append(Paragraph("Requirements", heading_style))
    
    # Requirements list
    requirements = [
        "3+ years of experience as developer/engineer",
        "Excellent verbal and written communication skills in English",
        "Strong troubleshooting, investigating and problem solving skills",
        "Ability to be available for teams overseas for emergency situations after working hours",
        "Strong understanding of web and web-related technologies",
        "Service-oriented, passionate about the product, empathic for the customers",
        "Ability to handle multiple priorities at the same time"
    ]
    
    for req in requirements:
        story.append(Paragraph(f"• {req}", bullet_style))
    
    story.append(Spacer(1, 0.2*inch))
    
    # About section
    story.append(Paragraph("About Lemonade", heading_style))
    
    about_text = """Lemonade is a licensed insurance carrier offering renters and homeowners insurance powered by artificial intelligence and behavioral economics and driven by social good. Instead of brokers and bureaucracy, we use bots and machine learning to create an insurance experience that is instant (90 seconds to get insured), affordable (policies start at $5/month), and paperless."""
    story.append(Paragraph(about_text, body_style))
    
    # Build PDF
    doc.build(story)
    print(f"Created test PDF: {filename}")
    return filename

if __name__ == "__main__":
    create_test_pdf() 