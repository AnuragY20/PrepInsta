import sys
import html
import re
from pathlib import Path
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# Original text of Anurag's resume
resume_text = """Anurag Yadav
Greater Noida, Uttar Pradesh
+91 7307575538|anuragyadav1750@gmail.com |LinkedIn

SUMMARY
Computer Science undergraduate with a strong foundation in Data Structures and Algorithms using C++, along with hands-on experience in developing console-based applications and a good understanding of core Java concepts. Skilled in C++, DBMS, and familiar with Windows environments, with a passion for problem-solving, learning new technologies, and building efficient and reliable software solutions.

EXPERIENCE
Ethara AI                                                              Remote
LLM Post Training Intern                               Mar 2026 - Present
• Analyzed model performance across text-to-image and prompt evaluation tasks using defined evaluation criteria.
• Performed prompt engineering to generate outputs aligned with given inputs and improve overall response quality.
• Compared multiple model outputs based on prompt alignment, visual realism, and presence of artifacts.
• Designed multi-step clue-based tasks to assess model reasoning capability and improve output accuracy levels.

EDUCATION
Noida Institute of Engineering and Technology              Greater Noida
Bachelor of Technology - CS                                  2022 - 2026
S.K.D. Academy                                                   Lucknow
Senior Secondary (XII), ICSE                                 2020 - 2021
S.K.D. Academy                                                   Lucknow
Secondary (X), ICSE                                          2018 - 2019

PROJECTS
Employee Performance Predictor | Python, Scikit-learn, FastAPI, React.js
• Developed an ML-based system to predict employee performance using FastAPI backend and React frontend.
• Trained a Random Forest model on 1200+ employee records achieving 85% accuracy.
• Designed a responsive React UI for collecting user input and displaying predictions.
• Deployed frontend via GitHub Pages and backend using Render for public access.

WeatherWear - Weather Based Outfit Recommender | HTML, CSS, JavaScript, REST API
• Integrated OpenWeatherMap API to fetch and display real-time weather conditions based entered location.
• Implemented an intelligent outfit recommendation engine that suggests appropriate clothing based on current weather data.
• Designed a responsive interface with dynamic UI updates using vanilla JavaScript for seamless user experience.
• Handled API errors and invalid inputs gracefully to ensure reliable and uninterrupted application performance.

TECHNICAL SKILLS
Languages: C++, Java, SQL
Developer Tools: VS Code, IntelliJ, PyCharm, GitHub, Google Colab
Core CS Concepts: Data Structures & Algorithms, OOPs, DBMS, Operating Systems, Computer Networks
Soft Skills: Analytical Thinking, Communication, Research Mindset, Leadership, Time Management

CERTIFICATIONS
Introduction to AI – Coursera, Jan 2023
ReactJS – Infosys Springboard, Sept 2024
Python for Data Science, AI and Development – IBM, Apr 2023"""

def create_premium_resume_pdf(title: str, text: str) -> bytes:
    buffer = BytesIO()
    
    # 0.5 inch margins to fit on a single page
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter, 
        rightMargin=0.5 * inch, 
        leftMargin=0.5 * inch, 
        topMargin=0.5 * inch, 
        bottomMargin=0.5 * inch
    )
    
    styles = getSampleStyleSheet()
    
    # Standardize on a highly elegant Times-Roman serif typography system
    title_style = ParagraphStyle(
        name="SerifTitle",
        fontName="Times-Bold",
        fontSize=18,
        leading=22,
        alignment=1, # Centered
        textColor=colors.HexColor("#111827")
    )
    
    contact_style = ParagraphStyle(
        name="SerifContact",
        fontName="Times-Roman",
        fontSize=9.5,
        leading=13,
        alignment=1, # Centered
        textColor=colors.HexColor("#374151")
    )
    
    header_style = ParagraphStyle(
        name="SerifHeader",
        fontName="Times-Bold",
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#111827")
    )
    
    body_style = ParagraphStyle(
        name="SerifBody",
        fontName="Times-Roman",
        fontSize=9.5,
        leading=13.5,
        alignment=4, # Justified
        textColor=colors.HexColor("#1f2937")
    )
    
    body_bold_style = ParagraphStyle(
        name="SerifBodyBold",
        fontName="Times-Bold",
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1f2937")
    )
    
    body_italic_style = ParagraphStyle(
        name="SerifBodyItalic",
        fontName="Times-Italic",
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1f2937")
    )
    
    bullet_style = ParagraphStyle(
        name="SerifBullet",
        fontName="Times-Roman",
        fontSize=9.5,
        leading=13.5,
        leftIndent=15,
        textColor=colors.HexColor("#1f2937")
    )
    
    story = []
    lines = [line.strip() for line in text.splitlines()]
    
    # Parse header section (first few lines up to the first empty line or uppercase heading)
    header_lines = []
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if not line:
            idx += 1
            continue
        # Stop at first major section header
        if line.isupper() and len(line) < 30 and line in ["SUMMARY", "EXPERIENCE", "EDUCATION", "PROJECTS", "TECHNICAL SKILLS", "CERTIFICATIONS"]:
            break
        header_lines.append(line)
        idx += 1
        
    # Render centered header
    if header_lines:
        name_line = header_lines[0]
        story.append(Paragraph(html.escape(name_line), title_style))
        story.append(Spacer(1, 0.04 * inch))
        
        for contact_line in header_lines[1:]:
            story.append(Paragraph(html.escape(contact_line), contact_style))
            story.append(Spacer(1, 0.02 * inch))
            
        story.append(Spacer(1, 0.1 * inch))
        
    # Process remaining sections
    content_width = 7.5 * inch # 8.5" width - 1" total margins
    
    while idx < len(lines):
        line = lines[idx]
        if not line:
            idx += 1
            continue
            
        # 1. Section Headers with full-width bottom divider line
        if line.isupper() and len(line) < 30 and line in ["SUMMARY", "EXPERIENCE", "EDUCATION", "PROJECTS", "TECHNICAL SKILLS", "CERTIFICATIONS"]:
            header_table = Table([[Paragraph(html.escape(line), header_style)]], colWidths=[content_width])
            header_table.setStyle(TableStyle([
                ('LINEBELOW', (0,0), (-1,-1), 0.75, colors.HexColor("#111827")),
                ('BOTTOMPADDING', (0,0), (-1,-1), 1.5),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ]))
            story.append(header_table)
            story.append(Spacer(1, 0.06 * inch))
            idx += 1
            continue
            
        # 2. Bullet points
        if line.startswith("•") or line.startswith("*") or line.startswith("-"):
            cleaned_bullet = re.sub(r"^[•\*\-\s]+", "", line)
            story.append(Paragraph(f"&bull; {html.escape(cleaned_bullet)}", bullet_style))
            idx += 1
            continue
            
        # 3. Left-Right Column Tables (detecting 3+ spaces gap)
        if "   " in line:
            parts = [p.strip() for p in re.split(r"\s{3,}", line) if p.strip()]
            if len(parts) == 2:
                left_text, right_text = parts[0], parts[1]
                
                # Apply bold to company names or school names (which are typically bold in resumes)
                left_style = body_bold_style if idx + 1 < len(lines) and ("Intern" in lines[idx+1] or "Developer" in lines[idx+1] or "Bachelor" in lines[idx+1] or "Secondary" in lines[idx+1] or "Degree" in lines[idx+1]) else body_style
                # If it's a role or degree, it's italic
                if "Intern" in left_text or "Developer" in left_text or "Bachelor" in left_text or "Secondary" in left_text or "Secondary" in lines[idx-1] or "Intern" in lines[idx-1] or "Degree" in left_text:
                    left_style = body_italic_style
                    
                right_style = body_italic_style if "Present" in right_text or "-" in right_text or any(yr in right_text for yr in ["2022", "2026", "2020", "2021", "2018", "2019"]) else body_style
                
                tbl = Table([
                    [Paragraph(html.escape(left_text), left_style), 
                     Paragraph(html.escape(right_text), right_style)]
                ], colWidths=[content_width * 0.75, content_width * 0.25])
                
                tbl.setStyle(TableStyle([
                    ('ALIGN', (0,0), (0,-1), 'LEFT'),
                    ('ALIGN', (1,0), (1,-1), 'RIGHT'),
                    ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 1),
                    ('TOPPADDING', (0,0), (-1,-1), 1),
                    ('LEFTPADDING', (0,0), (-1,-1), 0),
                    ('RIGHTPADDING', (0,0), (-1,-1), 0),
                ]))
                story.append(tbl)
                idx += 1
                continue
                
        # 4. Standard text or Project Headers
        # If it contains pipes (e.g. Employee Performance Predictor | Python, Scikit-learn...)
        if "|" in line:
            parts = [p.strip() for p in line.split("|")]
            bold_title = parts[0]
            italic_tech = " | ".join(parts[1:])
            combined_text = f"<b>{html.escape(bold_title)}</b> <font color='#374151'>|</font> <i>{html.escape(italic_tech)}</i>"
            story.append(Paragraph(combined_text, body_style))
        elif ":" in line and any(line.startswith(prefix) for prefix in ["Languages:", "Developer Tools:", "Core CS Concepts:", "Soft Skills:"]):
            # Split key-value for technical skills
            parts = line.split(":", 1)
            combined_text = f"<b>{html.escape(parts[0])}:</b>{html.escape(parts[1])}"
            story.append(Paragraph(combined_text, body_style))
        else:
            story.append(Paragraph(html.escape(line), body_style))
            
        story.append(Spacer(1, 0.02 * inch))
        idx += 1
        
    doc.build(story)
    return buffer.getvalue()

# Save generated PDF to verify
pdf_data = create_premium_resume_pdf("Anurag Yadav Resume", resume_text)
Path("premium_test.pdf").write_bytes(pdf_data)
print("SUCCESS: PDF compiled to premium_test.pdf")
