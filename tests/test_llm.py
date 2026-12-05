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


# --- fallback chain, retries, usage -------------------------------------

from sherpa import llm as llm_mod
from sherpa.llm import TransientError


def chain_config(monkeypatch, keys):
    for env in ("NVIDIA_API_KEY", "OPENROUTER_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY"):
        monkeypatch.delenv(env, raising=False)
    for env in keys:
        monkeypatch.setenv(env, "k")
    cfg = load_config()
    return cfg


def fake_client(monkeypatch, cfg, behaviour, tmp_path):
    c = LLMClient(cfg)
    calls = []
    monkeypatch.setattr(c, "_sleep", lambda s: None)
    monkeypatch.setattr(llm_mod, "USAGE_FILE", tmp_path / "usage.json")

    def fake(pcfg, key, model, system, user, t, m, j):
        calls.append(model)
        return behaviour(model, len(calls))

    monkeypatch.setattr(c, "_openai_compatible", fake)
    return c, calls


def test_default_chains_put_full_models_first(monkeypatch):
    cfg = chain_config(monkeypatch, [])
    planner, coach = cfg.profiles["planner"], cfg.profiles["coach"]
    assert (planner.provider, planner.model) == ("nvidia", "z-ai/glm-5.3")
    assert coach.provider == "nvidia" and "deepseek" in coach.model
    # every free backup is reachable from both roles
    for prof in (planner, coach):
        assert {p.provider for p in prof.chain()} >= {"nvidia", "openrouter", "gemini", "groq"}
        assert prof.chain()[-1].provider == "groq"


def test_retries_then_succeeds_on_same_model(monkeypatch, tmp_path):
    cfg = chain_config(monkeypatch, ["NVIDIA_API_KEY"])

    def behaviour(model, n):
        if n == 1:
            raise TransientError("HTTP 429")
        return "ok"

    c, calls = fake_client(monkeypatch, cfg, behaviour, tmp_path)
    assert c.complete("coach", "s", "u") == "ok"
    assert len(calls) == 2 and c.last_used.provider == "nvidia"


def test_falls_back_when_primary_stays_rate_limited(monkeypatch, tmp_path):
    cfg = chain_config(monkeypatch, ["NVIDIA_API_KEY", "OPENROUTER_API_KEY"])

    def behaviour(model, n):
        if not model.endswith(":free"):
            raise TransientError("HTTP 429")
        return "from openrouter"

    c, calls = fake_client(monkeypatch, cfg, behaviour, tmp_path)
    assert c.complete("planner", "s", "u") == "from openrouter"
    # both NVIDIA models were retried before moving on
    assert calls.count("z-ai/glm-5.3") == llm_mod.RETRIES + 1
    assert calls.count("deepseek-ai/deepseek-v4-pro-0813") == llm_mod.RETRIES + 1
    assert c.last_used.model == "nvidia/nemotron-3-ultra-550b-a55b:free"
    assert llm_mod.load_usage() == {"openrouter": 1}


def test_skips_fallbacks_without_a_key(monkeypatch, tmp_path):
    cfg = chain_config(monkeypatch, ["GROQ_API_KEY"])
    c, calls = fake_client(monkeypatch, cfg, lambda m, n: "groq says hi", tmp_path)
    assert c.complete("coach", "s", "u") == "groq says hi"
    assert calls == ["openai/gpt-oss-120b"]


def test_non_transient_error_moves_on_without_retry(monkeypatch, tmp_path):
    cfg = chain_config(monkeypatch, ["NVIDIA_API_KEY", "OPENROUTER_API_KEY"])

    def behaviour(model, n):
        if n == 1:
            raise LLMError("HTTP 404: model not found")
        return "ok"

    c, calls = fake_client(monkeypatch, cfg, behaviour, tmp_path)
    assert c.complete("coach", "s", "u") == "ok"
    assert calls[0] == cfg.profiles["coach"].model and len(calls) == 2


def test_no_keys_at_all_raises_config_error(monkeypatch):
    from sherpa.config import ConfigError
    cfg = chain_config(monkeypatch, [])
    with pytest.raises(ConfigError) as exc:
        LLMClient(cfg).complete("coach", "s", "u")
    assert "NVIDIA_API_KEY" in str(exc.value)


def test_extra_body_and_headers_reach_the_request(monkeypatch):
    c = client()
    seen = {}

    def fake_post(url, headers, payload):
        seen.update(headers=headers, payload=payload)
        return {"choices": [{"message": {"content": "x"}}]}

    monkeypatch.setattr(c, "_post", fake_post)
    pcfg = {"base_url": "http://x/v1", "extra_body": {"reasoning": {"effort": "low"}},
            "headers": {"X-Title": "Sherpa"}}
    c._openai_compatible(pcfg, "k", "m", "s", "u", 0.0, 100, want_json=False)
    assert seen["payload"]["reasoning"] == {"effort": "low"}
    assert seen["headers"]["X-Title"] == "Sherpa"
