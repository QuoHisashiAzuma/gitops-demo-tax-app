"""gitops-demo-tax の Web API（設計書 DES-002）。"""

import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from app.tax import TaxCategory, price_with_tax

PORT = 8080


def handle(path: str) -> tuple[int, dict]:
    """パスを受け取り、（HTTP ステータス, 応答の JSON）を返す。"""
    url = urlparse(path)
    if url.path == "/healthz":
        return 200, {"status": "ok"}  # FR-A4
    if url.path == "/tax":
        return tax(parse_qs(url.query, keep_blank_values=True))  # FR-A1
    return 404, {"error": "not found"}  # FR-A5


def tax(query: dict[str, list[str]]) -> tuple[int, dict]:
    """税込金額を計算する（設計書 DES-002）。"""
    amount = query.get("amount", [None])[0]
    category = query.get("category", [None])[0]
    if amount is None or category is None:
        return 400, {"error": "amount と category を指定してください"}  # VR-A1
    if not re.fullmatch(r"[0-9]+", amount):
        return 400, {"error": "amount は 0 以上の整数で指定してください"}  # VR-A2
    try:
        cat = TaxCategory(category)
    except ValueError:
        return 400, {"error": "category は standard か reduced で指定してください"}  # VR-A3
    return 200, {
        "amount": int(amount),
        "category": cat.value,
        "price_with_tax": price_with_tax(int(amount), cat),
    }  # FR-A2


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
