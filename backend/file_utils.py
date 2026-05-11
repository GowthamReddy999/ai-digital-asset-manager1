import os
from PyPDF2 import PdfReader
from pptx import Presentation

def extract_text_from_pdf(file_path: str):
    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            t = page.extract_text()
            if t: text += t + " "
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def extract_text_from_ppt(file_path: str):
    text = ""
    try:
        prs = Presentation(file_path)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + " "
    except Exception as e:
        print(f"Error reading PPT: {e}")
    return text

def process_file_content(file_path: str, file_type: str):
    text = ""
    if file_type == 'application/pdf':
        text = extract_text_from_pdf(file_path)
    elif file_type in ['application/vnd.openxmlformats-officedocument.presentationml.presentation', 'application/vnd.ms-powerpoint']:
        text = extract_text_from_ppt(file_path)
    else:
        # Attempt to read as a text file (.c, .py, .txt, .md, etc.)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except Exception:
            pass # Not a text file or not UTF-8
    return text
