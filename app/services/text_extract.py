# app/services/text_extract.py
from __future__ import annotations
from pathlib import Path
from typing import Tuple
import io

def _read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def _read_docx(path: Path) -> str:
    try:
        from docx import Document
    except ImportError:
        return ""
    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs)

def _read_pdf_pypdf2(path: Path) -> str:
    try:
        import PyPDF2
    except ImportError:
        return ""
    out = []
    with open(path, "rb") as f:
        pdf = PyPDF2.PdfReader(f)
        for page in pdf.pages:
            try:
                out.append(page.extract_text() or "")
            except Exception:
                continue
    return "\n".join(out).strip()

def _read_pdf_pdfminer(path: Path) -> str:
    # fallback when PyPDF2 returns empty (image-based or tricky layout)
    try:
        from pdfminer.high_level import extract_text as pdfminer_extract
    except ImportError:
        return ""
    try:
        return (pdfminer_extract(str(path)) or "").strip()
    except Exception:
        return ""

def extract_text(filepath: str) -> Tuple[str, int]:
    """
    Returns (text, num_bytes). Tries multiple strategies for PDFs.
    """
    p = Path(filepath)
    raw = p.read_bytes()
    num_bytes = len(raw)

    suffix = p.suffix.lower()
    text = ""
    if suffix == ".txt":
        text = _read_txt(p)
    elif suffix in {".docx"}:
        text = _read_docx(p)
    elif suffix == ".pdf":
        # try both extractors; pick the longer result
        t1 = _read_pdf_pypdf2(p)
        t2 = _read_pdf_pdfminer(p)
        text = t1 if len(t1) >= len(t2) else t2
    else:
        # default: try utf-8 text
        try:
            text = raw.decode("utf-8", errors="ignore")
        except Exception:
            text = ""

    return text.strip(), num_bytes
