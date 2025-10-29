from __future__ import annotations

import logging
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Iterable, List, Optional, Dict

from pypdf import PdfReader, PdfWriter

from .conversion import image_to_pdf
from utils.files import is_image, is_office_document
from .office_conversion import convert_office_to_pdf
from .overlay import create_text_overlay


LOGGER = logging.getLogger(__name__)


def should_drop_page(page) -> bool:
    try:
        text = page.extract_text() or ""
        if text.strip():
            return False
    except Exception:
        pass
    try:
        resources = page.get("/Resources")
        if resources:
            xobj = resources.get("/XObject")
            if xobj and len(list(xobj.keys())) > 0:
                return False
    except Exception:
        pass
    # If no text and no XObject images detected, consider blank
    return True


def merge_sources_to_pdf(
    files: Iterable[Path],
    output_path: Path,
    on_progress: Optional[Callable[[int, int, Optional[str]], None]] = None,
    on_log: Optional[Callable[[str], None]] = None,
    remove_blank_pages: bool = False,
    add_first_page_label: bool = False,
    file_to_label: Optional[Dict[Path, str]] = None,
) -> Path:
    all_files: List[Path] = list(files)
    total = len(all_files)
    done = 0

    def progress(note: Optional[str] = None) -> None:
        nonlocal done
        if on_progress:
            on_progress(done, total, note)

    temp_dir = Path(tempfile.mkdtemp(prefix="collage_pdf_"))
    temp_created: List[Path] = []
    writer = PdfWriter()

    try:
        for src in all_files:
            note = f"Processing: {src.name}"
            if on_log:
                on_log(note)
            progress(note)

            cur_pdf: Optional[Path] = None
            if is_image(src):
                cur_pdf = image_to_pdf(src, temp_dir=temp_dir)
                if cur_pdf is None:
                    if on_log:
                        on_log(f"Skipped unreadable image: {src.name}")
                    done += 1
                    progress()
                    continue
                temp_created.append(cur_pdf)
            elif is_office_document(src):
                cur_pdf = convert_office_to_pdf(src, temp_dir=temp_dir, on_log=on_log)
                if cur_pdf is None:
                    if on_log:
                        on_log(f"Skipped unsupported Office document (no engine): {src.name}")
                    done += 1
                    progress()
                    continue
                temp_created.append(cur_pdf)
            else:
                cur_pdf = src

            try:
                reader = PdfReader(str(cur_pdf))
                if reader.is_encrypted:
                    try:
                        reader.decrypt("")  # attempt empty password
                    except Exception:  # noqa: BLE001
                        if on_log:
                            on_log(f"Skipped encrypted PDF: {src.name}")
                        done += 1
                        progress()
                        continue

                for idx, page in enumerate(reader.pages):
                    try:
                        if remove_blank_pages and should_drop_page(page):
                            continue
                        if add_first_page_label and idx == 0:
                            try:
                                width = float(page.mediabox.width)
                                height = float(page.mediabox.height)
                                label_text = src.stem
                                if file_to_label and src in file_to_label:
                                    label_text = file_to_label[src]
                                overlay_path = create_text_overlay(
                                    page_width=width,
                                    page_height=height,
                                    text=label_text,
                                    font_name="Helvetica",
                                    font_size=16,
                                    margin_left=6.0,
                                    margin_top=25.0,
                                )
                                if overlay_path is not None and overlay_path.exists():
                                    ordr = PdfReader(str(overlay_path))
                                    overlay_page = ordr.pages[0]
                                    page.merge_page(overlay_page)
                            except Exception:
                                if on_log:
                                    on_log("Failed to apply first-page label; continuing without label")
                        writer.add_page(page)
                    except Exception as exc:
                        if on_log:
                            on_log(f"Skipped a page in {src.name}: {exc}")
            except Exception as exc:  # noqa: BLE001
                if on_log:
                    on_log(f"Skipped corrupt/unsupported PDF: {src.name} ({exc})")
            finally:
                done += 1
                progress()

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("wb") as f:
            writer.write(f)

        if on_log:
            on_log(f"Merged {done} file(s).")
        return output_path
    finally:
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception:  # noqa: BLE001
            LOGGER.warning("Failed to cleanup temp dir: %s", temp_dir)


