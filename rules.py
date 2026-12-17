"""Expert-system rules: each rule inspects an AST and returns Issues."""
import ast
from dataclasses import dataclass

MAX_FUNC_LINES = 30
MAX_DEPTH = 3
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
NEST = (ast.If, ast.For, ast.While, ast.Try, ast.With)


@dataclass(frozen=True)
class Issue:
    rule: str
    line: int
    severity: str  # high / medium / low
    message: str
    fixable: bool = False


def bare_except(tree):
    return [Issue("bare-except", n.lineno, "high", "Bare 'except:' hides errors", True)
            for n in ast.walk(tree)
            if isinstance(n, ast.ExceptHandler) and n.type is None]


def mutable_default(tree):
    out = []
    for n in ast.walk(tree):
        if isinstance(n, FUNCS):
            defaults = n.args.defaults + [d for d in n.args.kw_defaults if d]
            if any(isinstance(d, (ast.List, ast.Dict, ast.Set)) for d in defaults):
                out.append(Issue("mutable-default", n.lineno, "high",
                                 f"'{n.name}' uses a mutable default argument"))
    return out


def long_function(tree):
    return [Issue("long-function", n.lineno, "medium",
                  f"'{n.name}' is {n.end_lineno - n.lineno + 1} lines (max {MAX_FUNC_LINES})")
            for n in ast.walk(tree)
            if isinstance(n, FUNCS) and n.end_lineno - n.lineno + 1 > MAX_FUNC_LINES]


def _depth(node, d=0):  # DFS over the AST
    m = d
    for c in ast.iter_child_nodes(node):
        m = max(m, _depth(c, d + 1 if isinstance(c, NEST) else d))
    return m


def deep_nesting(tree):
    return [Issue("deep-nesting", n.lineno, "medium",
                  f"'{n.name}' nests blocks {_depth(n)} deep (max {MAX_DEPTH})")
            for n in ast.walk(tree) if isinstance(n, FUNCS) and _depth(n) > MAX_DEPTH]


def missing_docstring(tree):
    out = []
    for n in ast.walk(tree):
        if isinstance(n, FUNCS + (ast.ClassDef,)) and ast.get_docstring(n) is None:
            out.append(Issue("missing-docstring", n.lineno, "low",
                             f"'{n.name}' has no docstring", n.body[0].lineno > n.lineno))
    return out


def unused_import(tree):
    imported = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                imported[(a.asname or a.name).split(".")[0]] = n
        elif isinstance(n, ast.ImportFrom):
            for a in n.names:
                imported[a.asname or a.name] = n
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    return [Issue("unused-import", n.lineno, "low", f"'{name}' imported but never used",
                  len(n.names) == 1 and n.lineno == n.end_lineno)
            for name, n in imported.items() if name not in used and name != "*"]


def unused_variable(tree):
    out = []
    for fn in ast.walk(tree):
        if isinstance(fn, FUNCS):
            stores, loads = {}, set()
            for n in ast.walk(fn):
                if isinstance(n, ast.Name):
                    if isinstance(n.ctx, ast.Store):
                        stores.setdefault(n.id, n.lineno)
                    else:
                        loads.add(n.id)
            out += [Issue("unused-variable", line, "low", f"'{name}' assigned but never used")
                    for name, line in stores.items()
                    if name not in loads and not name.startswith("_")]
    return out


ALL_RULES = [bare_except, mutable_default, long_function, deep_nesting,
             missing_docstring, unused_import, unused_variable]
