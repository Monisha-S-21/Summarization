import re
import PyPDF2
from io import BytesIO

def clean_text(text):
    """
    Cleans text by removing extra whitespace and normalizing.
    """
    if not text:
        return ""
    
    # Replace multiple newlines/tabs with a single space or newline
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_text_from_pdf(file_bytes):
    """
    Extracts text from a PDF file (bytes).
    """
    try:
        reader = PyPDF2.PdfReader(BytesIO(file_bytes))
        text = []
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text.append(content)
        return "\n".join(text)
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""
