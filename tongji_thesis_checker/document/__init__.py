from .docx_reader import read_docx
from .model import (
    HeaderFooterInfo,
    HeadingInfo,
    ImageInfo,
    ParagraphInfo,
    SectionInfo,
    TableInfo,
    ThesisDocument,
    TocEntry,
)

__all__ = [
    "HeaderFooterInfo",
    "HeadingInfo",
    "ImageInfo",
    "ParagraphInfo",
    "SectionInfo",
    "TableInfo",
    "ThesisDocument",
    "TocEntry",
    "read_docx",
]
