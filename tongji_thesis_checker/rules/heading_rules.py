from __future__ import annotations

from collections import defaultdict

from tongji_thesis_checker.document.model import HeadingInfo, ThesisDocument
from tongji_thesis_checker.utils.regex import TRAILING_DOT_HEADING_RE

from .base import CheckRule, RuleConfig


class HeadingNumberRule(CheckRule):
    rule_id = "HEADING_NUMBERING"
    name = "标题编号连续性检查"
    default_severity = "ERROR"
    category = "heading"

    def check(self, document: ThesisDocument, config: RuleConfig) -> list[CheckIssue]:
        issues: list[CheckIssue] = []
        toc_indices = {entry.paragraph_index for entry in document.toc_entries}
        for paragraph in document.paragraphs:
            if paragraph.index in toc_indices:
                continue
            if TRAILING_DOT_HEADING_RE.match(paragraph.text.strip()):
                issues.append(
                    self.issue(
                        "标题编号末尾不应带点号。",
                        location=f"段落 {paragraph.index}",
                        evidence=[paragraph.text],
                        suggestion="请改为类似“1.1 研究背景”的写法。",
                    )
                )

        seen: dict[str, list[HeadingInfo]] = defaultdict(list)
        for heading in document.headings:
            if heading.number is None:
                continue
            seen[heading.number].append(heading)
        for number, headings in seen.items():
            if len(headings) > 1:
                issues.append(
                    self.issue(
                        f"检测到重复标题编号：{number} 出现 {len(headings)} 次。",
                        location="全文",
                        evidence=[h.raw_text for h in headings[:5]],
                        suggestion="请检查章节层级和编号是否重复。",
                    )
                )
        return issues


class TocConsistencyRule(CheckRule):
    rule_id = "TOC_CONSISTENCY"
    name = "目录与正文标题一致性检查"
    default_severity = "WARNING"
    category = "toc"

    def check(self, document: ThesisDocument, config: RuleConfig) -> list[CheckIssue]:
        if not document.toc_entries:
            return [
                self.issue(
                    "未解析到目录条目，可能是自动目录域未更新或目录文本不可读，需人工复核。",
                    location="目录",
                    suggestion="请在 Word 中更新目录后重新保存，或检查目录区域是否可复制为文本。",
                    needs_manual_review=True,
                )
            ]
        issues: list[CheckIssue] = []
        body_by_number = {heading.number: heading for heading in document.headings if heading.number}
        toc_numbers = [entry.number for entry in document.toc_entries if entry.number]
        duplicate_toc = {number for number in toc_numbers if toc_numbers.count(number) > 1}
        for number in sorted(duplicate_toc):
            issues.append(
                self.issue(
                    f"目录中存在重复编号：{number}。",
                    location="目录",
                    evidence=[e.raw_text for e in document.toc_entries if e.number == number][:5],
                    suggestion="请更新目录并检查正文标题编号。",
                )
            )
        for entry in document.toc_entries:
            if entry.number not in body_by_number:
                issues.append(
                    self.issue(
                        f"目录条目在正文标题中未找到对应编号：{entry.number}。",
                        location=f"目录段落 {entry.paragraph_index}",
                        evidence=[entry.raw_text],
                        suggestion="请更新目录，或检查正文是否缺失对应标题。",
                    )
                )
                continue
            body = body_by_number[entry.number]
            if _normalize_title(entry.title) != _normalize_title(body.raw_text):
                issues.append(
                    self.issue(
                        f"目录条目与正文标题文字不一致：{entry.number}。",
                        location=f"目录段落 {entry.paragraph_index}",
                        evidence=[f"目录：{entry.raw_text}", f"正文：{body.raw_text}"],
                        suggestion="请更新目录或统一标题文字。",
                    )
                )
        return issues


def _normalize_title(value: str) -> str:
    return "".join(value.split()).strip(".")
