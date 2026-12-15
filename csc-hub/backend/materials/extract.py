"""Turn uploaded files, web pages and pasted text into clean plain text."""
import io
import re
from pathlib import Path

from bs4 import BeautifulSoup

ALLOWED_EXT = {'.pdf', '.docx', '.pptx', '.txt', '.md'}
MAX_PDF_PAGES = 400


class ExtractError(ValueError):
    """A problem with the material that is safe to show to the student."""


def clean_text(text: str) -> str:
    text = text.replace('\x00', '')
    text = re.sub(r'[ \t\r\f\v]+', ' ', text)
    text = re.sub(r' ?\n ?', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def from_pdf(data: bytes) -> str:
    from pypdf import PdfReader
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise ExtractError('This PDF is password-protected. Remove the password or paste the text instead.')
        pages = [(p.extract_text() or '') for p in reader.pages[:MAX_PDF_PAGES]]
    except ExtractError:
        raise
    except Exception:
        raise ExtractError('Could not read this PDF. Try another copy, or paste the text instead.')
    return '\n\n'.join(pages)


def from_docx(data: bytes) -> str:
    from docx import Document
    try:
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(' | '.join(c.text.strip() for c in row.cells))
    except Exception:
        raise ExtractError('Could not read this Word file. Is it a valid .docx?')
    return '\n'.join(parts)


def from_pptx(data: bytes) -> str:
    from pptx import Presentation
    try:
        prs = Presentation(io.BytesIO(data))
        parts = []
        for n, slide in enumerate(prs.slides, start=1):
            parts.append(f'Slide {n}')
            for shape in slide.shapes:
                if getattr(shape, 'has_text_frame', False) and shape.has_text_frame:
                    parts.append(shape.text_frame.text)
                if getattr(shape, 'has_table', False) and shape.has_table:
                    for row in shape.table.rows:
                        parts.append(' | '.join(c.text.strip() for c in row.cells))
            if slide.has_notes_slide:
                parts.append(slide.notes_slide.notes_text_frame.text)
    except Exception:
        raise ExtractError('Could not read this PowerPoint file. Is it a valid .pptx?')
    return '\n'.join(parts)


def from_text(data: bytes) -> str:
    return data.decode('utf-8', errors='replace')


def extract_file(filename: str, data: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise ExtractError('Unsupported file type. Upload a PDF, Word (.docx), PowerPoint (.pptx), .txt or .md file.')
    if ext == '.pdf':
        return from_pdf(data)
    if ext == '.docx':
        return from_docx(data)
    if ext == '.pptx':
        return from_pptx(data)
    return from_text(data)


def html_to_text(body: bytes):
    """Return (title, text) for an HTML page."""
    soup = BeautifulSoup(body, 'html.parser')
    title = soup.title.get_text(strip=True) if soup.title else ''
    for tag in soup(['script', 'style', 'noscript', 'nav', 'footer', 'header', 'aside', 'form', 'svg']):
        tag.decompose()
    main = soup.find('article') or soup.find('main') or soup.body or soup
    return title, main.get_text('\n')
