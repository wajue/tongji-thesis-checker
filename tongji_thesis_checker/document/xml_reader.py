from __future__ import annotations

from docx.oxml.ns import qn


def east_asia_font(run) -> str | None:
    r_pr = run._element.rPr
    if r_pr is None or r_pr.rFonts is None:
        return None
    return r_pr.rFonts.get(qn("w:eastAsia"))


def ascii_font(run) -> str | None:
    r_pr = run._element.rPr
    if r_pr is None or r_pr.rFonts is None:
        return None
    return r_pr.rFonts.get(qn("w:ascii")) or r_pr.rFonts.get(qn("w:hAnsi"))
