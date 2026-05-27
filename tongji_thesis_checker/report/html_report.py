from __future__ import annotations

from html import escape

from .markdown_report import SECTION_TITLES
from .models import CheckReport


def render_html(report: CheckReport) -> str:
    counts = report.counts
    sections = []
    seen_titles = set()
    for category, title in SECTION_TITLES:
        if title in seen_titles:
            continue
        seen_titles.add(title)
        categories = [cat for cat, ttl in SECTION_TITLES if ttl == title]
        issues = [issue for issue in report.issues if issue.category in categories]
        sections.append((title, issues))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>tongji-thesis-checker检查报告</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif; margin: 32px; color: #1f2937; line-height: 1.65; }}
    h1, h2 {{ color: #111827; }}
    .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin: 18px 0 28px; }}
    .card {{ border: 1px solid #d1d5db; border-radius: 8px; padding: 12px 14px; background: #f9fafb; }}
    .issue {{ border-left: 4px solid #9ca3af; padding: 10px 14px; margin: 10px 0; background: #fff; }}
    .ERROR {{ border-color: #dc2626; }}
    .WARNING {{ border-color: #d97706; }}
    .INFO {{ border-color: #2563eb; }}
    code {{ background: #f3f4f6; padding: 1px 4px; border-radius: 4px; }}
    .muted {{ color: #6b7280; }}
  </style>
</head>
<body>
  <h1>tongji-thesis-checker检查报告</h1>
  <div class="summary">
    <div class="card"><strong>文件名</strong><br>{escape(report.file_name)}</div>
    <div class="card"><strong>检查标准</strong><br>{escape(report.standard_name)}（{escape(report.standard_version)}）</div>
    <div class="card"><strong>检查时间</strong><br>{report.checked_at.strftime('%Y-%m-%d %H:%M:%S')}</div>
    <div class="card"><strong>总问题数</strong><br>{len(report.issues)}</div>
    <div class="card"><strong>ERROR</strong><br>{counts.get('ERROR', 0)}</div>
    <div class="card"><strong>WARNING</strong><br>{counts.get('WARNING', 0)}</div>
    <div class="card"><strong>INFO</strong><br>{counts.get('INFO', 0)}</div>
  </div>
  {''.join(_render_section(title, issues) for title, issues in sections)}
  {_render_section('9. 需人工复核项目', report.manual_review_issues)}
  <p class="muted">技术限制：本工具基于 Word Open XML 结构做辅助检查，无法100%还原 Word 最终分页、页码、自动目录域和复杂样式继承；检查结果不替代学校、学院或导师的最终格式审核。</p>
</body>
</html>"""


def _render_section(title: str, issues: list) -> str:
    if not issues:
        body = "<p class=\"muted\">未检测到相关问题。</p>"
    else:
        body = "".join(_render_issue(issue) for issue in issues)
    return f"<h2>{escape(title)}</h2>{body}"


def _render_issue(issue) -> str:
    evidence = "".join(f"<li>{escape(str(item))}</li>" for item in issue.evidence[:5])
    suggestion = f"<p><strong>建议：</strong>{escape(issue.suggestion)}</p>" if issue.suggestion else ""
    evidence_block = f"<ul>{evidence}</ul>" if evidence else ""
    manual = "<p class=\"muted\">需人工复核</p>" if issue.needs_manual_review else ""
    return f"""<div class="issue {issue.severity}">
  <strong>[{issue.severity}] <code>{escape(issue.rule_id)}</code></strong>
  <p>{escape(issue.message)}</p>
  <p class="muted">位置：{escape(issue.location or '未定位')}</p>
  {suggestion}
  {evidence_block}
  {manual}
</div>"""
