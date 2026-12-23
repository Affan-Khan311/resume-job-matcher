
"""
Resume Parser: Extracts text from PDF and DOCX files.
"""
import io
import pdfplumber
import docx


def extract_text_from_pdf(file_bytes) -> str:
    """Extracts all available text from a PDF file."""
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file_bytes) -> str:
    """Extracts all available text from a DOCX file."""
    doc = docx.Document(io.BytesIO(file_bytes))
    text = "\n".join(para.text for para in doc.paragraphs)
    return text


def extract_resume_text(uploaded_file) -> str:
    """
    Extracts text from a Streamlit UploadedFile object.
    Calls the appropriate function based on the file type (PDF or DOCX).
    """
    file_bytes = uploaded_file.read()
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif file_name.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    else:
        raise ValueError("Only PDF and DOCX files are supported.")
