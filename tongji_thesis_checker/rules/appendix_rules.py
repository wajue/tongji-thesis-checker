from __future__ import annotations

import re

from tongji_thesis_checker.utils.regex import APPENDIX_RE

from .base import CheckRule, RuleConfig


class AppendixRule(CheckRule):
    rule_id = "APPENDIX_FORMAT"
    name = "附录格式检查"
    default_severity = "WARNING"
    category = "appendix_backmatter"

    def check(self, document, config: RuleConfig):
        issues = []
        appendices = []
        for paragraph in document.paragraphs:
            text = paragraph.text.strip()
            if APPENDIX_RE.match(text):
                appendices.append(paragraph)
            if re.match(r"^附录[A-Z]\.\d+", text, re.I):
                issues.append(
                    self.issue(
                        "附录一级标题疑似使用了“附录A.1”写法。",
                        location=f"段落 {paragraph.index}",
                        evidence=[text],
                        suggestion="指南通常使用“附录A”“附录B”作为附录标题，请人工确认。",
                        needs_manual_review=True,
                    )
                )
        letters = [APPENDIX_RE.match(p.text.strip()).group(1).upper() for p in appendices if APPENDIX_RE.match(p.text.strip())]
        if letters and letters != [chr(ord("A") + i) for i in range(len(letters))]:
            issues.append(
                self.issue(
                    "附录序号不是从 A 开始连续排列。",
                    location="附录",
                    evidence=[", ".join(letters)],
                    suggestion="请按附录A、附录B、附录C顺序编号。",
                )
            )
        return issues
