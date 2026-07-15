import io
import re
from typing import Optional

try:
    from pdfminer.high_level import extract_text
    PDFMINER_AVAILABLE = True
except ImportError:
    PDFMINER_AVAILABLE = False

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF bytes using available libraries."""
    text = ""
    
    if PDFMINER_AVAILABLE:
        try:
            text = extract_text(io.BytesIO(file_bytes))
            if text.strip():
                return text
        except Exception:
            pass
    
    if PYPDF2_AVAILABLE:
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception:
            pass
    
    return text


def clean_text(text: str) -> str:
    """Clean extracted PDF text."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    return text.strip()
