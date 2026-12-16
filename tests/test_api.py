"""設計書 DES-002 5章のテストケース（TC-A1〜A7）。TC-A8 は test_server.py。"""

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from app.server import Handler, handle


@pytest.mark.parametrize(
    "case_id, query, expected",
    [
        ("TC-A1", "amount=1000&category=standard", 1100),
        ("TC-A2", "amount=1000&category=reduced", 1080),
        ("TC-A3", "amount=0&category=standard", 0),
    ],
)
def test_tax_ok(case_id, query, expected):
    status, body = handle(f"/tax?{query}")
    assert status == 200
    assert body["price_with_tax"] == expected


@pytest.mark.parametrize(
    "case_id, query",
    [
        ("TC-A4", "category=standard"),
        ("TC-A4", "amount=100"),
        ("TC-A5", "amount=-1&category=standard"),
        ("TC-A5", "amount=1.5&category=standard"),
        ("TC-A5", "amount=abc&category=standard"),
        ("TC-A5", "amount=&category=standard"),
        ("TC-A6", "amount=100&category=luxury"),
    ],
)
def test_tax_bad_request(case_id, query):
    status, body = handle(f"/tax?{query}")
    assert status == 400
    assert "error" in body


@pytest.fixture
def server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def test_tc_a7_http(server):
    with urllib.request.urlopen(f"{server}/tax?amount=1000&category=standard") as res:
        assert res.status == 200
        assert json.loads(res.read())["price_with_tax"] == 1100
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(f"{server}/tax?amount=100&category=luxury")
    assert e.value.code == 400
