from __future__ import annotations

from collections import defaultdict

from tongji_thesis_checker.utils.regex import BAD_FORMULA_NUMBER_RE, FORMULA_NUMBER_RE

from .base import CheckRule, RuleConfig


class FormulaRule(CheckRule):
    rule_id = "FORMULA_NUMBERING"
    name = "公式编号与引用检查"
    default_severity = "ERROR"
    category = "figure_table_formula"

    def check(self, document, config: RuleConfig):
        issues = []
        definitions: dict[str, list[int]] = defaultdict(list)
        references: dict[str, list[int]] = defaultdict(list)
        for paragraph in document.paragraphs:
            text = paragraph.text
            for match in FORMULA_NUMBER_RE.finditer(text):
                number = f"{match.group(1)}.{match.group(2)}"
                if len(text.strip()) <= len(match.group(0)) + 4:
                    definitions[number].append(paragraph.index)
                else:
                    references[number].append(paragraph.index)
            bad = BAD_FORMULA_NUMBER_RE.findall(text)
            if bad:
                issues.append(
                    self.issue(
                        "检测到疑似不规范公式编号格式。",
                        severity="WARNING",
                        location=f"段落 {paragraph.index}",
                        evidence=bad[:5],
                        suggestion="公式编号建议使用中文圆括号，如“（3.2）”。",
                    )
                )
        for number, positions in definitions.items():
            if len(positions) > 1:
                issues.append(
                    self.issue(
                        f"检测到重复公式编号：（{number}）。",
                        location="全文",
                        evidence=[f"段落 {idx}" for idx in positions],
                        suggestion="请重新编号公式，并同步正文引用。",
                    )
                )
        for number, positions in references.items():
            if number not in definitions:
                issues.append(
                    self.issue(
                        f"正文引用了未定义公式编号：（{number}）。",
                        location=f"段落 {positions[0]}",
                        suggestion="请补充对应公式编号，或修正正文引用。",
                    )
                )
        return issues
