from __future__ import annotations

import re

CHAPTER_RE = re.compile(r"^第([一二三四五六七八九十百0-9]+)章\s+(.+)$")
SECTION_RE = re.compile(r"^(\d+(?:\.\d+){1,3})(?!\.)\s+(.+)$")
TRAILING_DOT_HEADING_RE = re.compile(r"^\d+(?:\.\d+)+\.\s+.+")
FIGURE_CAPTION_RE = re.compile(r"^图\s*(\d+)\.(\d+)\s+(.+)$")
TABLE_CAPTION_RE = re.compile(r"^表\s*(\d+)\.(\d+)\s+(.+)$")
FORMULA_NUMBER_RE = re.compile(r"（(\d+)\.(\d+)）")
BAD_FORMULA_NUMBER_RE = re.compile(r"(?:式\s*\d+\.\d+|\(\d+\.\d+\)|（\d+-\d+）)")
REFERENCE_ENTRY_RE = re.compile(r"^\[(\d+)\]\s+.+")
REFERENCE_CITATION_RE = re.compile(r"\[([0-9][0-9,，、;\-–\s]*)\]")
APPENDIX_RE = re.compile(r"^附录\s*([A-Z])(?:\s+(.+))?$", re.I)
