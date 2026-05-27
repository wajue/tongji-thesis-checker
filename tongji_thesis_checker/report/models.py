from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime

from tongji_thesis_checker.rules.base import CheckIssue


@dataclass(slots=True)
class CheckReport:
    file_name: str
    standard_name: str
    standard_version: str
    checked_at: datetime
    issues: list[CheckIssue] = field(default_factory=list)

    @property
    def counts(self) -> Counter:
        return Counter(issue.severity for issue in self.issues)

    @property
    def manual_review_issues(self) -> list[CheckIssue]:
        return [issue for issue in self.issues if issue.needs_manual_review]
