
"""
Resume Export: Generates a professional .docx resume from the user's
profile, including skills, experience, projects, and education.
"""
import io
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from profile_storage import get_profile, get_experience, get_projects, get_education

ACCENT_COLOR = RGBColor(0x2E, 0x5C, 0x8A)
TEXT_COLOR = RGBColor(0x1A, 0x1A, 0x1A)
MUTED_COLOR = RGBColor(0x55, 0x55, 0x55)


def _add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text.upper())
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = ACCENT_COLOR
    # Add a decorative underline below the section heading.
    p_border = doc.add_paragraph()
    p_border.paragraph_format.space_before = Pt(0)
    p_border.paragraph_format.space_after = Pt(6)
    border_run = p_border.add_run("─" * 60)
    border_run.font.size = Pt(6)
    border_run.font.color.rgb = ACCENT_COLOR
    return p


def generate_resume_docx(user_id: int) -> bytes:
    """
    Generates a professional .docx resume using the user's profile.
    Returns the file as bytes, which can be used directly with
    a Streamlit download button.
    """
    profile = get_profile(user_id)
    experience = get_experience(user_id)
    projects = get_projects(user_id)
    education = get_education(user_id)

    doc = Document()

    # Configure page margins.
    section = doc.sections[0]
    section.top_margin = Inches(0.6)
    section.bottom_margin = Inches(0.6)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    # ---------------- Header: Name + Headline + Contact ----------------
    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = name_p.add_run(profile["full_name"] or "Your Name")
    name_run.bold = True
    name_run.font.size = Pt(24)
    name_run.font.color.rgb = TEXT_COLOR

    if profile["headline"]:
        headline_p = doc.add_paragraph()
        headline_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        headline_run = headline_p.add_run(profile["headline"])
        headline_run.font.size = Pt(13)
        headline_run.font.color.rgb = ACCENT_COLOR
        headline_p.paragraph_format.space_after = Pt(4)

    contact_parts = [p for p in [profile["phone"], profile["location"]] if p]
    if contact_parts:
        contact_p = doc.add_paragraph()
        contact_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contact_run = contact_p.add_run(" | ".join(contact_parts))
        contact_run.font.size = Pt(10)
        contact_run.font.color.rgb = MUTED_COLOR

    # ---------------- Summary ----------------
    if profile["summary"]:
        _add_section_heading(doc, "Professional Summary")
        summary_p = doc.add_paragraph()
        summary_run = summary_p.add_run(profile["summary"])
        summary_run.font.size = Pt(10.5)

    # ---------------- Skills ----------------
    if profile["skills"]:
        _add_section_heading(doc, "Skills")
        skills_p = doc.add_paragraph()
        skills_run = skills_p.add_run(" • ".join(profile["skills"]))
        skills_run.font.size = Pt(10.5)

    # ---------------- Experience ----------------
    if experience:
        _add_section_heading(doc, "Work Experience")
        for exp in experience:
            title_p = doc.add_paragraph()
            title_p.paragraph_format.space_after = Pt(0)
            title_run = title_p.add_run(f"{exp['title']} — {exp['company']}")
            title_run.bold = True
            title_run.font.size = Pt(11)

            end_label = "Present" if exp["is_current"] else (exp["end_date"] or "")
            date_p = doc.add_paragraph()
            date_p.paragraph_format.space_after = Pt(3)
            date_run = date_p.add_run(f"{exp['start_date']} – {end_label}")
            date_run.italic = True
            date_run.font.size = Pt(9.5)
            date_run.font.color.rgb = MUTED_COLOR

            if exp["description"]:
                desc_p = doc.add_paragraph()
                desc_p.paragraph_format.space_after = Pt(10)
                desc_run = desc_p.add_run(exp["description"])
                desc_run.font.size = Pt(10)

    # ---------------- Projects ----------------
    if projects:
        _add_section_heading(doc, "Projects")
        for proj in projects:
            title_p = doc.add_paragraph()
            title_p.paragraph_format.space_after = Pt(0)
            title_run = title_p.add_run(proj["title"])
            title_run.bold = True
            title_run.font.size = Pt(11)

            if proj["tech_stack"]:
                tech_p = doc.add_paragraph()
                tech_p.paragraph_format.space_after = Pt(3)
                tech_run = tech_p.add_run(f"Tech: {proj['tech_stack']}")
                tech_run.italic = True
                tech_run.font.size = Pt(9.5)
                tech_run.font.color.rgb = MUTED_COLOR

            if proj["description"]:
                desc_p = doc.add_paragraph()
                desc_p.paragraph_format.space_after = Pt(10)
                desc_run = desc_p.add_run(proj["description"])
                desc_run.font.size = Pt(10)

    # ---------------- Education ----------------
    if education:
        _add_section_heading(doc, "Education")
        for edu in education:
            edu_p = doc.add_paragraph()
            edu_p.paragraph_format.space_after = Pt(2)
            edu_run = edu_p.add_run(f"{edu['degree']} — {edu['institute']}")
            edu_run.bold = True
            edu_run.font.size = Pt(10.5)

            year_p = doc.add_paragraph()
            year_p.paragraph_format.space_after = Pt(8)
            year_run = year_p.add_run(f"{edu['start_year']} – {edu['end_year']}")
            year_run.italic = True
            year_run.font.size = Pt(9.5)
            year_run.font.color.rgb = MUTED_COLOR

    # Convert the document to bytes without saving it to disk.
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
