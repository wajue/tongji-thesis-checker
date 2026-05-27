from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class SectionInfo:
    index: int
    page_width_cm: float | None = None
    page_height_cm: float | None = None
    margin_top_cm: float | None = None
    margin_bottom_cm: float | None = None
    margin_left_cm: float | None = None
    margin_right_cm: float | None = None
    header_distance_cm: float | None = None
    footer_distance_cm: float | None = None
    gutter_cm: float | None = None


@dataclass(slots=True)
class ParagraphInfo:
    index: int
    text: str
    style_name: str | None = None
    detected_type: str | None = None
    outline_level: int | None = None
    font_name: str | None = None
    east_asia_font: str | None = None
    font_size_pt: float | None = None
    bold: bool | None = None
    alignment: str | None = None
    first_line_indent_pt: float | None = None
    line_spacing_pt: float | None = None
    space_before_pt: float | None = None
    space_after_pt: float | None = None
    has_image: bool = False


@dataclass(slots=True)
class TableInfo:
    index: int
    block_index: int
    rows: int
    columns: int
    text: str
    preceding_paragraph_index: int | None = None
    following_paragraph_index: int | None = None


@dataclass(slots=True)
class ImageInfo:
    index: int
    paragraph_index: int
    block_index: int


@dataclass(slots=True)
class HeaderFooterInfo:
    section_index: int
    kind: str
    text: str


@dataclass(slots=True)
class TocEntry:
    paragraph_index: int
    raw_text: str
    number: str | None
    title: str
    page: str | None
    level: int | None = None


@dataclass(slots=True)
class HeadingInfo:
    paragraph_index: int
    level: int
    number: str | None
    title: str
    raw_text: str


@dataclass(slots=True)
class ThesisDocument:
    path: str
    sections: list[SectionInfo] = field(default_factory=list)
    paragraphs: list[ParagraphInfo] = field(default_factory=list)
    tables: list[TableInfo] = field(default_factory=list)
    images: list[ImageInfo] = field(default_factory=list)
    headers: list[HeaderFooterInfo] = field(default_factory=list)
    footers: list[HeaderFooterInfo] = field(default_factory=list)
    toc_entries: list[TocEntry] = field(default_factory=list)
    headings: list[HeadingInfo] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return Path(self.path).name

    def text(self) -> str:
        return "\n".join(p.text for p in self.paragraphs if p.text)
