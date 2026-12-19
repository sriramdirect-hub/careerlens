import os

from PyPDF2 import PdfReader


def extract_text_from_pdf(path):
    """Read the text of a PDF, then delete the file. The text is saved in the
    database, so the PDF itself is not kept (good for privacy, and hosts such
    as Render erase uploaded files anyway)."""
    try:
        reader = PdfReader(path)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    except Exception:
        return ""  # damaged or protected PDF: no text found
    finally:
        try:
            os.remove(path)
        except OSError:
            pass