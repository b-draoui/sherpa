import pytest

from sherpa.config import load_config
from sherpa.llm import LLMClient, LLMError

PCFG = {"base_url": "http://example/v1"}


def client():
    return LLMClient(load_config())


def test_choice_text_returns_content():
    resp = {"choices": [{"message": {"content": "hello"}}]}
    assert client()._choice_text(resp, 100) == "hello"


def test_empty_content_raises_with_hint():
    resp = {"choices": [{"message": {"content": ""}, "finish_reason": "length"}]}
    with pytest.raises(LLMError) as exc:
        client()._choice_text(resp, 100)
    assert "max_tokens" in str(exc.value)


def test_json_request_retries_without_response_format(monkeypatch):
    c = client()
    seen = []

    def fake_post(url, headers, payload):
        seen.append(payload)
        if "response_format" in payload:
            raise LLMError("HTTP 400 from http://example: unknown field response_format")
        return {"choices": [{"message": {"content": '{"ok": 1}'}}]}

    monkeypatch.setattr(c, "_post", fake_post)
    out = c._openai_compatible(PCFG, "k", "m", "s", "u", 0.0, 100, want_json=True)
    assert out == '{"ok": 1}'
    assert len(seen) == 2
    assert "response_format" in seen[0] and "response_format" not in seen[1]


def test_rate_limit_is_not_retried(monkeypatch):
    c = client()
    calls = {"n": 0}

    def fake_post(url, headers, payload):
        calls["n"] += 1
        raise LLMError("Rate limited by the provider (HTTP 429).")

    monkeypatch.setattr(c, "_post", fake_post)
    with pytest.raises(LLMError):
        c._openai_compatible(PCFG, "k", "m", "s", "u", 0.0, 100, want_json=True)
    assert calls["n"] == 1
