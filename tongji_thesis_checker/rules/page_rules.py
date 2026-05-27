from __future__ import annotations

from tongji_thesis_checker.utils.unit import close

from .base import CheckRule, CheckIssue, RuleConfig


class PageSetupRule(CheckRule):
    rule_id = "PAGE_SETUP"
    name = "页面设置检查"
    default_severity = "WARNING"
    category = "page"

    def check(self, document, config: RuleConfig) -> list[CheckIssue]:
        issues: list[CheckIssue] = []
        if not document.sections:
            return [
                self.issue(
                    "无法读取 Word section 页面设置，需人工复核页边距、纸张和页眉页脚距离。",
                    location="全文",
                    needs_manual_review=True,
                )
            ]
        expected = {
            "margin_top_cm": config.get("page.margin_top_cm", 2.54),
            "margin_bottom_cm": config.get("page.margin_bottom_cm", 2.54),
            "margin_left_cm": config.get("page.margin_left_cm", 3.17),
            "margin_right_cm": config.get("page.margin_right_cm", 3.17),
            "header_distance_cm": config.get("page.header_distance_cm", 2.0),
            "footer_distance_cm": config.get("page.footer_distance_cm", 1.5),
            "gutter_cm": config.get("page.gutter_cm", 0),
        }
        for section in document.sections:
            if not (close(section.page_width_cm, 21.0, 0.15) and close(section.page_height_cm, 29.7, 0.15)):
                issues.append(
                    self.issue(
                        f"Section {section.index} 纸张尺寸不是典型 A4：{section.page_width_cm}cm × {section.page_height_cm}cm。",
                        location=f"Section {section.index}",
                        suggestion="请在 Word 页面设置中确认纸张为 A4。",
                    )
                )
            for attr, expected_value in expected.items():
                actual = getattr(section, attr)
                if not close(actual, float(expected_value)):
                    label = _LABELS[attr]
                    issues.append(
                        self.issue(
                            f"Section {section.index} {label}为 {actual}cm，指南要求约 {expected_value}cm。",
                            location=f"Section {section.index}",
                            suggestion="请检查页面设置；若模板使用复杂 section，请人工确认实际页面。",
                            needs_manual_review=actual is None,
                        )
                    )
        return issues


_LABELS = {
    "margin_top_cm": "上边距",
    "margin_bottom_cm": "下边距",
    "margin_left_cm": "左边距",
    "margin_right_cm": "右边距",
    "header_distance_cm": "页眉距离",
    "footer_distance_cm": "页脚距离",
    "gutter_cm": "装订线",
}
