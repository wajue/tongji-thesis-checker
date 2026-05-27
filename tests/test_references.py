from tongji_thesis_checker.document.model import ParagraphInfo, ThesisDocument
from tongji_thesis_checker.rules.base import RuleConfig
from tongji_thesis_checker.rules.reference_rules import ReferenceRule


def test_reference_rule_detects_missing_entry():
    doc = ThesisDocument(
        path="paper.docx",
        paragraphs=[
            ParagraphInfo(0, "已有研究表明[1][2]。"),
            ParagraphInfo(1, "参考文献"),
            ParagraphInfo(2, "[1] 作者. 题名. 2024."),
        ],
    )
    issues = ReferenceRule().check(doc, RuleConfig({}))
    assert any("[2]" in issue.message for issue in issues)
