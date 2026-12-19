"""A fake model endpoint on your machine, so the tests need no paid account.

    with FakeModel(replies=['{"category": "billing", ...}']) as model:
        client = ModelClient(base_url=model.url, api_key="test")
        ...
        model.requests  # every request body it received, oldest first

Each reply is the next string in `replies` (when they run out, the last one again). Set
`fail_with` to an HTTP status to fail every call. Tokens are counted as about 4 characters each.

Run it by hand with `python -m tests.support.fake_model`: it prints the two export lines.
"""

from __future__ import annotations

import json
import math
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

DEFAULT_REPLY = '{"category": "other", "urgency": "normal", "summary": "A question for support."}'


def count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)


class FakeModel:
    def __init__(self, replies: list[str] | None = None, fail_with: int | None = None) -> None:
        self.replies = list(replies or [DEFAULT_REPLY])
        self.fail_with = fail_with
        self.requests: list[dict[str, Any]] = []
        self._served = 0
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802 (http.server's name)
                length = int(self.headers.get("content-length") or 0)
                body = json.loads(self.rfile.read(length) or b"{}")
                fake.requests.append(body)
                if fake.fail_with:
                    self._answer(fake.fail_with, {"error": {"type": "fake_error"}})
                    return
                text = fake.replies[min(fake._served, len(fake.replies) - 1)]
                fake._served += 1
                prompt = body.get("system", "") + "".join(
                    m.get("content", "") for m in body.get("messages", [])
                )
                self._answer(
                    200,
                    {
                        "content": [{"type": "text", "text": text}],
                        "usage": {
                            "input_tokens": count_tokens(prompt),
                            "output_tokens": count_tokens(text),
                        },
                    },
                )

            def _answer(self, status: int, payload: dict[str, Any]) -> None:
                data = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args: Any) -> None:
                pass

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}"

    def __enter__(self) -> "FakeModel":
        self._thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self._server.shutdown()
        self._server.server_close()


if __name__ == "__main__":
    with FakeModel() as model:
        print(f"export MODEL_BASE_URL={model.url}")
        print("export MODEL_API_KEY=fake-key")
        print("Fake model running. Press Ctrl+C to stop.")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
