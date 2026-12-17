"""Autonomous code review agent.
Usage:  python main.py sample_bad.py
        python main.py sample_bad.py --algo bfs
        python main.py sample_bad.py --compare
        python main.py sample_bad.py --write      (saves <file>.fixed.py)
"""
import argparse, difflib
from analyzer import analyze
from search import search

ALGOS = ["bfs", "dfs", "astar", "hill"]


def main():
    p = argparse.ArgumentParser(description="Autonomous code review agent")
    p.add_argument("file")
    p.add_argument("--algo", default="astar", choices=ALGOS)
    p.add_argument("--compare", action="store_true", help="compare all algorithms")
    p.add_argument("--write", action="store_true", help="save fixed code to <file>.fixed.py")
    a = p.parse_args()

    with open(a.file, encoding="utf-8") as f:
        src = f.read()

    issues = analyze(src)
    print(f"\n=== REVIEW: {a.file} — {len(issues)} issue(s) ===")
    for i in issues:
        print(f"  [{i.severity:<6}] line {i.line:<3} {i.rule:<18} {i.message}"
              + ("  (auto-fixable)" if i.fixable else ""))
    if any(i.rule == "syntax-error" for i in issues):
        return

    if a.compare:
        print("\n=== ALGORITHM COMPARISON ===")
        print(f"{'algo':<7}{'fixes':<7}{'expanded':<10}{'ms':<10}{'remaining'}")
        for algo in ALGOS:
            r = search(src, algo)
            print(f"{algo:<7}{len(r.fixes):<7}{r.expanded:<10}{r.seconds*1000:<10.1f}{r.remaining}")
        return

    r = search(src, a.algo)
    print(f"\n=== AUTO-FIX ({a.algo}): {len(r.fixes)} fix(es), {r.expanded} nodes expanded ===")
    for rule, line in r.fixes:
        print(f"  applied {rule} (originally line {line})")
    print("\n".join(difflib.unified_diff(src.splitlines(), r.source.splitlines(),
                                         "original", "fixed", lineterm="")))
    if a.write:
        out = a.file.replace(".py", ".fixed.py")
        with open(out, "w", encoding="utf-8") as f:
            f.write(r.source)
        print(f"\nSaved {out}")


if __name__ == "__main__":
    main()
