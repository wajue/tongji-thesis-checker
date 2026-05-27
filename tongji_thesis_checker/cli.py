from __future__ import annotations

import argparse
from pathlib import Path

from tongji_thesis_checker.checker import check_document, default_standard_path
from tongji_thesis_checker.report import render_html, render_markdown
from tongji_thesis_checker.utils.libreoffice import convert_doc_to_docx


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tongji-thesis-checker")
    subparsers = parser.add_subparsers(dest="command")

    check_parser = subparsers.add_parser("check", help="检查单个 .docx 文件")
    check_parser.add_argument("--input", required=True, help="待检查的 .docx 或 .doc 文件")
    check_parser.add_argument("--standard", default=str(default_standard_path()), help="规则配置文件")
    check_parser.add_argument("--output-md", default="tongji-thesis-report.md", help="Markdown 报告输出路径")
    check_parser.add_argument("--output-html", default="tongji-thesis-report.html", help="HTML 报告输出路径")

    convert_parser = subparsers.add_parser("convert", help="使用 LibreOffice 将 .doc 转为 .docx")
    convert_parser.add_argument("--input", required=True)
    convert_parser.add_argument("--output", required=True)

    args = parser.parse_args(argv)
    if args.command == "check":
        return _check(args)
    if args.command == "convert":
        return _convert(args)
    parser.print_help()
    return 2


def _check(args) -> int:
    try:
        report = check_document(args.input, args.standard)
    except (FileNotFoundError, PermissionError, ValueError, RuntimeError) as exc:
        print(f"检查失败：{exc}")
        return 2
    md = render_markdown(report)
    html = render_html(report)
    Path(args.output_md).write_text(md, encoding="utf-8")
    Path(args.output_html).write_text(html, encoding="utf-8")
    counts = report.counts
    print("tongji-thesis-checker 检查完成")
    print(f"文件：{report.file_name}")
    print(f"问题：{len(report.issues)}  ERROR={counts.get('ERROR', 0)}  WARNING={counts.get('WARNING', 0)}  INFO={counts.get('INFO', 0)}")
    print(f"Markdown报告：{Path(args.output_md).resolve()}")
    print(f"HTML报告：{Path(args.output_html).resolve()}")
    return 1 if counts.get("ERROR", 0) else 0


def _convert(args) -> int:
    output = Path(args.output)
    converted = convert_doc_to_docx(args.input, output.parent or ".")
    if converted != output:
        output.write_bytes(converted.read_bytes())
    print(f"已转换：{output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
