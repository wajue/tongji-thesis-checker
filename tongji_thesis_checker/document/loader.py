from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from tongji_thesis_checker.utils.libreoffice import convert_doc_to_docx
from .docx_reader import read_docx
from .model import ThesisDocument


def load_document(path: str | Path) -> ThesisDocument:
    source = Path(path)
    suffix = source.suffix.lower()
    if suffix == ".docx":
        return read_docx(source)
    if suffix == ".doc":
        with TemporaryDirectory(prefix="tongji-thesis-checker-") as temp_dir:
            converted = convert_doc_to_docx(source, temp_dir)
            document = read_docx(converted)
            document.path = str(source)
            document.metadata["converted_from"] = str(source)
            document.metadata["converted_docx"] = str(converted)
            return document
    if suffix != ".docx":
        raise ValueError("当前支持 .docx 和 .doc 文件。")
    return read_docx(source)
