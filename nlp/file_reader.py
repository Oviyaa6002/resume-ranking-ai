from pdfminer.high_level import extract_text
import docx

def read_resume(file_path):
    if file_path.endswith(".pdf"):
        return extract_text(file_path)

    elif file_path.endswith(".docx"):
        doc = docx.Document(file_path)
        return " ".join([para.text for para in doc.paragraphs])

    else:
        return ""
