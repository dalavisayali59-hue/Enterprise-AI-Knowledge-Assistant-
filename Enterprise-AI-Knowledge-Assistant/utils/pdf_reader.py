import os
from pypdf import PdfReader
import docx

def extract_text_from_file(filepath):
    """
    Extract text content from PDF, DOCX, or TXT file formats.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    ext = filepath.rsplit(".", 1)[-1].lower()

    if ext == "pdf":
        return extract_text_from_pdf(filepath)
    elif ext == "docx":
        return extract_text_from_docx(filepath)
    elif ext == "txt":
        return extract_text_from_txt(filepath)
    else:
        raise ValueError(f"Unsupported file format: .{ext}")

def extract_text_from_pdf(filepath):
    reader = PdfReader(filepath)
    text_content = []
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if page_text:
            text_content.append(f"--- Page {i + 1} ---\n{page_text}")
    return "\n\n".join(text_content)

def extract_text_from_docx(filepath):
    doc = docx.Document(filepath)
    text_content = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
    return "\n".join(text_content)

def extract_text_from_txt(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()
