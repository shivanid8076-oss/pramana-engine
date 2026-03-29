"""
PDF Loader — extracts text facts from PDF files and inserts them into the KB.
Falls back to OCR (pytesseract + Pillow) when native text extraction fails.
"""
from __future__ import annotations

import hashlib
import os
import time
from typing import Dict, List

from .knowledge_base import KnowledgeBase
from .models         import Evidence, Fact, Pramana

# ─────────────────────────────────────────────────────────────────
#  Config
# ─────────────────────────────────────────────────────────────────

MIN_CHUNK_LEN  = 20    # Ignore chunks shorter than this
MAX_CHUNK_LEN  = 300   # Truncate long chunks
MAX_OCR_PAGES  = 20    # Limit OCR to avoid very long processing


# ─────────────────────────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────────────────────────

def _file_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65_536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _split_chunks(text: str) -> List[str]:
    """Split raw text into meaningful sentence-level chunks."""
    chunks: List[str] = []
    for para in text.splitlines():
        para = para.strip()
        if len(para) < MIN_CHUNK_LEN:
            continue
        # Naive sentence splitting
        for delim in (".", "!", "?"):
            para = para.replace(delim, delim + "|")
        for sent in para.split("|"):
            sent = sent.strip()
            if len(sent) >= MIN_CHUNK_LEN:
                chunks.append(sent[:MAX_CHUNK_LEN])
    return chunks


# ─────────────────────────────────────────────────────────────────
#  Main loader
# ─────────────────────────────────────────────────────────────────

def load_pdf_facts(path: str, authority: str, kb: KnowledgeBase) -> Dict:
    if not os.path.exists(path):
        return {"ok": False, "error": f"File not found: {path}",
                "facts_new": 0, "facts_accepted": 0,
                "rules_added": 0, "ocr_pages_used": 0}

    file_hash   = _file_hash(path)
    text_parts: List[str] = []
    ocr_pages   = 0

    # ── 1. Native PDF text extraction (PyPDF2) ─────────────────
    try:
        import PyPDF2
        with open(path, "rb") as fh:
            reader = PyPDF2.PdfReader(fh)
            for page in reader.pages:
                txt = page.extract_text() or ""
                if txt.strip():
                    text_parts.append(txt)
    except Exception:
        pass

    # ── 2. OCR fallback ────────────────────────────────────────
    if not text_parts:
        try:
            import pytesseract
            from PIL import Image

            # Try PyMuPDF (fitz) for page rasterisation
            try:
                import fitz  # type: ignore
                doc = fitz.open(path)
                for i in range(min(len(doc), MAX_OCR_PAGES)):
                    pix = doc[i].get_pixmap(dpi=150)
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    txt = pytesseract.image_to_string(img)
                    if txt.strip():
                        text_parts.append(txt)
                        ocr_pages += 1
            except ImportError:
                pass
        except Exception:
            pass

    if not text_parts:
        return {"ok": False, "error": "Could not extract text from PDF.",
                "facts_new": 0, "facts_accepted": 0,
                "rules_added": 0, "ocr_pages_used": 0}

    full_text  = "\n".join(text_parts)
    chunks     = _split_chunks(full_text)
    confidence = 0.85 if authority else 0.65

    facts_new      = 0
    facts_accepted = 0
    ts = time.time()

    for chunk in chunks:
        facts_new += 1
        fact = Fact(
            statement=chunk,
            is_true=True,
            evidence=Evidence(
                source=Pramana.SABDA,
                trace=authority or "PDF",
                confidence=confidence,
                timestamp=ts,
                source_hash=file_hash,
            ),
        )
        if kb.add_fact(fact):
            facts_accepted += 1

    return {
        "ok":             True,
        "file_hash":      file_hash,
        "facts_new":      facts_new,
        "facts_accepted": facts_accepted,
        "rules_added":    0,
        "ocr_pages_used": ocr_pages,
    }
