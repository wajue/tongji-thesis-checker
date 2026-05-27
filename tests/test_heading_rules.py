from tongji_thesis_checker.document.model import HeadingInfo, ParagraphInfo, ThesisDocument
from tongji_thesis_checker.rules.base import RuleConfig
from tongji_thesis_checker.rules.heading_rules import HeadingNumberRule


def test_heading_number_rule_detects_duplicate_heading():
    doc = ThesisDocument(
        path="paper.docx",
        paragraphs=[
            ParagraphInfo(0, "第1章 绪论"),
            ParagraphInfo(1, "第1章 方法"),
        ],
        headings=[
            HeadingInfo(0, 0, "1", "绪论", "第1章 绪论"),
            HeadingInfo(1, 0, "1", "方法", "第1章 方法"),
        ],
    )
    issues = HeadingNumberRule().check(doc, RuleConfig({}))
    assert any("重复标题编号" in issue.message for issue in issues)
