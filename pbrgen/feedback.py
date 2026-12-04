"""Help > Leave feedback: sends the user's feedback to the author's feedback API (Feathers service `feedbacks`).

The page posts to the local server (`POST /api/feedback`), and the server relays to the API with urllib: no CORS
setup is needed on the API, and only the fields the API accepts ever leave this computer. Standard library only.

API contract (owner's guide, 2026-12-04):
  POST https://api.zapbot.sims.dev.br/feedbacks, no auth, headers Content-Type: application/json and
  Idempotency-Key: a UUID v4 per logical submission (a retry reuses it). Body keys: origin, type, rating (1..5),
  liked / disliked (<= 1000), comment (<= 2000), at least one of the three; email (required), name (<= 120),
  client {platform, appVersion, locale}. Any other key is a 400. 201 = created, 200 = already sent with that key,
  429 = rate limited (Retry-After), 413 = body > 16 KiB.

PBROKKR_FEEDBACK_URL overrides the endpoint (the tests point it at a local server).
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

from . import __version__

DEFAULT_URL = "https://api.zapbot.sims.dev.br/feedbacks"
ORIGIN = "pbrokkr"
TYPES = ("general", "bug", "feature", "suggestion", "complaint", "other")
LIMITS = {"name": 120, "comment": 2000, "liked": 1000, "disliked": 1000}
TIMEOUT_S = 20

_UUID4 = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class FeedbackError(Exception):
    """A refusal to show in the form: `code` is a key the UI translates (feedback.error.<code>)."""

    def __init__(self, code, status=400, detail="", retry_after=None):
        super().__init__(detail or code)
        self.code, self.status, self.detail, self.retry_after = code, status, detail, retry_after


def endpoint():
    return os.environ.get("PBROKKR_FEEDBACK_URL") or DEFAULT_URL


def platform():
    return {"win32": "windows", "darwin": "macos"}.get(sys.platform, "linux" if sys.platform.startswith("linux") else sys.platform)


def _text(value, limit, field):
    text = (value or "").strip() if isinstance(value, str) else ""
    if len(text) > limit:
        raise FeedbackError("tooLong", detail=field)
    return text or None


def build_body(form):
    """The API body from the form, checked the way the API checks it, so a form error never costs a request."""
    kind = form.get("type")
    if kind not in TYPES:
        raise FeedbackError("type")
    rating = form.get("rating")
    if not isinstance(rating, int) or isinstance(rating, bool) or not 1 <= rating <= 5:
        raise FeedbackError("rating")
    email = (form.get("email") or "").strip().lower() if isinstance(form.get("email"), str) else ""
    if not _EMAIL.match(email):
        raise FeedbackError("email")
    texts = {field: _text(form.get(field), limit, field) for field, limit in LIMITS.items()}
    if not (texts["comment"] or texts["liked"] or texts["disliked"]):
        raise FeedbackError("comment")
    body = {"origin": ORIGIN, "type": kind, "rating": rating, "email": email, **texts}
    locale = form.get("locale") if isinstance(form.get("locale"), str) else None
    body["client"] = {"platform": platform(), "appVersion": __version__, "locale": locale or None}
    return body


def send(form, url=None):
    """Relays one submission. form: {key, type, rating, email, name, comment, liked, disliked, locale}.
    Returns {"status": 201 | 200, "id"}; raises FeedbackError otherwise."""
    key = form.get("key")
    if not isinstance(key, str) or not _UUID4.match(key.lower()):
        raise FeedbackError("key")
    body = build_body(form)
    request = urllib.request.Request(
        url or endpoint(), data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "Idempotency-Key": key.lower(),
                 "User-Agent": f"PBrokkR/{__version__} ({platform()})"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            data = json.loads(response.read() or b"{}")
            return {"status": response.status, "id": data.get("_id")}
    except urllib.error.HTTPError as exc:
        detail = _message(exc)
        if exc.code == 429:
            raise FeedbackError("rateLimited", 429, detail, exc.headers.get("Retry-After")) from None
        if exc.code in (400, 413):
            raise FeedbackError("rejected", 400, detail) from None
        raise FeedbackError("server", 502, f"HTTP {exc.code} {detail}".strip()) from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise FeedbackError("offline", 502, str(getattr(exc, "reason", exc))) from None


def _message(exc):
    try:
        data = json.loads(exc.read() or b"{}")
    except (ValueError, OSError):
        return ""
    return str(data.get("message") or "")[:300] if isinstance(data, dict) else ""
