from __future__ import annotations

from collections import defaultdict

from tongji_thesis_checker.utils.numbering import expand_reference_numbers
from tongji_thesis_checker.utils.regex import REFERENCE_CITATION_RE, REFERENCE_ENTRY_RE

from .base import CheckRule, RuleConfig


class ReferenceRule(CheckRule):
    rule_id = "REFERENCE_NUMBERING"
    name = "参考文献编号与正文引用检查"
    default_severity = "ERROR"
    category = "reference"

    def check(self, document, config: RuleConfig):
        issues = []
        ref_start = _find_heading(document, "参考文献")
        if ref_start is None:
            return [
                self.issue(
                    "未检测到“参考文献”标题。",
                    location="全文",
                    suggestion="请按指南添加参考文献部分。",
                )
            ]
        entries: dict[int, list[int]] = defaultdict(list)
        for paragraph in document.paragraphs:
            if paragraph.index <= ref_start:
                continue
            if paragraph.text.strip() in {"附录", "致谢"} or paragraph.text.startswith("附录"):
                break
            match = REFERENCE_ENTRY_RE.match(paragraph.text.strip())
            if match:
                entries[int(match.group(1))].append(paragraph.index)

        citations: set[int] = set()
        for paragraph in document.paragraphs:
            if paragraph.index >= ref_start:
                break
            for match in REFERENCE_CITATION_RE.finditer(paragraph.text):
                citations.update(expand_reference_numbers(match.group(1)))

        if not entries:
            issues.append(
                self.issue(
                    "参考文献部分未检测到形如 [1] 的条目编号。",
                    location=f"段落 {ref_start}",
                    suggestion="请检查参考文献列表编号格式。",
                )
            )
            return issues

        entry_numbers = set(entries)
        expected = set(range(1, max(entry_numbers) + 1))
        missing_in_list = sorted(expected - entry_numbers)
        if missing_in_list:
            issues.append(
                self.issue(
                    "参考文献列表编号存在跳号。",
                    location="参考文献",
                    evidence=[f"缺失：{missing_in_list}"],
                    suggestion="请按 [1]、[2]、[3] 连续编号。",
                )
            )
        for number, positions in entries.items():
            if len(positions) > 1:
                issues.append(
                    self.issue(
                        f"参考文献编号重复：[{number}]。",
                        location="参考文献",
                        evidence=[f"段落 {idx}" for idx in positions],
                        suggestion="请修正重复编号。",
                    )
                )
        for number in sorted(citations - entry_numbers):
            issues.append(
                self.issue(
                    f"正文引用了参考文献 [{number}]，但列表中未找到。",
                    location="正文",
                    suggestion="请补充参考文献条目或修正引用编号。",
                )
            )
        return issues


def _find_heading(document, title: str) -> int | None:
    for paragraph in document.paragraphs:
        if paragraph.text.strip() == title:
            return paragraph.index
    return None
