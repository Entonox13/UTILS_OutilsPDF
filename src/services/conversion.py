from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

from PIL import Image, UnidentifiedImageError


def image_to_pdf(image_path: Path, temp_dir: Optional[Path] = None) -> Optional[Path]:
    try:
        with Image.open(image_path) as im:
            if im.mode not in ("RGB", "L"):
                im = im.convert("RGB")

            # Create temp file path
            base_name = image_path.stem + ".pdf"
            if temp_dir is None:
                tmp = tempfile.NamedTemporaryFile(prefix="collage_", suffix=".pdf", delete=False)
                out_path = Path(tmp.name)
                tmp.close()
            else:
                temp_dir.mkdir(parents=True, exist_ok=True)
                out_path = temp_dir / base_name

            # Save as PDF; optimize to keep size small
            im.save(out_path, format="PDF", resolution=150.0)
            return out_path
    except (OSError, UnidentifiedImageError):
        return None


