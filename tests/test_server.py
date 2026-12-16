import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from app.server import Handler, handle


def test_healthz():
    assert handle("/healthz") == (200, {"status": "ok"})


def test_not_found():
    assert handle("/nothing")[0] == 404


@pytest.fixture
def server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def test_http_healthz(server):
    with urllib.request.urlopen(f"{server}/healthz") as res:
        assert res.status == 200
        assert json.loads(res.read()) == {"status": "ok"}


def test_http_not_found(server):
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(f"{server}/nothing")
    assert e.value.code == 404
