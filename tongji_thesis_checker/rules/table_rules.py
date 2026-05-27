from __future__ import annotations

from tongji_thesis_checker.rules.figure_rules import _check_number_collection, _references
from tongji_thesis_checker.utils.regex import TABLE_CAPTION_RE

from .base import CheckRule, RuleConfig


class TableRule(CheckRule):
    rule_id = "TABLE_NUMBERING"
    name = "表题编号与引用检查"
    default_severity = "ERROR"
    category = "figure_table_formula"

    def check(self, document, config: RuleConfig):
        captions = []
        for paragraph in document.paragraphs:
            match = TABLE_CAPTION_RE.match(paragraph.text.strip())
            if match:
                number = f"{match.group(1)}.{match.group(2)}"
                captions.append((number, int(match.group(1)), int(match.group(2)), paragraph))
        issues = _check_number_collection(self, captions, "表")
        caption_numbers = {item[0] for item in captions}
        refs = _references(document, "表", captions)
        for number, positions in refs.items():
            if number not in caption_numbers:
                issues.append(
                    self.issue(
                        f"正文引用了未定义的表编号：表{number}。",
                        location=f"段落 {positions[0]}",
                        evidence=[f"表{number}"],
                        suggestion="请补充对应表题，或修正正文引用编号。",
                    )
                )
        table_previous = {table.preceding_paragraph_index for table in document.tables}
        caption_indices = {p.index for _n, _c, _s, p in captions}
        for _number, _chapter, _seq, paragraph in captions:
            if paragraph.index not in table_previous:
                issues.append(
                    self.issue(
                        "表题可能未位于表格上方。",
                        severity="WARNING",
                        location=f"段落 {paragraph.index}",
                        evidence=[paragraph.text],
                        suggestion="请确认表题位于对应表格上方。",
                        needs_manual_review=True,
                    )
                )
        if document.tables and not caption_indices:
            issues.append(
                self.issue(
                    "检测到表格，但未检测到规范表题。",
                    severity="WARNING",
                    location="全文",
                    suggestion="请按“表章号.序号 表名”补充表题。",
                    needs_manual_review=True,
                )
            )
        return issues
