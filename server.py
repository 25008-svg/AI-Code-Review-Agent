"""Web interface for the code review agent (no extra installs needed).
Run:  python server.py     then open  http://localhost:8000
"""
import difflib, json, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from analyzer import analyze
from search import search

ALGOS = ["bfs", "dfs", "astar", "hill"]
MAX_NODES = 1000  # keeps the page responsive on big inputs


def review(code, algo, compare):
    issues = analyze(code)
    out = {"issues": [i.__dict__ for i in issues]}
    if any(i.rule == "syntax-error" for i in issues):
        return out
    r = search(code, algo, MAX_NODES)
    out["result"] = {"algo": algo, "fixes": [{"rule": a, "line": b} for a, b in r.fixes],
                     "expanded": r.expanded, "ms": round(r.seconds * 1000, 1),
                     "remaining": r.remaining, "fixed": r.source}
    out["diff"] = list(difflib.unified_diff(code.splitlines(), r.source.splitlines(),
                                            "original", "fixed", lineterm=""))
    if compare:
        out["compare"] = []
        for a in ALGOS:
            x = search(code, a, MAX_NODES)
            out["compare"].append({"algo": a, "fixes": len(x.fixes), "expanded": x.expanded,
                                   "ms": round(x.seconds * 1000, 1), "remaining": x.remaining})
    return out


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, ctype, code=200):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open("index.html", encoding="utf-8") as f:
                self._send(f.read(), "text/html")
        else:
            self._send("Not found", "text/plain", 404)

    def do_POST(self):
        if self.path != "/review":
            return self._send("Not found", "text/plain", 404)
        try:
            n = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(n))
            algo = req.get("algo", "astar")
            if algo not in ALGOS:
                algo = "astar"
            res = review(req.get("code", ""), algo, bool(req.get("compare")))
            self._send(json.dumps(res), "application/json")
        except Exception as e:
            self._send(json.dumps({"error": str(e)}), "application/json", 500)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Code review agent running at http://localhost:8000  (Ctrl+C to stop)")
    threading.Timer(1, lambda: webbrowser.open("http://localhost:8000")).start()
    ThreadingHTTPServer(("localhost", 8000), Handler).serve_forever()