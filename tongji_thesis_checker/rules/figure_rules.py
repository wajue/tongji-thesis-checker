from __future__ import annotations

import re
from collections import defaultdict

from tongji_thesis_checker.utils.regex import FIGURE_CAPTION_RE

from .base import CheckRule, CheckIssue, RuleConfig


class FigureRule(CheckRule):
    rule_id = "FIGURE_NUMBERING"
    name = "图题编号与引用检查"
    default_severity = "ERROR"
    category = "figure_table_formula"

    def check(self, document, config: RuleConfig) -> list[CheckIssue]:
        captions = []
        for paragraph in document.paragraphs:
            match = FIGURE_CAPTION_RE.match(paragraph.text.strip())
            if match:
                number = f"{match.group(1)}.{match.group(2)}"
                captions.append((number, int(match.group(1)), int(match.group(2)), paragraph))
        issues = _check_number_collection(self, captions, "图")
        caption_numbers = {item[0] for item in captions}
        refs = _references(document, "图", captions)
        for number, positions in refs.items():
            if number not in caption_numbers:
                issues.append(
                    self.issue(
                        f"正文引用了未定义的图编号：图{number}。",
                        location=f"段落 {positions[0]}",
                        evidence=[f"图{number}"],
                        suggestion="请补充对应图题，或修正正文引用编号。",
                    )
                )
        for number, _chapter, _seq, paragraph in captions:
            positions = refs.get(number, [])
            if positions and min(positions) > paragraph.index:
                issues.append(
                    self.issue(
                        f"图{number} 可能先出现图题后正文引用。",
                        severity="WARNING",
                        location=f"段落 {paragraph.index}",
                        evidence=[paragraph.text],
                        suggestion="指南通常要求正文先引用图，再给出图及图题，请人工确认上下文。",
                        needs_manual_review=True,
                    )
                )
            if len(paragraph.text.replace(f"图{number}", "").strip()) < 2:
                issues.append(
                    self.issue(
                        f"图{number} 图名为空或过短。",
                        location=f"段落 {paragraph.index}",
                        evidence=[paragraph.text],
                        suggestion="请补充清晰的图名。",
                    )
                )
        return issues


def _check_number_collection(rule: CheckRule, captions, label: str) -> list[CheckIssue]:
    issues: list[CheckIssue] = []
    by_number = defaultdict(list)
    for number, chapter, seq, paragraph in captions:
        by_number[number].append(paragraph)
    for number, paragraphs in by_number.items():
        if len(paragraphs) > 1:
            issues.append(
                rule.issue(
                    f"检测到重复{label}编号：{label}{number} 出现 {len(paragraphs)} 次。",
                    location="全文",
                    evidence=[p.text for p in paragraphs[:5]],
                    suggestion=f"请重新编号{label}题，并同步更新正文引用。",
                )
            )
    return issues


def _references(document, label: str, captions) -> dict[str, list[int]]:
    caption_indices = {p.index for _n, _c, _s, p in captions}
    refs: dict[str, list[int]] = defaultdict(list)
    pattern = re.compile(rf"{label}\s*(\d+\.\d+)")
    for paragraph in document.paragraphs:
        if paragraph.index in caption_indices:
            continue
        for match in pattern.finditer(paragraph.text):
            refs[match.group(1)].append(paragraph.index)
    return refs
