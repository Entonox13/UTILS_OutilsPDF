from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Sequence, Tuple


PDF_EXTENSIONS: Tuple[str, ...] = (".pdf",)
IMAGE_EXTENSIONS: Tuple[str, ...] = (".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".gif")
OFFICE_EXTENSIONS: Tuple[str, ...] = (
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".odt",
    ".ods",
    ".odp",
)
SUPPORTED_EXTENSIONS: Tuple[str, ...] = PDF_EXTENSIONS + IMAGE_EXTENSIONS + OFFICE_EXTENSIONS


def is_supported(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS


def discover_supported_files(source_dir: Path, recurse: bool = False) -> List[Path]:
    if not source_dir.exists() or not source_dir.is_dir():
        return []
    candidates: Iterable[Path]
    if recurse:
        candidates = (p for p in source_dir.rglob("*") if p.is_file())
    else:
        candidates = (p for p in source_dir.glob("*") if p.is_file())

    files = [p.resolve() for p in candidates if is_supported(p)]
    files.sort(key=lambda p: p.name.lower())
    return files


def is_pdf(path: Path) -> bool:
    return path.suffix.lower() in PDF_EXTENSIONS


def is_image(path: Path) -> bool:
    return path.suffix.lower() in IMAGE_EXTENSIONS


def is_office_document(path: Path) -> bool:
    return path.suffix.lower() in OFFICE_EXTENSIONS


