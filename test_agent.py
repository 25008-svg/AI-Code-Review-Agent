import unittest
from analyzer import analyze
from search import search

CLEAN = 'def f(x):\n    """Add one."""\n    return x + 1\n'
BAD = open("sample_bad.py", encoding="utf-8").read()


def rules(src):
    return {i.rule for i in analyze(src)}


class TestAgent(unittest.TestCase):
    def test_clean_code_has_no_issues(self):
        self.assertEqual(analyze(CLEAN), [])

    def test_empty_file(self):
        self.assertEqual(analyze(""), [])

    def test_syntax_error(self):
        self.assertIn("syntax-error", rules("def f(:\n"))

    def test_bare_except(self):
        self.assertIn("bare-except", rules("try:\n    pass\nexcept:\n    pass\n"))

    def test_mutable_default(self):
        self.assertIn("mutable-default", rules('def f(a=[]):\n    """d"""\n    return a\n'))

    def test_unused_import(self):
        self.assertIn("unused-import", rules("import os\n"))

    def test_all_algorithms_fix_sample(self):
        for algo in ["bfs", "dfs", "astar", "hill"]:
            r = search(BAD, algo)
            self.assertEqual(r.remaining, 0, algo)
            self.assertNotIn("unused-import", rules(r.source))

    def test_astar_expands_no_more_than_bfs(self):
        self.assertLessEqual(search(BAD, "astar").expanded, search(BAD, "bfs").expanded)


if __name__ == "__main__":
    unittest.main()
