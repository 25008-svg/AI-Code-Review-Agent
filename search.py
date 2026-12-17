"""State-space search over fix sequences.
State  = source code string
Action = apply one fix
Cost   = 1 per fix
Goal   = no fixable issues left
h(n)   = number of fixable issues left (each fix removes one -> admissible)
"""
import ast, heapq, itertools, time
from dataclasses import dataclass
from analyzer import analyze
from fixes import apply_fix


def _valid(src):
    try:
        ast.parse(src)
        return True
    except SyntaxError:
        return False


def neighbors(source):
    for issue in analyze(source):
        if issue.fixable:
            new = apply_fix(source, issue)
            if _valid(new):
                yield new, issue


def h(source):
    return sum(1 for _ in neighbors(source))


@dataclass
class Result:
    algo: str
    fixes: list
    source: str
    expanded: int
    seconds: float
    remaining: int


def hill_climb(source, t0):
    s, path, expanded = source, [], 0
    while True:
        best = None
        for new, issue in neighbors(s):
            expanded += 1
            if best is None or h(new) < h(best[0]):
                best = (new, issue)
        if best is None or h(best[0]) >= h(s):
            break
        s = best[0]
        path.append((best[1].rule, best[1].line))
    return Result("hill", path, s, expanded, time.perf_counter() - t0, h(s))


def search(source, algo="astar", max_nodes=5000):
    t0 = time.perf_counter()
    if algo == "hill":
        return hill_climb(source, t0)
    tick = itertools.count()
    sign = -1 if algo == "dfs" else 1  # dfs = LIFO, bfs/astar = FIFO tie-break

    def prio(g, s):
        if algo == "astar":
            return g + h(s)
        return 0 if algo == "dfs" else g

    frontier = [(prio(0, source), 0, 0, source, [])]
    seen, expanded = {source}, 0
    while frontier and expanded < max_nodes:
        _, _, g, s, path = heapq.heappop(frontier)
        expanded += 1
        if h(s) == 0:
            return Result(algo, path, s, expanded, time.perf_counter() - t0, 0)
        for new, issue in neighbors(s):
            if new not in seen:
                seen.add(new)
                heapq.heappush(frontier, (prio(g + 1, new), sign * next(tick), g + 1, new,
                                          path + [(issue.rule, issue.line)]))
    return Result(algo, [], source, expanded, time.perf_counter() - t0, h(source))
