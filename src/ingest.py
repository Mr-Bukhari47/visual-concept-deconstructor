"""In-memory ingestion for pasted text, images (JPG/PNG/HEIC), and PDF documents."""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from typing import Optional

from PIL import Image
from pypdf import PdfReader

from src.config import MAX_IMAGE_BYTES, MAX_IMAGE_EDGE, MAX_PDF_BYTES, MAX_TEXT_CHARS, MIN_TEXT_CHARS

try:
    import pillow_heif

    pillow_heif.register_heif_opener()
except Exception:
    pass


@dataclass
class IngestedInput:
    kind: str  # "text" | "image" | "pdf"
    text: str = ""
    full_text: str = ""
    image_b64: Optional[str] = None
    image_mime: str = "image/jpeg"
    filename: str = ""
    page_count: int = 0
    warning: str = ""
    error: str = ""


def validate_text_input(text: str) -> IngestedInput:
    cleaned = (text or "").strip()
    if len(cleaned) < MIN_TEXT_CHARS:
        return IngestedInput(
            kind="text",
            error=f"Please enter at least {MIN_TEXT_CHARS} characters so there's enough context to analyze.",
        )
    if len(cleaned) > MAX_TEXT_CHARS:
        return IngestedInput(
            kind="text",
            text=cleaned[:MAX_TEXT_CHARS],
            warning=f"Text was trimmed to {MAX_TEXT_CHARS:,} characters to stay fast on free models.",
        )
    return IngestedInput(kind="text", text=cleaned)


def process_image_bytes(raw_bytes: bytes, filename: str = "image") -> IngestedInput:
    """Validate and downscale image strictly in memory (never written to disk)."""
    if not raw_bytes:
        return IngestedInput(kind="image", filename=filename, error="The uploaded image is empty.")
    if len(raw_bytes) > MAX_IMAGE_BYTES:
        return IngestedInput(
            kind="image",
            filename=filename,
            error="Image is larger than 200 MB. Please upload a smaller photo or crop the page.",
        )
    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img = img.convert("RGB")
            w, h = img.size
            if max(w, h) > MAX_IMAGE_EDGE:
                scale = MAX_IMAGE_EDGE / float(max(w, h))
                img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=85, optimize=True)
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return IngestedInput(
            kind="image",
            image_b64=b64,
            image_mime="image/jpeg",
            filename=filename,
        )
    except Exception as exc:
        return IngestedInput(
            kind="image",
            filename=filename,
            error=f"Couldn't read that image file ({exc}). Try a JPG or PNG photo.",
        )


def process_pdf_bytes(raw_bytes: bytes, filename: str = "document.pdf") -> IngestedInput:
    """Extract text from an uploaded PDF in memory (never written to disk)."""
    if not raw_bytes:
        return IngestedInput(kind="pdf", filename=filename, error="The uploaded PDF is empty.")
    if len(raw_bytes) > MAX_PDF_BYTES:
        return IngestedInput(
            kind="pdf",
            filename=filename,
            error="PDF is larger than 200 MB. Please upload a smaller file or a screenshot of the page.",
        )
    try:
        reader = PdfReader(io.BytesIO(raw_bytes))
        pages_text = []
        for idx, page in enumerate(reader.pages[:120]):
            extracted = (page.extract_text() or "").strip()
            if extracted:
                pages_text.append(f"[Page {idx + 1}]\n{extracted}")
        full_combined = "\n\n".join(pages_text).strip()
        if not full_combined:
            return IngestedInput(
                kind="pdf",
                filename=filename,
                page_count=len(reader.pages),
                error=(
                    "This PDF looks scanned (no selectable text found). "
                    "Please upload a photo/screenshot of the page or paste the text instead."
                ),
            )
        warning = ""
        if len(reader.pages) > 120:
            warning = f"Indexed the first 120 of {len(reader.pages)} pages into the RAG knowledge base."
        trimmed = full_combined[:MAX_TEXT_CHARS]
        if len(full_combined) > MAX_TEXT_CHARS:
            warning = (warning + " " if warning else "") + (
                f"Direct preview trimmed to {MAX_TEXT_CHARS:,} chars; full extracted pages are searchable via RAG."
            )
        return IngestedInput(
            kind="pdf",
            text=trimmed,
            full_text=full_combined,
            filename=filename,
            page_count=len(reader.pages),
            warning=warning,
        )
    except Exception as exc:
        return IngestedInput(
            kind="pdf",
            filename=filename,
            error=f"Couldn't read that PDF ({exc}). Try exporting a clean copy or uploading a screenshot.",
        )
