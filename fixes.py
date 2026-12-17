"""Actions: each fix turns one source string into a new one."""
import ast


def apply_fix(source, issue):
    lines = source.splitlines(keepends=True)
    i = issue.line - 1
    if issue.rule == "bare-except":
        lines[i] = lines[i].replace("except:", "except Exception:", 1)
    elif issue.rule == "unused-import":
        del lines[i]
    elif issue.rule == "missing-docstring":
        node = next(n for n in ast.walk(ast.parse(source))
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                    and n.lineno == issue.line)
        first = node.body[0]
        lines.insert(first.lineno - 1, " " * first.col_offset + '"""TODO: describe."""\n')
    return "".join(lines)
