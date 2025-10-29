from __future__ import annotations

import platform
import shutil
import subprocess
from pathlib import Path
from typing import Optional


def is_libreoffice_available() -> bool:
    return shutil.which("soffice") is not None


def convert_with_libreoffice(input_path: Path, output_dir: Path) -> Optional[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        "soffice",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_dir),
        str(input_path),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            return None
        # LibreOffice writes to outdir with same base name but .pdf
        out_path = output_dir / (input_path.stem + ".pdf")
        return out_path if out_path.exists() else None
    except Exception:
        return None


def is_ms_office_available() -> bool:
    if platform.system().lower() != "windows":
        return False
    try:
        import win32com.client  # type: ignore[unused-ignore]  # noqa: F401
    except Exception:
        return False
    return True


def _mso_word_to_pdf(doc_path: Path, output_pdf: Path) -> bool:
    import win32com.client  # type: ignore[unused-ignore]
    wd_export_format_pdf = 17
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(str(doc_path))
        doc.ExportAsFixedFormat(OutputFileName=str(output_pdf), ExportFormat=wd_export_format_pdf)
        doc.Close(False)
        return output_pdf.exists()
    finally:
        word.Quit()


def _mso_excel_to_pdf(xls_path: Path, output_pdf: Path) -> bool:
    import win32com.client  # type: ignore[unused-ignore]
    xl_type_pdf = 0
    excel = win32com.client.Dispatch("Excel.Application")
    excel.Visible = False
    try:
        wb = excel.Workbooks.Open(str(xls_path))
        wb.ExportAsFixedFormat(Type=xl_type_pdf, Filename=str(output_pdf))
        wb.Close(False)
        return output_pdf.exists()
    finally:
        excel.Quit()


def _mso_powerpoint_to_pdf(ppt_path: Path, output_pdf: Path) -> bool:
    import win32com.client  # type: ignore[unused-ignore]
    pp_save_as_pdf = 32
    powerpoint = win32com.client.Dispatch("PowerPoint.Application")
    powerpoint.Visible = True
    try:
        pres = powerpoint.Presentations.Open(str(ppt_path), WithWindow=False)
        pres.SaveAs(str(output_pdf), pp_save_as_pdf)
        pres.Close()
        return output_pdf.exists()
    finally:
        powerpoint.Quit()


def convert_with_msoffice(input_path: Path, output_dir: Path) -> Optional[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / (input_path.stem + ".pdf")
    suffix = input_path.suffix.lower()
    try:
        if suffix in (".doc", ".docx"):
            ok = _mso_word_to_pdf(input_path, out_path)
        elif suffix in (".xls", ".xlsx"):
            ok = _mso_excel_to_pdf(input_path, out_path)
        elif suffix in (".ppt", ".pptx"):
            ok = _mso_powerpoint_to_pdf(input_path, out_path)
        else:
            return None
        return out_path if ok else None
    except Exception:
        return None


def convert_office_to_pdf(input_path: Path, temp_dir: Path, on_log: Optional[callable] = None) -> Optional[Path]:
    temp_dir.mkdir(parents=True, exist_ok=True)

    if is_libreoffice_available():
        if on_log:
            on_log("Using LibreOffice for Office-to-PDF conversion")
        out = convert_with_libreoffice(input_path, temp_dir)
        if out is not None:
            return out

    if is_ms_office_available():
        if on_log:
            on_log("Using Microsoft Office (COM) for Office-to-PDF conversion")
        out = convert_with_msoffice(input_path, temp_dir)
        if out is not None:
            return out

    if on_log:
        on_log("No Office conversion engine available. Install LibreOffice or MS Office to enable conversion.")
    return None


