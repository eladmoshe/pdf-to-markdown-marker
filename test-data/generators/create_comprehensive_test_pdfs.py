#!/usr/bin/env python3

import sys
import os
sys.path.append('backend/src')

from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, Flowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Circle, Line
from reportlab.graphics import renderPDF
from reportlab.platypus.flowables import HRFlowable
import datetime

def create_basic_formatting_pdf():
    """Test basic text formatting, headings, and paragraphs"""
    doc = SimpleDocTemplate("test_basic_formatting.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=24, spaceAfter=30, alignment=TA_CENTER)
    h1_style = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=18, spaceAfter=20, spaceBefore=20)
    h2_style = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=16, spaceAfter=15, spaceBefore=15)
    h3_style = ParagraphStyle('H3', parent=styles['Heading3'], fontSize=14, spaceAfter=12, spaceBefore=12)
    
    # Title
    story.append(Paragraph("Basic Text Formatting Test Document", title_style))
    
    # Main heading
    story.append(Paragraph("1. Heading Hierarchy Test", h1_style))
    story.append(Paragraph("This document tests various heading levels and text formatting options.", styles['Normal']))
    
    # Subheadings
    story.append(Paragraph("1.1 Secondary Heading", h2_style))
    story.append(Paragraph("This is content under a secondary heading. It should be properly formatted in the markdown conversion.", styles['Normal']))
    
    story.append(Paragraph("1.1.1 Tertiary Heading", h3_style))
    story.append(Paragraph("This is content under a tertiary heading, testing the depth of heading conversion.", styles['Normal']))
    
    # Text formatting
    story.append(Paragraph("2. Text Formatting", h1_style))
    story.append(Paragraph("This paragraph contains <b>bold text</b>, <i>italic text</i>, and <u>underlined text</u>. It also has some regular text to test mixed formatting.", styles['Normal']))
    
    # Different alignments
    story.append(Paragraph("3. Text Alignment", h1_style))
    
    left_style = ParagraphStyle('Left', parent=styles['Normal'], alignment=TA_LEFT)
    center_style = ParagraphStyle('Center', parent=styles['Normal'], alignment=TA_CENTER)
    right_style = ParagraphStyle('Right', parent=styles['Normal'], alignment=TA_RIGHT)
    justify_style = ParagraphStyle('Justify', parent=styles['Normal'], alignment=TA_JUSTIFY)
    
    story.append(Paragraph("This paragraph is left-aligned (default).", left_style))
    story.append(Paragraph("This paragraph is center-aligned.", center_style))
    story.append(Paragraph("This paragraph is right-aligned.", right_style))
    story.append(Paragraph("This paragraph is justified. It contains enough text to demonstrate how justified alignment works when text wraps to multiple lines. The spacing between words should be adjusted to make the text align to both left and right margins.", justify_style))
    
    # Long paragraph
    story.append(Paragraph("4. Long Paragraph Test", h1_style))
    long_text = """This is a very long paragraph designed to test how the PDF to Markdown converter handles extended text content. It contains multiple sentences and should wrap naturally across several lines. The converter should preserve the paragraph structure while maintaining readability. This paragraph also tests how line breaks and word wrapping are handled during the conversion process. It's important that the semantic meaning and structure of the text is preserved even when dealing with longer content blocks that span multiple lines in the original PDF document."""
    story.append(Paragraph(long_text, styles['Normal']))
    
    doc.build(story)
    print("Created test_basic_formatting.pdf")

def create_lists_and_bullets_pdf():
    """Test various list formats and bullet points"""
    doc = SimpleDocTemplate("test_lists_bullets.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=20, spaceAfter=30, alignment=TA_CENTER)
    h1_style = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=16, spaceAfter=15, spaceBefore=20)
    
    story.append(Paragraph("Lists and Bullets Test Document", title_style))
    
    # Simple bullet list
    story.append(Paragraph("1. Simple Bullet List", h1_style))
    story.append(Paragraph("Here are some key features:", styles['Normal']))
    
    bullet_style = ParagraphStyle('Bullet', parent=styles['Normal'], leftIndent=20, bulletIndent=10)
    bullets = [
        "Fast PDF processing",
        "Beautiful user interface",
        "Secure document handling",
        "Multiple export formats",
        "Real-time conversion"
    ]
    
    for bullet in bullets:
        story.append(Paragraph(f"• {bullet}", bullet_style))
    
    # Numbered list
    story.append(Paragraph("2. Numbered List", h1_style))
    story.append(Paragraph("Step-by-step process:", styles['Normal']))
    
    numbered_style = ParagraphStyle('Numbered', parent=styles['Normal'], leftIndent=20)
    steps = [
        "Upload your PDF document",
        "Wait for processing to complete",
        "Review the converted markdown",
        "Download or copy the result",
        "Use the markdown in your project"
    ]
    
    for i, step in enumerate(steps, 1):
        story.append(Paragraph(f"{i}. {step}", numbered_style))
    
    # Nested lists
    story.append(Paragraph("3. Nested Lists", h1_style))
    story.append(Paragraph("Project structure:", styles['Normal']))
    
    nested_items = [
        ("Frontend", [
            "React components",
            "TypeScript interfaces",
            "Tailwind CSS styles",
            "Jest tests"
        ]),
        ("Backend", [
            "FastAPI endpoints",
            "PDF processing logic",
            "Error handling",
            "API documentation"
        ]),
        ("Infrastructure", [
            "Docker containers",
            "Environment configuration",
            "CI/CD pipeline",
            "Monitoring setup"
        ])
    ]
    
    for main_item, sub_items in nested_items:
        story.append(Paragraph(f"• {main_item}", bullet_style))
        sub_style = ParagraphStyle('SubBullet', parent=styles['Normal'], leftIndent=40, bulletIndent=30)
        for sub_item in sub_items:
            story.append(Paragraph(f"◦ {sub_item}", sub_style))
    
    # Mixed list with descriptions
    story.append(Paragraph("4. Descriptive List", h1_style))
    story.append(Paragraph("Technology stack details:", styles['Normal']))
    
    desc_items = [
        ("Python", "Backend language for API development and PDF processing"),
        ("React", "Frontend framework for building the user interface"),
        ("TypeScript", "Type-safe JavaScript for better development experience"),
        ("FastAPI", "Modern Python web framework for building APIs"),
        ("Tailwind CSS", "Utility-first CSS framework for styling")
    ]
    
    for term, description in desc_items:
        story.append(Paragraph(f"• <b>{term}</b>: {description}", bullet_style))
    
    doc.build(story)
    print("Created test_lists_bullets.pdf")

def create_tables_advanced_pdf():
    """Test complex table structures"""
    doc = SimpleDocTemplate("test_tables_advanced.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=20, spaceAfter=30, alignment=TA_CENTER)
    h1_style = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=16, spaceAfter=15, spaceBefore=20)
    
    story.append(Paragraph("Advanced Tables Test Document", title_style))
    
    # Simple data table
    story.append(Paragraph("1. Employee Performance Table", h1_style))
    
    performance_data = [
        ['Employee', 'Department', 'Q1 Score', 'Q2 Score', 'Q3 Score', 'Q4 Score', 'Average'],
        ['Alice Johnson', 'Engineering', '92', '88', '95', '91', '91.5'],
        ['Bob Smith', 'Marketing', '85', '87', '89', '88', '87.3'],
        ['Carol Davis', 'Sales', '78', '82', '85', '87', '83.0'],
        ['David Wilson', 'Engineering', '94', '96', '93', '97', '95.0'],
        ['Eve Martinez', 'HR', '89', '91', '88', '92', '90.0']
    ]
    
    performance_table = Table(performance_data)
    performance_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 1), (-1, -1), 9)
    ]))
    
    story.append(performance_table)
    story.append(Spacer(1, 20))
    
    # Financial comparison table
    story.append(Paragraph("2. Financial Comparison", h1_style))
    
    financial_data = [
        ['Metric', '2021', '2022', '2023', 'Change (%)', 'Target 2024'],
        ['Revenue ($M)', '125.5', '142.8', '168.2', '+17.8%', '195.0'],
        ['Expenses ($M)', '98.2', '108.5', '119.7', '+10.3%', '125.0'],
        ['Profit ($M)', '27.3', '34.3', '48.5', '+41.4%', '70.0'],
        ['Employees', '450', '523', '612', '+17.0%', '720'],
        ['Customers (K)', '12.5', '18.9', '28.4', '+50.3%', '42.0']
    ]
    
    financial_table = Table(financial_data)
    financial_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ALIGN', (0, 0), (0, -1), 'LEFT')  # Left align first column
    ]))
    
    story.append(financial_table)
    story.append(Spacer(1, 20))
    
    # Product comparison table
    story.append(Paragraph("3. Product Feature Comparison", h1_style))
    
    product_data = [
        ['Feature', 'Basic Plan', 'Pro Plan', 'Enterprise'],
        ['Users', '5', '25', 'Unlimited'],
        ['Storage (GB)', '10', '100', '1000'],
        ['API Calls/month', '1,000', '10,000', '100,000'],
        ['Support', 'Email', '24/7 Chat', 'Dedicated'],
        ['Price/month', '$9', '$29', '$99'],
        ['Custom Integrations', '✗', '✓', '✓'],
        ['Advanced Analytics', '✗', '✗', '✓'],
        ['White Label', '✗', '✗', '✓']
    ]
    
    product_table = Table(product_data)
    product_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.purple),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lavender),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ALIGN', (0, 0), (0, -1), 'LEFT')  # Left align first column
    ]))
    
    story.append(product_table)
    
    doc.build(story)
    print("Created test_tables_advanced.pdf")

def create_mixed_content_pdf():
    """Test mixed content with text, lists, tables, and special characters"""
    doc = SimpleDocTemplate("test_mixed_content.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=22, spaceAfter=30, alignment=TA_CENTER)
    h1_style = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=18, spaceAfter=15, spaceBefore=20)
    h2_style = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=14, spaceAfter=12, spaceBefore=15)
    
    story.append(Paragraph("Mixed Content Test Document", title_style))
    story.append(Paragraph(f"Generated on: {datetime.datetime.now().strftime('%B %d, %Y')}", styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Introduction with special characters
    story.append(Paragraph("1. Introduction & Special Characters", h1_style))
    intro_text = """This document tests the conversion of mixed content including special characters: 
    • Mathematical symbols: α, β, γ, π, Σ, ∞, ≤, ≥, ≠, ±
    • Currency symbols: $, €, £, ¥, ₹
    • Punctuation: "quotes", 'apostrophes', em-dash—, en-dash–, ellipsis…
    • Accented characters: café, naïve, résumé, piñata, Zürich
    • Symbols: ©, ®, ™, §, ¶, †, ‡, •, ◦, ▪, ▫"""
    story.append(Paragraph(intro_text, styles['Normal']))
    
    # Code-like content
    story.append(Paragraph("2. Code and Technical Content", h1_style))
    story.append(Paragraph("2.1 Configuration Example", h2_style))
    
    code_style = ParagraphStyle('Code', parent=styles['Normal'], fontName='Courier', fontSize=10, 
                               leftIndent=20, backgroundColor=colors.lightgrey, borderPadding=10)
    
    code_text = """
    {
        "api_version": "v1",
        "endpoints": {
            "convert": "/api/convert",
            "health": "/health"
        },
        "settings": {
            "max_file_size": "10MB",
            "timeout": 30,
            "debug": false
        }
    }
    """
    story.append(Paragraph(code_text, code_style))
    
    # Mixed list with technical terms
    story.append(Paragraph("2.2 Technical Requirements", h2_style))
    bullet_style = ParagraphStyle('Bullet', parent=styles['Normal'], leftIndent=20, bulletIndent=10)
    
    tech_requirements = [
        "Python 3.8+ with pip package manager",
        "Node.js 16+ with npm/yarn for frontend dependencies",
        "Docker & Docker Compose for containerization",
        "Git for version control and collaboration",
        "IDE/Editor with TypeScript support (VS Code recommended)"
    ]
    
    for req in tech_requirements:
        story.append(Paragraph(f"• {req}", bullet_style))
    
    # Performance metrics table
    story.append(Paragraph("3. Performance Metrics", h1_style))
    
    metrics_data = [
        ['Operation', 'Avg Time (ms)', 'Min Time (ms)', 'Max Time (ms)', 'Success Rate'],
        ['PDF Upload', '245', '120', '890', '99.8%'],
        ['Text Extraction', '1,250', '450', '3,200', '99.5%'],
        ['Markdown Conversion', '180', '95', '420', '99.9%'],
        ['File Download', '85', '45', '180', '100%'],
        ['Total Process', '1,760', '710', '4,690', '99.2%']
    ]
    
    metrics_table = Table(metrics_data)
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.navy),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightcyan),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ALIGN', (0, 0), (0, -1), 'LEFT')
    ]))
    
    story.append(metrics_table)
    story.append(Spacer(1, 20))
    
    # Conclusion with formatting
    story.append(Paragraph("4. Conclusion", h1_style))
    conclusion_text = """This comprehensive test document validates the <b>PDF to Markdown converter's</b> ability to handle:
    
    <i>Complex formatting</i> including headings, paragraphs, lists, and tables.
    <u>Special characters</u> and symbols from various character sets.
    <b><i>Mixed content types</i></b> that commonly appear in real-world documents.
    
    The converter should preserve the <b>semantic structure</b> while producing clean, readable Markdown output."""
    
    story.append(Paragraph(conclusion_text, styles['Normal']))
    
    doc.build(story)
    print("Created test_mixed_content.pdf")

def create_document_structure_pdf():
    """Test document structure with multiple pages and sections"""
    doc = SimpleDocTemplate("test_document_structure.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=24, spaceAfter=30, alignment=TA_CENTER)
    h1_style = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=18, spaceAfter=15, spaceBefore=20)
    h2_style = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=14, spaceAfter=12, spaceBefore=15)
    h3_style = ParagraphStyle('H3', parent=styles['Heading3'], fontSize=12, spaceAfter=10, spaceBefore=12)
    
    # Title page
    story.append(Paragraph("Document Structure Test", title_style))
    story.append(Spacer(1, 50))
    story.append(Paragraph("A Multi-Section Document for Testing", styles['Heading2']))
    story.append(Spacer(1, 30))
    story.append(Paragraph(f"Version 1.0", styles['Normal']))
    story.append(Paragraph(f"Date: {datetime.datetime.now().strftime('%B %d, %Y')}", styles['Normal']))
    story.append(PageBreak())
    
    # Table of contents
    story.append(Paragraph("Table of Contents", h1_style))
    toc_style = ParagraphStyle('TOC', parent=styles['Normal'], leftIndent=20)
    
    toc_items = [
        "1. Executive Summary ........................... 3",
        "2. Technical Overview .......................... 4",
        "   2.1 Architecture ............................ 4",
        "   2.2 Components ............................. 4",
        "   2.3 Data Flow .............................. 5",
        "3. Implementation Details ...................... 6",
        "   3.1 Backend Services ....................... 6",
        "   3.2 Frontend Application ................... 7",
        "4. Testing & Quality Assurance ................ 8",
        "5. Deployment & Operations .................... 9",
        "6. Appendices ................................. 10"
    ]
    
    for item in toc_items:
        story.append(Paragraph(item, toc_style))
    
    story.append(PageBreak())
    
    # Section 1: Executive Summary
    story.append(Paragraph("1. Executive Summary", h1_style))
    
    exec_summary = """The PDF to Markdown Converter represents a significant advancement in document processing technology. 
    This system provides users with a seamless, efficient method for converting PDF documents into clean, 
    structured Markdown format while preserving the original document's semantic meaning and visual hierarchy.
    
    Key achievements include:"""
    
    story.append(Paragraph(exec_summary, styles['Normal']))
    
    bullet_style = ParagraphStyle('Bullet', parent=styles['Normal'], leftIndent=20, bulletIndent=10)
    achievements = [
        "99.5% accuracy in text extraction and formatting preservation",
        "Average processing time of under 2 seconds for typical documents",
        "Support for complex document structures including tables and lists",
        "Robust error handling and user feedback mechanisms",
        "Scalable architecture supporting high-volume processing"
    ]
    
    for achievement in achievements:
        story.append(Paragraph(f"• {achievement}", bullet_style))
    
    story.append(PageBreak())
    
    # Section 2: Technical Overview
    story.append(Paragraph("2. Technical Overview", h1_style))
    
    story.append(Paragraph("2.1 Architecture", h2_style))
    arch_text = """The system follows a modern microservices architecture with clear separation of concerns. 
    The frontend provides an intuitive user interface built with React and TypeScript, while the backend 
    handles PDF processing using FastAPI and specialized Python libraries."""
    story.append(Paragraph(arch_text, styles['Normal']))
    
    story.append(Paragraph("2.2 Components", h2_style))
    
    # Component table
    component_data = [
        ['Component', 'Technology', 'Purpose', 'Status'],
        ['Frontend UI', 'React + TypeScript', 'User interface and file handling', 'Complete'],
        ['API Gateway', 'FastAPI', 'Request routing and validation', 'Complete'],
        ['PDF Processor', 'PyMuPDF', 'Text and structure extraction', 'Complete'],
        ['Markdown Generator', 'Custom Python', 'Format conversion logic', 'Complete'],
        ['File Storage', 'Local/Cloud', 'Temporary file management', 'Complete']
    ]
    
    component_table = Table(component_data)
    component_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 1), (-1, -1), 9)
    ]))
    
    story.append(component_table)
    
    story.append(Paragraph("2.3 Data Flow", h2_style))
    flow_text = """The data processing pipeline follows these steps:
    
    1. User uploads PDF file through the web interface
    2. Frontend validates file type and size constraints
    3. File is transmitted to the backend API endpoint
    4. PDF processor extracts text, formatting, and structural elements
    5. Markdown generator converts extracted data to proper Markdown syntax
    6. Converted content is returned to the frontend for display
    7. User can preview, edit, and download the final Markdown"""
    
    story.append(Paragraph(flow_text, styles['Normal']))
    
    doc.build(story)
    print("Created test_document_structure.pdf")

def create_all_test_pdfs():
    """Create all test PDF files"""
    print("Creating comprehensive test PDF suite...")
    print("=" * 50)
    
    create_basic_formatting_pdf()
    create_lists_and_bullets_pdf()
    create_tables_advanced_pdf()
    create_mixed_content_pdf()
    create_document_structure_pdf()
    
    print("=" * 50)
    print("All test PDFs created successfully!")
    print("\nGenerated files:")
    print("• test_basic_formatting.pdf - Text formatting and headings")
    print("• test_lists_bullets.pdf - Various list formats")
    print("• test_tables_advanced.pdf - Complex table structures")
    print("• test_mixed_content.pdf - Mixed content with special characters")
    print("• test_document_structure.pdf - Multi-page document structure")

if __name__ == "__main__":
    create_all_test_pdfs() 