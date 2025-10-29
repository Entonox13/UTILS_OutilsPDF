from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional


def create_text_overlay(
    page_width: float,
    page_height: float,
    text: str,
    font_name: str = "Helvetica",
    font_size: int = 16,
    margin_left: float = 6.0,
    margin_top: float = 25.0,
) -> Optional[Path]:
    try:
        from reportlab.lib.pagesizes import portrait
        from reportlab.pdfgen import canvas
    except Exception:
        return None

    tmp = tempfile.NamedTemporaryFile(prefix="overlay_", suffix=".pdf", delete=False)
    tmp_path = Path(tmp.name)
    tmp.close()

    # ReportLab uses points; we match PDF coordinate system
    width = float(page_width)
    height = float(page_height)

    c = canvas.Canvas(str(tmp_path), pagesize=(width, height))
    try:
        c.setFont(font_name, font_size)
        # y coordinate from bottom; for top margin: height - margin_top
        x = margin_left
        y = height - margin_top
        # Red text
        c.setFillColorRGB(1, 0, 0)
        c.drawString(x, y, text)
        c.showPage()
        c.save()
        return tmp_path
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
        return None


