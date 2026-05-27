from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys
from typing import Callable

from tongji_thesis_checker.document.loader import load_document
from tongji_thesis_checker.report.models import CheckReport
from tongji_thesis_checker.rules import default_rules, load_rule_config

ProgressCallback = Callable[[str, int, int], None]


def default_standard_path() -> Path:
    frozen_root = getattr(sys, "_MEIPASS", None)
    if frozen_root:
        return Path(frozen_root) / "tongji_thesis_checker" / "standards" / "tongji_2024.yaml"
    return Path(__file__).parent / "standards" / "tongji_2024.yaml"


def check_document(
    input_path: str | Path,
    standard_path: str | Path | None = None,
    progress: ProgressCallback | None = None,
) -> CheckReport:
    config_path = Path(standard_path) if standard_path else default_standard_path()
    _emit(progress, "读取规则配置", 0, 1)
    config = load_rule_config(config_path)
    _emit(progress, "读取Word文档", 0, 1)
    document = load_document(input_path)
    issues = []
    rules = default_rules()
    total = len(rules)
    for index, rule in enumerate(rules, start=1):
        _emit(progress, f"执行检查：{rule.name}", index - 1, total)
        issues.extend(rule.check(document, config))
    _emit(progress, "生成检查结果", total, total)
    return CheckReport(
        file_name=document.name,
        standard_name=config.get("standard.name", "同济大学研究生学位论文写作指南"),
        standard_version=str(config.get("standard.version", "2024-05")),
        checked_at=datetime.now(),
        issues=issues,
    )


def _emit(progress: ProgressCallback | None, stage: str, current: int, total: int) -> None:
    if progress is not None:
        progress(stage, current, total)
