from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def find_libreoffice() -> str | None:
    return shutil.which("soffice") or shutil.which("libreoffice")


def convert_doc_to_docx(input_path: str | Path, output_dir: str | Path) -> Path:
    source = Path(input_path).resolve()
    target_dir = Path(output_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []
    try:
        return convert_doc_to_docx_with_libreoffice(source, target_dir)
    except Exception as exc:
        errors.append(f"LibreOffice转换失败：{exc}")
    try:
        return convert_doc_to_docx_with_word_com(source, target_dir)
    except Exception as exc:
        errors.append(f"Microsoft Word转换失败：{exc}")
    raise RuntimeError(
        "无法将 .doc 转换为 .docx。请安装 LibreOffice，或在 Windows 上安装 Microsoft Word 后重试。"
        + "；".join(errors)
    )


def convert_doc_to_docx_with_libreoffice(input_path: str | Path, output_dir: str | Path) -> Path:
    executable = find_libreoffice()
    if executable is None:
        raise RuntimeError("未找到 LibreOffice/soffice，无法在当前环境转换 .doc。")
    source = Path(input_path).resolve()
    target_dir = Path(output_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            executable,
            "--headless",
            "--convert-to",
            "docx",
            "--outdir",
            str(target_dir),
            str(source),
        ],
        check=True,
    )
    target = target_dir / f"{source.stem}.docx"
    if not target.exists():
        raise RuntimeError(f"转换完成但未找到输出文件：{target}")
    return target


def convert_doc_to_docx_with_word_com(input_path: str | Path, output_dir: str | Path) -> Path:
    source = Path(input_path).resolve()
    target_dir = Path(output_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{source.stem}.docx"
    word = None
    document = None
    try:
        import pythoncom  # type: ignore
        import win32com.client  # type: ignore

        pythoncom.CoInitialize()
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        document = word.Documents.Open(str(source), ReadOnly=True, AddToRecentFiles=False)
        document.SaveAs2(str(target), FileFormat=16)
    finally:
        if document is not None:
            document.Close(False)
        if word is not None:
            word.Quit()
        try:
            pythoncom.CoUninitialize()  # type: ignore[name-defined]
        except Exception:
            pass
    if not target.exists():
        raise RuntimeError(f"转换完成但未找到输出文件：{target}")
    return target
