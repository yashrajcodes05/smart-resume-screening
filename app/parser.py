"""
Resume Parser
Reads .pdf, .docx, and .txt files → raw text strings.
Falls back to plain-text for any unsupported format.
"""

import os
import re
from typing import Optional


# ─────────────────────────────────────────────
#  OPTIONAL HEAVY PARSERS (graceful fallback)
# ─────────────────────────────────────────────

def _try_import(name):
    try:
        import importlib
        return importlib.import_module(name)
    except ImportError:
        return None


def extract_text_from_pdf(path: str) -> str:
    """Extract text from PDF using pdfminer.six (preferred) or PyPDF2."""
    pdfminer = _try_import("pdfminer.high_level")
    if pdfminer:
        try:
            return pdfminer.extract_text(path) or ""
        except Exception:
            pass

    pypdf2 = _try_import("PyPDF2")
    if pypdf2:
        try:
            text_parts = []
            with open(path, "rb") as f:
                reader = pypdf2.PdfReader(f)
                for page in reader.pages:
                    text_parts.append(page.extract_text() or "")
            return "\n".join(text_parts)
        except Exception:
            pass

    return f"[PDF parser not available. Install pdfminer.six: pip install pdfminer.six]"


def extract_text_from_docx(path: str) -> str:
    """Extract text from .docx using python-docx."""
    docx = _try_import("docx")
    if docx:
        try:
            doc = docx.Document(path)
            return "\n".join(p.text for p in doc.paragraphs)
        except Exception as e:
            return f"[DOCX parse error: {e}]"
    return "[python-docx not installed. Run: pip install python-docx]"


def extract_text_from_txt(path: str) -> str:
    """Read plain text file."""
    encodings = ["utf-8", "latin-1", "cp1252"]
    for enc in encodings:
        try:
            with open(path, "r", encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, IOError):
            continue
    return ""


# ─────────────────────────────────────────────
#  UNIFIED PARSER
# ─────────────────────────────────────────────

def parse_resume_file(path: str) -> str:
    """
    Auto-detect file type and extract text.
    Supported: .pdf, .docx, .doc, .txt
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {path}")

    ext = os.path.splitext(path)[1].lower()

    if ext == ".pdf":
        return extract_text_from_pdf(path)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(path)
    elif ext == ".txt":
        return extract_text_from_txt(path)
    else:
        # Try plain text as last resort
        try:
            return extract_text_from_txt(path)
        except Exception:
            return f"[Unsupported file type: {ext}]"


def parse_resume_folder(folder: str, extensions=(".pdf", ".docx", ".txt")) -> list:
    """
    Parse all resumes inside a folder.
    Returns list of dicts: {name, path, text}
    """
    if not os.path.isdir(folder):
        raise NotADirectoryError(f"Not a directory: {folder}")

    results = []
    for filename in sorted(os.listdir(folder)):
        ext = os.path.splitext(filename)[1].lower()
        if ext in extensions:
            filepath = os.path.join(folder, filename)
            text = parse_resume_file(filepath)
            candidate_name = _name_from_filename(filename)
            results.append({
                "name": candidate_name,
                "path": filepath,
                "filename": filename,
                "text": text,
            })
    return results


def _name_from_filename(filename: str) -> str:
    """Convert 'john_doe_resume.pdf' → 'John Doe'."""
    base = os.path.splitext(filename)[0]
    base = re.sub(r'[_\-]', ' ', base)
    base = re.sub(r'(resume|cv)', '', base, flags=re.IGNORECASE)
    return base.strip().title() or filename


# ─────────────────────────────────────────────
#  JOB DESCRIPTION HELPERS
# ─────────────────────────────────────────────

def load_job_description(path: str) -> str:
    """Load a JD from .txt / .docx / .pdf."""
    return parse_resume_file(path)


def load_job_description_text(text: str) -> str:
    """Pass-through for raw text JD."""
    return text.strip()
