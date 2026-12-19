"""A small client for a Messages-style model API. Finished: you don't need to change it.

It reads MODEL_BASE_URL, MODEL_API_KEY and MODEL_NAME from the environment unless you pass them.
The tests point it at a fake model endpoint on your machine (tests/support/fake_model.py).
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field

DEFAULT_BASE_URL = "https://api.anthropic.com"
DEFAULT_MODEL = "claude-haiku-5-5"


@dataclass(frozen=True)
class Message:
    role: str  # "user" or "assistant"
    content: str


@dataclass(frozen=True)
class ModelRequest:
    system: str
    messages: list[Message] = field(default_factory=list)
    temperature: float = 0.0
    max_tokens: int = 300


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


class ModelError(Exception):
    """A call that failed. kind is auth, rate_limited, server, network or bad_reply."""

    def __init__(self, kind: str, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.kind = kind
        self.status = status


class ModelClient:
    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float = 10.0,
    ) -> None:
        self.base_url = (base_url or os.environ.get("MODEL_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.api_key = api_key or os.environ.get("MODEL_API_KEY") or ""
        self.model = model or os.environ.get("MODEL_NAME") or DEFAULT_MODEL
        self.timeout = timeout

    def send(self, request: ModelRequest) -> Reply:
        body = json.dumps(
            {
                "model": self.model,
                "system": request.system,
                "messages": [{"role": m.role, "content": m.content} for m in request.messages],
                "temperature": request.temperature,
                "max_tokens": request.max_tokens,
            }
        ).encode()
        http = urllib.request.Request(
            f"{self.base_url}/v1/messages",
            data=body,
            method="POST",
            headers={
                "content-type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
        )
        try:
            with urllib.request.urlopen(http, timeout=self.timeout) as response:
                data = json.loads(response.read())
        except urllib.error.HTTPError as error:
            kind = {401: "auth", 403: "auth", 429: "rate_limited"}.get(
                error.code, "server" if error.code >= 500 else "bad_reply"
            )
            # Never put the key in a message.
            raise ModelError(kind, f"the model endpoint answered {error.code}", error.code) from None
        except (urllib.error.URLError, TimeoutError) as error:
            raise ModelError("network", f"the model endpoint could not be reached: {error}") from None
        try:
            text = "".join(b["text"] for b in data["content"] if b.get("type") == "text")
            usage = data["usage"]
            return Reply(text, int(usage["input_tokens"]), int(usage["output_tokens"]))
        except (KeyError, TypeError, ValueError):
            raise ModelError("bad_reply", "the model's answer was not in the expected shape") from None
