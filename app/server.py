"""gitops-demo-tax の Web API（ゴールデンパスから払い出したひな形）。"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT = 8080


def handle(path: str) -> tuple[int, dict]:
    """パスを受け取り、（HTTP ステータス, 応答の JSON）を返す。"""
    url = urlparse(path)
    if url.path == "/healthz":
        return 200, {"status": "ok"}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = handle(self.path)
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():  # pragma: no cover
    # コンテナの中で動かすため、すべてのアドレスで待ち受ける
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()  # nosec B104


if __name__ == "__main__":  # pragma: no cover
    main()
