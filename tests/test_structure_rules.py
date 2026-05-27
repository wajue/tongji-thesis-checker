from tongji_thesis_checker.document.docx_reader import detect_headings
from tongji_thesis_checker.document.model import ParagraphInfo, ThesisDocument
from tongji_thesis_checker.rules.base import RuleConfig
from tongji_thesis_checker.rules.structure_rules import AbstractKeywordRule, StructureRule


def test_detect_headings_ignores_chapter_reference_in_body_text():
    paragraphs = [
        ParagraphInfo(
            0,
            "第3章面向软件定义汽车中的软件故障诊断问题，构建基于SOVD的三层递进式软件诊断策略。",
        ),
        ParagraphInfo(1, "第3章 基于SOVD的软件诊断框架"),
    ]

    headings = detect_headings(paragraphs)

    assert len(headings) == 1
    assert headings[0].paragraph_index == 1


def test_structure_order_ignores_toc_entries_and_accepts_resume_title_variant():
    doc = ThesisDocument(
        path="paper.docx",
        paragraphs=[
            ParagraphInfo(0, "目录"),
            ParagraphInfo(1, "个人简历、在读期间发表的学术成果 10"),
            ParagraphInfo(2, "第1章 绪论", style_name="toc 1"),
            ParagraphInfo(3, "参考文献"),
            ParagraphInfo(4, "致谢"),
            ParagraphInfo(5, "个人简历、在学期间发表的学术成果"),
        ],
    )
    config = RuleConfig(
        {
            "structure": {
                "required_sections": [
                    "目录",
                    "第1章",
                    "参考文献",
                    "致谢",
                    "个人简历、在读期间发表的学术成果",
                ]
            }
        }
    )

    issues = StructureRule().check(doc, config)

    assert not any("前序必要部分之前" in issue.message for issue in issues)
    assert not any("未检测到必要组成部分：第1章" in issue.message for issue in issues)


def test_abstract_over_limit_reports_exact_character_count():
    doc = ThesisDocument(
        path="paper.docx",
        paragraphs=[
            ParagraphInfo(0, "摘要"),
            ParagraphInfo(1, "研" * 1001),
            ParagraphInfo(2, "关键词：汽车，诊断，软件"),
            ParagraphInfo(3, "Abstract"),
            ParagraphInfo(4, "Key Words: vehicle, diagnosis, software"),
        ],
    )

    issues = AbstractKeywordRule().check(doc, RuleConfig({}))

    assert any("1001 字" in issue.message for issue in issues)
    assert not any(issue.needs_manual_review for issue in issues if "1001 字" in issue.message)
