import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import localaiscore


@pytest.fixture
def server():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append((self.headers["x-api-key"], self.path))
            if self.headers["x-api-key"] != "las_ok":
                status, body = 401, {"error": "Missing, expired or invalid key."}
            elif "/999/" in self.path:
                status, body = 404, {"error": "Unknown company"}
            else:
                status, body = 200, {"companies": [{"id": 1}], "score_percent": 12.5}
            self.send_response(status)
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

        def log_message(self, *args):
            pass
    s = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_port}", seen
    s.shutdown()


def test_reads_results(server):
    client = localaiscore.Client("las_ok", server[0])
    assert client.companies() == [{"id": 1}] and client.score(1)["score_percent"] == 12.5
    client.ranking(1, limit=5)
    assert server[1][-1] == ("las_ok", "/companies/1/ranking?limit=5")


def test_errors(server, monkeypatch):
    with pytest.raises(localaiscore.LocalAIScoreError, match="404: Unknown company"):
        localaiscore.Client("las_ok", server[0]).score(999)
    with pytest.raises(localaiscore.LocalAIScoreError, match="401: Missing"):
        localaiscore.Client("las_wrong", server[0]).companies()
    monkeypatch.delenv("LOCALAISCORE_API_KEY", raising=False)
    with pytest.raises(localaiscore.LocalAIScoreError, match="No key"):
        localaiscore.Client()
    assert localaiscore.main(["companies"]) == 1
