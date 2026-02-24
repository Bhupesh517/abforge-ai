import os
from PyPDF2 import PdfReader
from docx import Document


MAX_CHAR_LIMIT = 8000   # cost control


def extract_text_from_file(file_path):
    text = ""

    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        for page in reader.pages:
            text += page.extract_text() or ""

    elif file_path.endswith(".docx"):
        doc = Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"

    # Clean & limit size
    text = text.strip()

    if len(text) > MAX_CHAR_LIMIT:
        text = text[:MAX_CHAR_LIMIT]

    return text