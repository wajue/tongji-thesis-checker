from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from tongji_thesis_checker.document.model import ThesisDocument

Severity = Literal["ERROR", "WARNING", "INFO"]


@dataclass(slots=True)
class CheckIssue:
    rule_id: str
    severity: Severity
    location: str | None
    message: str
    suggestion: str | None = None
    evidence: list[str] = field(default_factory=list)
    category: str = "general"
    needs_manual_review: bool = False


@dataclass(slots=True)
class RuleConfig:
    values: dict[str, Any]
    source: str | None = None

    def get(self, dotted: str, default: Any = None) -> Any:
        current: Any = self.values
        for part in dotted.split("."):
            if not isinstance(current, dict) or part not in current:
                return default
            current = current[part]
        return current


class CheckRule:
    rule_id = "BASE"
    name = "Base rule"
    default_severity: Severity = "WARNING"
    category = "general"

    def check(self, document: ThesisDocument, config: RuleConfig) -> list[CheckIssue]:
        raise NotImplementedError

    def issue(
        self,
        message: str,
        *,
        severity: Severity | None = None,
        location: str | None = None,
        suggestion: str | None = None,
        evidence: list[str] | None = None,
        needs_manual_review: bool = False,
    ) -> CheckIssue:
        return CheckIssue(
            rule_id=self.rule_id,
            severity=severity or self.default_severity,
            location=location,
            message=message,
            suggestion=suggestion,
            evidence=evidence or [],
            category=self.category,
            needs_manual_review=needs_manual_review,
        )


def load_rule_config(path: str | Path) -> RuleConfig:
    source = Path(path)
    text = source.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        values = yaml.safe_load(text)
    except Exception:
        values = _parse_simple_yaml(text)
    return RuleConfig(values=values or {}, source=str(source))


def _parse_simple_yaml(text: str) -> dict[str, Any]:
    root: dict[str, Any] = {}
    stack: list[tuple[int, dict[str, Any] | list[Any]]] = [(-1, root)]
    lines = text.splitlines()
    for idx, raw_line in enumerate(lines):
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if line.startswith("- "):
            if isinstance(parent, list):
                parent.append(_parse_scalar(line[2:].strip()))
            continue
        key, sep, value = line.partition(":")
        if not sep:
            continue
        key = key.strip()
        value = value.strip()
        if value == "":
            next_value: dict[str, Any] | list[Any] = {}
            next_line = _next_meaningful(lines, idx)
            if next_line is not None and next_line.strip().startswith("- "):
                next_value = []
            if isinstance(parent, dict):
                parent[key] = next_value
            stack.append((indent, next_value))
        elif isinstance(parent, dict):
            parent[key] = _parse_scalar(value)
    return root


def _next_meaningful(lines: list[str], current_index: int) -> str | None:
    for line in lines[current_index + 1 :]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        return line
    return None


def _parse_scalar(value: str) -> Any:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1].replace("\\\\", "\\")
    if value.lower() in {"true", "false"}:
        return value.lower() == "true"
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value
