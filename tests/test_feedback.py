"""Help > Leave feedback (pbrgen/feedback.py, POST /api/feedback) and the desktop program's presence tracking.

The feedback API is replaced by a local fake server (PBROKKR_FEEDBACK_URL): nothing leaves this computer."""
import contextlib
import http.server
import json
import os
import sys
import threading
import uuid

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pbrgen import __version__, feedback, server  # noqa: E402
from test_server import get_json, running_server  # noqa: E402

ALLOWED_KEYS = {"origin", "type", "rating", "liked", "disliked", "comment", "email", "name", "client"}


@contextlib.contextmanager
def fake_api(status=201, body=None, headers=None):
    """A stand-in for the feedback API: records each request, answers with `status`."""
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802 - http.server's name
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            seen.append({"headers": dict(self.headers), "body": json.loads(raw)})
            data = json.dumps(body if body is not None else {"_id": "abc123"}).encode()
            self.send_response(status)
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}/feedbacks", seen
    finally:
        httpd.shutdown()
        httpd.server_close()


def form(**changes):
    base = {"key": str(uuid.uuid4()), "type": "bug", "rating": 4, "name": " Ana ", "email": " Ana@Example.COM ",
            "comment": "The normal map is flipped.", "liked": "", "disliked": "", "locale": "pt-BR"}
    base.update(changes)
    return base


def test_body_has_only_the_api_keys():
    body = feedback.build_body(form(liked="fast", disliked=""))
    assert set(body) <= ALLOWED_KEYS
    assert body["origin"] == "pbrokkr"
    assert body["email"] == "ana@example.com" and body["name"] == "Ana"
    assert body["liked"] == "fast" and body["disliked"] is None
    assert set(body["client"]) == {"platform", "appVersion", "locale"}
    assert body["client"]["appVersion"] == __version__ and body["client"]["locale"] == "pt-BR"


@pytest.mark.parametrize("changes, code", [
    ({"type": "praise"}, "type"),
    ({"rating": 0}, "rating"),
    ({"rating": 6}, "rating"),
    ({"rating": "5"}, "rating"),
    ({"rating": True}, "rating"),
    ({"email": "nope"}, "email"),
    ({"name": "x" * 121}, "tooLong"),
    ({"comment": "x" * 2001}, "tooLong"),
    ({"liked": "x" * 1001}, "tooLong"),
    ({"comment": "  ", "liked": "", "disliked": ""}, "comment"),
])
def test_local_validation(changes, code):
    with pytest.raises(feedback.FeedbackError) as info:
        feedback.build_body(form(**changes))
    assert info.value.code == code


def test_comment_may_be_replaced_by_liked():
    assert feedback.build_body(form(comment="", liked="the presets"))["comment"] is None


def test_send_headers_and_body():
    with fake_api() as (url, seen):
        sent = form()
        assert feedback.send(sent, url) == {"status": 201, "id": "abc123"}
    request = seen[0]
    assert request["headers"]["Idempotency-Key"] == sent["key"]
    assert request["headers"]["Content-Type"] == "application/json"
    assert request["headers"]["User-Agent"].startswith("PBrokkR/")
    assert set(request["body"]) <= ALLOWED_KEYS and "key" not in request["body"]


def test_send_rejects_a_bad_key_without_a_request():
    with fake_api() as (url, seen):
        with pytest.raises(feedback.FeedbackError) as info:
            feedback.send(form(key="not-a-uuid"), url)
    assert info.value.code == "key" and not seen


@pytest.mark.parametrize("status, headers, code, local_status", [
    (429, {"Retry-After": "42"}, "rateLimited", 429),
    (400, {}, "rejected", 400),
    (413, {}, "rejected", 400),
    (500, {}, "server", 502),
    (503, {}, "server", 502),
])
def test_send_maps_api_errors(status, headers, code, local_status):
    with fake_api(status, {"message": "nope"}, headers) as (url, _):
        with pytest.raises(feedback.FeedbackError) as info:
            feedback.send(form(), url)
    assert (info.value.code, info.value.status) == (code, local_status)
    assert info.value.retry_after == headers.get("Retry-After")


def test_send_offline():
    with pytest.raises(feedback.FeedbackError) as info:
        feedback.send(form(), "http://127.0.0.1:9/feedbacks")
    assert info.value.code == "offline"


def test_route_relays_and_reports(monkeypatch):
    with fake_api(200) as (url, seen):
        monkeypatch.setenv("PBROKKR_FEEDBACK_URL", url)
        with running_server() as (base, _):
            status, data = get_json(base, "/api/feedback", form())
            assert status == 201 and data["status"] == 200  # 200 from the API = already sent: still a success
            status, data = get_json(base, "/api/feedback", form(rating=9))
            assert status == 400 and data["error"] == "rating"
    assert len(seen) == 1


def test_route_passes_retry_after(monkeypatch):
    with fake_api(429, {"message": "slow down"}, {"Retry-After": "300"}) as (url, _):
        monkeypatch.setenv("PBROKKR_FEEDBACK_URL", url)
        with running_server() as (base, _):
            status, data = get_json(base, "/api/feedback", form())
    assert status == 429 and data["error"] == "rateLimited" and data["retry_after"] == "300"


# ---- presence (the desktop program stops when its window is gone) ------------------------------------------------

def test_presence_rules():
    presence = server.Presence()
    t0 = presence.started
    assert not presence.gone(t0 + 100)
    assert presence.gone(t0 + 181)  # no page ever connected
    presence.beat()
    beat = presence.last_beat
    assert not presence.gone(beat + 149)
    assert presence.gone(beat + 151)  # no heartbeat any more
    presence.bye()
    assert not presence.gone(presence.bye_at + 5)  # a reload sends a heartbeat at once
    assert presence.gone(presence.bye_at + 11)
    presence.beat()
    assert not presence.gone(presence.last_beat + 11)  # the heartbeat after the goodbye cancels it


def test_heartbeat_routes_and_running_instance():
    with running_server() as (base, _):
        assert get_json(base, "/api/heartbeat", b"")[1] == {"ok": True}
        assert get_json(base, "/api/bye", b"")[1] == {"ok": True}
        port = int(base.rsplit(":", 1)[1])
        assert server.running_instance(port) == f"http://127.0.0.1:{port}/"
