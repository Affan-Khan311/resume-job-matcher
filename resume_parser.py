"""
Resume Parser: PDF aur DOCX files se text extract karta hai.
"""
import io
import pdfplumber
import docx


def extract_text_from_pdf(file_bytes) -> str:
    """PDF file (bytes) se saara text nikalta hai."""
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file_bytes) -> str:
    """DOCX file (bytes) se saara text nikalta hai."""
    doc = docx.Document(io.BytesIO(file_bytes))
    text = "\n".join(para.text for para in doc.paragraphs)
    return text


def extract_resume_text(uploaded_file) -> str:
    """
    Streamlit ke UploadedFile object se text extract karta hai.
    File type (pdf/docx) ke hisaab se sahi function call karta hai.
    """
    file_bytes = uploaded_file.read()
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif file_name.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    else:
        raise ValueError("Sirf PDF ya DOCX files supported hain.")