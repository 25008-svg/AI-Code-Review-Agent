"""Runs every rule on a source string."""
import ast
from rules import ALL_RULES, Issue

ORDER = {"high": 0, "medium": 1, "low": 2}


def analyze(source):
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [Issue("syntax-error", e.lineno or 1, "high", str(e.msg))]
    issues = [i for rule in ALL_RULES for i in rule(tree)]
    return sorted(issues, key=lambda i: (ORDER[i.severity], i.line))
