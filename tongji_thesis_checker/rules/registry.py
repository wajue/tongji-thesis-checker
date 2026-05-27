from __future__ import annotations

from .appendix_rules import AppendixRule
from .figure_rules import FigureRule
from .formula_rules import FormulaRule
from .heading_rules import HeadingNumberRule, TocConsistencyRule
from .page_rules import PageSetupRule
from .reference_rules import ReferenceRule
from .structure_rules import AbstractKeywordRule, StructureRule
from .table_rules import TableRule


def default_rules():
    return [
        StructureRule(),
        PageSetupRule(),
        HeadingNumberRule(),
        TocConsistencyRule(),
        FigureRule(),
        TableRule(),
        FormulaRule(),
        AbstractKeywordRule(),
        ReferenceRule(),
        AppendixRule(),
    ]
