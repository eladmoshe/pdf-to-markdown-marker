#!/usr/bin/env python3

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

def create_table_test_pdf():
    """Create a PDF with various table structures for testing"""
    
    doc = SimpleDocTemplate("table_test.pdf", pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    story.append(Paragraph("Table Processing Test Document", title_style))
    story.append(Spacer(1, 20))
    
    # Section 1: Simple table
    story.append(Paragraph("1. Simple Employee Table", styles['Heading2']))
    story.append(Spacer(1, 10))
    
    simple_data = [
        ['Name', 'Department', 'Salary'],
        ['John Smith', 'Engineering', '$75,000'],
        ['Jane Doe', 'Marketing', '$65,000'],
        ['Bob Johnson', 'Sales', '$70,000']
    ]
    
    simple_table = Table(simple_data)
    simple_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(simple_table)
    story.append(Spacer(1, 30))
    
    # Section 2: Financial data table
    story.append(Paragraph("2. Financial Performance Table", styles['Heading2']))
    story.append(Spacer(1, 10))
    
    financial_data = [
        ['Quarter', 'Revenue', 'Expenses', 'Profit', 'Growth %'],
        ['Q1 2023', '$1,200,000', '$800,000', '$400,000', '15%'],
        ['Q2 2023', '$1,350,000', '$850,000', '$500,000', '25%'],
        ['Q3 2023', '$1,500,000', '$900,000', '$600,000', '20%'],
        ['Q4 2023', '$1,650,000', '$950,000', '$700,000', '17%']
    ]
    
    financial_table = Table(financial_data)
    financial_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
    ]))
    
    story.append(financial_table)
    story.append(Spacer(1, 30))
    
    # Section 3: Complex table with merged cells
    story.append(Paragraph("3. Project Status Table", styles['Heading2']))
    story.append(Spacer(1, 10))
    
    project_data = [
        ['Project', 'Phase', 'Status', 'Completion', 'Team Lead'],
        ['Website Redesign', 'Development', 'In Progress', '75%', 'Alice Brown'],
        ['Mobile App', 'Testing', 'On Hold', '90%', 'Charlie Davis'],
        ['Database Migration', 'Planning', 'Not Started', '0%', 'David Wilson'],
        ['API Integration', 'Development', 'In Progress', '45%', 'Eve Martinez']
    ]
    
    project_table = Table(project_data)
    project_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
    ]))
    
    story.append(project_table)
    story.append(Spacer(1, 30))
    
    # Section 4: Simple two-column table
    story.append(Paragraph("4. Configuration Settings", styles['Heading2']))
    story.append(Spacer(1, 10))
    
    config_data = [
        ['Setting', 'Value'],
        ['Max Users', '1000'],
        ['Timeout (seconds)', '300'],
        ['Debug Mode', 'Enabled'],
        ['Cache Size (MB)', '512'],
        ['Log Level', 'INFO']
    ]
    
    config_table = Table(config_data)
    config_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.orange),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightyellow),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
    ]))
    
    story.append(config_table)
    
    # Build the PDF
    doc.build(story)
    print("Created table_test.pdf with various table structures")

if __name__ == "__main__":
    create_table_test_pdf() 