from __future__ import annotations

from collections import defaultdict

from .models import CheckReport

SECTION_TITLES = [
    ("structure", "3. 结构完整性检查"),
    ("page", "4. 页面与页眉页码检查"),
    ("heading", "5. 标题与正文格式检查"),
    ("toc", "5. 标题与正文格式检查"),
    ("paragraph", "5. 标题与正文格式检查"),
    ("figure_table_formula", "6. 图表公式编号检查"),
    ("reference", "7. 参考文献检查"),
    ("appendix_backmatter", "8. 附录与后置部分检查"),
]


def render_markdown(report: CheckReport) -> str:
    counts = report.counts
    lines = [
        "# tongji-thesis-checker检查报告",
        "",
        "## 1. 检查概览",
        "",
        f"- 文件名：{report.file_name}",
        f"- 检查标准：{report.standard_name}（{report.standard_version}）",
        f"- 检查时间：{report.checked_at.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 总问题数：{len(report.issues)}",
        f"- ERROR：{counts.get('ERROR', 0)}",
        f"- WARNING：{counts.get('WARNING', 0)}",
        f"- INFO：{counts.get('INFO', 0)}",
        "",
        "## 2. 主要问题摘要",
        "",
    ]
    top = [issue for issue in report.issues if issue.severity in {"ERROR", "WARNING"}][:10]
    if not top:
        lines.append("未检测到 ERROR 或 WARNING。")
    else:
        for issue in top:
            lines.append(f"- [{issue.severity}] {issue.rule_id}：{issue.message}")
    lines.append("")

    grouped: dict[str, list] = defaultdict(list)
    for issue in report.issues:
        grouped[issue.category].append(issue)
    emitted_titles: set[str] = set()
    for category, title in SECTION_TITLES:
        if title in emitted_titles:
            continue
        emitted_titles.add(title)
        lines.extend(["", f"## {title}", ""])
        related = []
        for section_category, section_title in SECTION_TITLES:
            if section_title == title:
                related.extend(grouped.get(section_category, []))
        if not related:
            lines.append("未检测到相关问题。")
        else:
            lines.extend(_render_issue(issue) for issue in related)
    lines.extend(["", "## 9. 需人工复核项目", ""])
    manual = report.manual_review_issues
    if not manual:
        lines.append("暂无需人工复核项。")
    else:
        lines.extend(_render_issue(issue) for issue in manual)
    lines.extend(
        [
            "",
            "> 技术限制：本工具基于 Word Open XML 结构做辅助检查，无法100%还原 Word 最终分页、页码、自动目录域和复杂样式继承；检查结果不替代学校、学院或导师的最终格式审核。",
            "",
        ]
    )
    return "\n".join(lines)


def _render_issue(issue) -> str:
    location = issue.location or "未定位"
    parts = [f"- [{issue.severity}] `{issue.rule_id}`（{location}）：{issue.message}"]
    if issue.suggestion:
        parts.append(f"  建议：{issue.suggestion}")
    if issue.evidence:
        evidence = "；".join(str(item) for item in issue.evidence[:3])
        parts.append(f"  证据：{evidence}")
    return "\n".join(parts)
