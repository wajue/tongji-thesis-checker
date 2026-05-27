from __future__ import annotations

import re
from pathlib import Path
from typing import Iterator

from docx import Document
from docx.document import Document as DocxDocument
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

from tongji_thesis_checker.utils.numbering import chinese_to_int
from tongji_thesis_checker.utils.regex import CHAPTER_RE, SECTION_RE
from tongji_thesis_checker.utils.unit import cm, pt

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
from .xml_reader import ascii_font, east_asia_font


def iter_block_items(document: DocxDocument) -> Iterator[Paragraph | Table]:
    parent_elm = document.element.body
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, document)
        elif isinstance(child, CT_Tbl):
            yield Table(child, document)


def read_docx(path: str | Path) -> ThesisDocument:
    source = Path(path)
    docx = Document(str(source))
    paragraphs: list[ParagraphInfo] = []
    tables: list[TableInfo] = []
    images: list[ImageInfo] = []
    paragraph_block: dict[int, int] = {}
    last_paragraph_index: int | None = None
    block_index = 0

    for block in iter_block_items(docx):
        if isinstance(block, Paragraph):
            info = _read_paragraph(block, len(paragraphs))
            paragraphs.append(info)
            paragraph_block[info.index] = block_index
            if info.has_image:
                images.append(
                    ImageInfo(
                        index=len(images),
                        paragraph_index=info.index,
                        block_index=block_index,
                    )
                )
            last_paragraph_index = info.index
        else:
            table = _read_table(block, len(tables), block_index, last_paragraph_index)
            tables.append(table)
        block_index += 1

    _link_following_paragraphs(tables, paragraphs, paragraph_block)
    sections = [_read_section(section, idx) for idx, section in enumerate(docx.sections, start=1)]
    headers, footers = _read_headers_footers(docx)
    document = ThesisDocument(
        path=str(source),
        sections=sections,
        paragraphs=paragraphs,
        tables=tables,
        images=images,
        headers=headers,
        footers=footers,
    )
    document.toc_entries = detect_toc_entries(document.paragraphs)
    toc_indices = {entry.paragraph_index for entry in document.toc_entries}
    document.headings = detect_headings(document.paragraphs, ignored_indices=toc_indices)
    return document


def detect_headings(
    paragraphs: list[ParagraphInfo],
    ignored_indices: set[int] | None = None,
) -> list[HeadingInfo]:
    ignored_indices = ignored_indices or set()
    headings: list[HeadingInfo] = []
    for paragraph in paragraphs:
        if paragraph.index in ignored_indices:
            continue
        text = paragraph.text.strip()
        if not text:
            continue
        chapter_match = CHAPTER_RE.match(text)
        if chapter_match:
            number = chinese_to_int(chapter_match.group(1))
            headings.append(
                HeadingInfo(
                    paragraph_index=paragraph.index,
                    level=0,
                    number=str(number) if number is not None else chapter_match.group(1),
                    title=chapter_match.group(2).strip(),
                    raw_text=text,
                )
            )
            paragraph.detected_type = "heading"
            paragraph.outline_level = 0
            continue
        section_match = SECTION_RE.match(text)
        if section_match:
            number = section_match.group(1)
            level = number.count(".")
            headings.append(
                HeadingInfo(
                    paragraph_index=paragraph.index,
                    level=level,
                    number=number,
                    title=section_match.group(2).strip(),
                    raw_text=text,
                )
            )
            paragraph.detected_type = "heading"
            paragraph.outline_level = level
    return headings


def detect_toc_entries(paragraphs: list[ParagraphInfo]) -> list[TocEntry]:
    entries: list[TocEntry] = []
    in_toc = False
    for paragraph in paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        style = paragraph.style_name or ""
        if text == "目录" or style.upper().startswith("TOC"):
            in_toc = True
            if text == "目录":
                continue
        if not in_toc:
            continue
        entry = _parse_toc_line(paragraph.index, text)
        if entry is not None:
            entries.append(entry)
            continue
        if in_toc and CHAPTER_RE.match(text):
            break
        if in_toc and text in {"Abstract", "ABSTRACT", "参考文献"}:
            break
    return entries


def _parse_toc_line(index: int, text: str) -> TocEntry | None:
    cleaned = re.sub(r"\s+", " ", text.replace("\t", " ")).strip()
    match = re.match(r"^(?P<title>.+?)\s*(?:\.{2,}\s*)?(?P<page>[IVXLCDMivxlcdm]+|\d+)$", cleaned)
    if not match:
        return None
    title = match.group("title").strip(". ")
    page = match.group("page")
    number: str | None = None
    level: int | None = None
    chapter_match = CHAPTER_RE.match(title)
    if chapter_match:
        parsed = chinese_to_int(chapter_match.group(1))
        number = str(parsed) if parsed is not None else chapter_match.group(1)
        level = 0
    else:
        section_match = SECTION_RE.match(title)
        if section_match:
            number = section_match.group(1)
            level = number.count(".")
    if number is None:
        return None
    return TocEntry(index, text, number, title, page, level)


def _read_paragraph(paragraph: Paragraph, index: int) -> ParagraphInfo:
    text = paragraph.text.strip()
    first_run = next((run for run in paragraph.runs if run.text.strip()), None)
    fmt = paragraph.paragraph_format
    return ParagraphInfo(
        index=index,
        text=text,
        style_name=paragraph.style.name if paragraph.style is not None else None,
        font_name=ascii_font(first_run) if first_run is not None else None,
        east_asia_font=east_asia_font(first_run) if first_run is not None else None,
        font_size_pt=pt(first_run.font.size) if first_run is not None else None,
        bold=first_run.bold if first_run is not None else None,
        alignment=paragraph.alignment.name.lower() if paragraph.alignment is not None else None,
        first_line_indent_pt=pt(fmt.first_line_indent),
        line_spacing_pt=pt(fmt.line_spacing) if hasattr(fmt.line_spacing, "pt") else None,
        space_before_pt=pt(fmt.space_before),
        space_after_pt=pt(fmt.space_after),
        has_image=bool(paragraph._p.xpath(".//w:drawing") or paragraph._p.xpath(".//w:pict")),
    )


def _read_table(table: Table, index: int, block_index: int, previous: int | None) -> TableInfo:
    rows = len(table.rows)
    columns = len(table.columns) if rows else 0
    cell_texts: list[str] = []
    for row in table.rows:
        for cell in row.cells:
            cell_texts.append(" ".join(p.text.strip() for p in cell.paragraphs if p.text.strip()))
    return TableInfo(
        index=index,
        block_index=block_index,
        rows=rows,
        columns=columns,
        text="\n".join(t for t in cell_texts if t),
        preceding_paragraph_index=previous,
    )


def _link_following_paragraphs(
    tables: list[TableInfo],
    paragraphs: list[ParagraphInfo],
    paragraph_block: dict[int, int],
) -> None:
    for table in tables:
        following = [
            paragraph.index
            for paragraph in paragraphs
            if paragraph_block.get(paragraph.index, -1) > table.block_index
        ]
        table.following_paragraph_index = following[0] if following else None


def _read_section(section, index: int) -> SectionInfo:
    return SectionInfo(
        index=index,
        page_width_cm=cm(section.page_width),
        page_height_cm=cm(section.page_height),
        margin_top_cm=cm(section.top_margin),
        margin_bottom_cm=cm(section.bottom_margin),
        margin_left_cm=cm(section.left_margin),
        margin_right_cm=cm(section.right_margin),
        header_distance_cm=cm(section.header_distance),
        footer_distance_cm=cm(section.footer_distance),
        gutter_cm=cm(section.gutter),
    )


def _read_headers_footers(docx: DocxDocument) -> tuple[list[HeaderFooterInfo], list[HeaderFooterInfo]]:
    headers: list[HeaderFooterInfo] = []
    footers: list[HeaderFooterInfo] = []
    for idx, section in enumerate(docx.sections, start=1):
        header_text = "\n".join(p.text.strip() for p in section.header.paragraphs if p.text.strip())
        footer_text = "\n".join(p.text.strip() for p in section.footer.paragraphs if p.text.strip())
        headers.append(HeaderFooterInfo(idx, "header", header_text))
        footers.append(HeaderFooterInfo(idx, "footer", footer_text))
    return headers, footers
