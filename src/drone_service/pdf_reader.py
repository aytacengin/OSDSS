"""Local PDF page reading and PNG export. No OCR, uploads or viewer process.

Optional dependencies: install the ``boards`` extra. PDF text is document text,
not an inferred netlist, component map or electrical schematic interpretation.
"""

import hashlib
import math
from contextlib import closing
from pathlib import Path


def _backend():
    try:
        import pypdfium2
        return pypdfium2
    except ImportError as error:
        raise ValueError('PDF support needs: python -m pip install ".[boards]"') from error


def _source(path: str | Path) -> Path:
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("PDF source must be a file")
    if path.stat().st_size > 200 * 1024 * 1024:
        raise ValueError("PDF exceeds the 200 MiB reader limit")
    with path.open("rb") as stream:
        if b"%PDF-" not in stream.read(1024):
            raise ValueError("File does not contain a PDF header")
    return path


def _page_index(page: int, count: int) -> int:
    if type(page) is not int or not 1 <= page <= count:
        raise ValueError(f"Page must be between 1 and {count}")
    return page - 1


def read_pdf(path: str | Path, *, page: int = 1) -> dict:
    """Inspect one 1-based page. Empty text is not proof of a blank page."""
    source = _source(path)
    pdfium = _backend()
    try:
        with pdfium.PdfDocument(source) as document:
            count = len(document)
            with closing(document[_page_index(page, count)]) as pdf_page:
                width, height = pdf_page.get_size()
                with closing(pdf_page.get_textpage()) as text_page:
                    text = text_page.get_text_bounded()
        with source.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
    except pdfium.PdfiumError as error:
        raise ValueError(f"Unable to read PDF: {error}") from error
    return {"format": "pdf", "filename": source.name, "sha256": digest,
            "page_count": count, "page": page, "width_points": width, "height_points": height,
            "text": text, "has_extractable_text": bool(text.strip()),
            "scope": "PDF page text and dimensions; no OCR or electrical connectivity inference"}


def render_pdf(path: str | Path, output: str | Path, *, page: int = 1, scale: float = 2.0) -> dict:
    """Export one PDF page to a new PNG without overwriting an existing file."""
    source = _source(path)
    destination = Path(output).resolve()
    if destination.suffix.lower() != ".png":
        raise ValueError("PDF preview output must have a .png extension")
    if destination.exists():
        raise ValueError("Output already exists; choose a new PNG path")
    if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not math.isfinite(scale) or not 0 < scale <= 8:
        raise ValueError("Scale must be finite and greater than 0, up to 8")
    pdfium = _backend()
    try:
        with pdfium.PdfDocument(source) as document:
            with closing(document[_page_index(page, len(document))]) as pdf_page:
                width, height = pdf_page.get_size()
                if math.ceil(width * scale) * math.ceil(height * scale) > 25_000_000:
                    raise ValueError("Preview exceeds 25 megapixels; choose a smaller scale")
                with closing(pdf_page.render(scale=scale)) as bitmap:
                    image = bitmap.to_pil()
                    size = image.size
                    with destination.open("xb") as stream:
                        image.save(stream, format="PNG")
                    image.close()
    except ImportError as error:
        raise ValueError('PNG export needs: python -m pip install ".[boards]"') from error
    except pdfium.PdfiumError as error:
        raise ValueError(f"Unable to render PDF: {error}") from error
    return {"output": str(destination), "page": page, "width_pixels": size[0], "height_pixels": size[1],
            "scope": "Local PDF page preview; source file unchanged"}
