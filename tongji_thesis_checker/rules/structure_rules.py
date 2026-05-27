from __future__ import annotations

import re

from tongji_thesis_checker.document.model import ParagraphInfo, ThesisDocument
from tongji_thesis_checker.utils.regex import CHAPTER_RE

from .base import CheckRule, CheckIssue, RuleConfig


class StructureRule(CheckRule):
    rule_id = "STRUCTURE_REQUIRED_SECTIONS"
    name = "论文组成结构检查"
    default_severity = "ERROR"
    category = "structure"

    def check(self, document: ThesisDocument, config: RuleConfig) -> list[CheckIssue]:
        issues: list[CheckIssue] = []
        required = config.get(
            "structure.required_sections",
            ["摘要", "Abstract", "目录", "第1章", "参考文献", "致谢"],
        )
        ignored_indices = _toc_region_indices(document)
        starts = _section_starts(document.paragraphs, required, ignored_indices)
        for section in required:
            if section not in starts:
                issues.append(
                    self.issue(
                        f"未检测到必要组成部分：{section}。",
                        location="全文",
                        suggestion=f"请补充或检查“{section}”标题写法。",
                    )
                )

        previous = -1
        for section in required:
            if section not in starts:
                continue
            current = starts[section]
            if current < previous:
                issues.append(
                    self.issue(
                        f"组成部分顺序可能不正确：{section} 出现在前序必要部分之前。",
                        severity="WARNING",
                        location=f"段落 {current}",
                        suggestion="请按指南顺序排列封面、摘要、目录、正文、参考文献和后置部分。",
                    )
                )
            previous = current

        for title in ["摘要", "Abstract", "目录", "参考文献", "致谢"]:
            matches = [
                p.index
                for p in document.paragraphs
                if p.index not in ignored_indices
                if p.text.strip() == title or (title == "Abstract" and p.text.strip() == "ABSTRACT")
            ]
            if len(matches) > 1:
                issues.append(
                    self.issue(
                        f"检测到重复主标题：{title} 出现 {len(matches)} 次。",
                        severity="WARNING",
                        location="全文",
                        evidence=[f"段落 {idx}" for idx in matches[:5]],
                        suggestion="请确认是否为重复章节标题或目录/页眉内容被误写入正文。",
                    )
                )
        return issues


class AbstractKeywordRule(CheckRule):
    rule_id = "ABSTRACT_KEYWORDS"
    name = "摘要关键词检查"
    default_severity = "ERROR"
    category = "structure"

    def check(self, document: ThesisDocument, config: RuleConfig) -> list[CheckIssue]:
        issues: list[CheckIssue] = []
        zh_keywords = _find_keyword_line(document.paragraphs, ("关键词：", "关键词:"))
        en_keywords = _find_keyword_line(document.paragraphs, ("Key Words:", "Keywords:", "KEY WORDS:", "KEYWORDS:"))
        if zh_keywords is None:
            issues.append(
                self.issue(
                    "中文摘要未检测到“关键词：”。",
                    location="摘要",
                    suggestion="请在中文摘要末尾添加3至5个关键词。",
                )
            )
        else:
            count = _keyword_count(zh_keywords[1])
            if count < 3 or count > 5:
                issues.append(
                    self.issue(
                        f"中文关键词数量为 {count}，指南建议为3至5个。",
                        location=f"段落 {zh_keywords[0]}",
                        evidence=[zh_keywords[1]],
                        suggestion="请调整中文关键词数量。",
                    )
                )
        if en_keywords is None:
            issues.append(
                self.issue(
                    "英文摘要未检测到“Key Words:”或“Keywords:”。",
                    location="Abstract",
                    suggestion="请在英文摘要末尾添加英文关键词。",
                )
            )
        abstract_start = _find_exact(document.paragraphs, {"摘要"})
        abstract_end = _find_exact(document.paragraphs, {"Abstract", "ABSTRACT"})
        if abstract_start is not None and abstract_end is not None:
            abstract_body_end = zh_keywords[0] if zh_keywords is not None else abstract_end
            abstract_text = "".join(
                p.text for p in document.paragraphs if abstract_start < p.index < abstract_body_end
            )
            abstract_length = _count_non_whitespace_chars(abstract_text)
            if abstract_length > 1000:
                issues.append(
                    self.issue(
                        f"中文摘要字数为 {abstract_length} 字，超过指南建议的硕士学位论文1000字以内。",
                        severity="WARNING",
                        location="摘要",
                        suggestion="请确认是否符合学院对摘要篇幅的要求。",
                    )
                )
            if "如图" in abstract_text or "如表" in abstract_text:
                issues.append(
                    self.issue(
                        "摘要中出现“如图”或“如表”，需确认摘要是否包含不宜出现的图表引用。",
                        severity="WARNING",
                        location="摘要",
                        needs_manual_review=True,
                    )
                )
        return issues


def _section_starts(
    paragraphs: list[ParagraphInfo],
    sections: list[str],
    ignored_indices: set[int] | None = None,
) -> dict[str, int]:
    ignored_indices = ignored_indices or set()
    starts: dict[str, int] = {}
    for paragraph in paragraphs:
        if paragraph.index in ignored_indices:
            continue
        text = paragraph.text.strip()
        for section in sections:
            if section in starts:
                continue
            if section == "第1章":
                if text.startswith("第1章") or text.startswith("第一章"):
                    starts[section] = paragraph.index
            elif section == "Abstract":
                if text in {"Abstract", "ABSTRACT"}:
                    starts[section] = paragraph.index
            elif _matches_section_title(section, text):
                starts[section] = paragraph.index
    return starts


def _matches_section_title(section: str, text: str) -> bool:
    if section in {"摘要", "目录", "参考文献", "致谢"}:
        return text == section
    if section.startswith("个人简历"):
        return text.startswith("个人简历") and "学术成果" in text
    if section in {"学位论文原创性声明", "学位论文版权使用授权书"}:
        return section in text
    return text == section or text.startswith(section)


def _toc_region_indices(document: ThesisDocument) -> set[int]:
    indices = {entry.paragraph_index for entry in document.toc_entries}
    toc_title = next((p.index for p in document.paragraphs if p.text.strip() == "目录"), None)
    if toc_title is None:
        return indices

    in_toc_body = False
    for paragraph in document.paragraphs:
        if paragraph.index <= toc_title:
            continue
        text = paragraph.text.strip()
        style = paragraph.style_name or ""
        if not text:
            if in_toc_body:
                indices.add(paragraph.index)
            continue
        if in_toc_body and CHAPTER_RE.match(text) and not _looks_like_toc_line(text):
            break
        if style.upper().startswith("TOC") or _looks_like_toc_line(text):
            in_toc_body = True
            indices.add(paragraph.index)
            continue
    return indices


def _looks_like_toc_line(text: str) -> bool:
    return bool(re.match(r"^.+(?:\.{2,}|\t|\s)(?:[IVXLCDMivxlcdm]+|\d+)$", text.strip()))


def _find_keyword_line(paragraphs: list[ParagraphInfo], prefixes: tuple[str, ...]) -> tuple[int, str] | None:
    for paragraph in paragraphs:
        text = paragraph.text.strip()
        if any(prefix in text for prefix in prefixes):
            return paragraph.index, text
    return None


def _keyword_count(text: str) -> int:
    _, _, tail = text.partition("：")
    if not tail:
        _, _, tail = text.partition(":")
    words = [item.strip() for item in __import__("re").split(r"[；;，,、\s]+", tail) if item.strip()]
    return len(words)


def _count_non_whitespace_chars(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def _find_exact(paragraphs: list[ParagraphInfo], values: set[str]) -> int | None:
    for paragraph in paragraphs:
        if paragraph.text.strip() in values:
            return paragraph.index
    return None
