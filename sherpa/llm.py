from __future__ import annotations

import datetime as _dt
import json
import time
from typing import Any

import requests

from .config import STATE_DIR, Config, Profile

TIMEOUT = 300        # big free models can be slow to plan a whole box
RETRIES = 2            # extra attempts on the same model after a 429 / 5xx
BACKOFF_CAP = 20.0     # never sleep longer than this between attempts
USAGE_FILE = STATE_DIR / "usage.json"


class LLMError(Exception):
    pass


class TransientError(LLMError):
    """A 429 or 5xx: worth retrying, then worth falling back."""

    def __init__(self, msg: str, retry_after: float | None = None):
        super().__init__(msg)
        self.retry_after = retry_after


class LLMClient:
    def __init__(self, config: Config):
        self.config = config
        self.last_used: Profile | None = None


    def complete(
        self,
        role: str,
        system: str,
        user: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 1500,
        want_json: bool = False,
    ) -> str:
        profile = self.config.profiles.get(role)
        if profile is None:
            raise LLMError(f"No profile configured for role '{role}'.")

        chain = self._usable_chain(profile)
        if not chain:
            # Nothing has a key: surface the primary's error, it says which env var.
            self.config.api_key(profile.provider)
        errors: list[str] = []
        for p in chain:
            try:
                text = self._with_retries(p, system, user, temperature,
                                          max_tokens, want_json)
            except LLMError as exc:
                errors.append(f"{p.provider}:{p.model} -> {exc}")
                continue
            self.last_used = p
            record_usage(p.provider)
            return text
        raise LLMError("Every model in the chain failed:\n  " + "\n  ".join(errors))

    def _usable_chain(self, profile: Profile) -> list[Profile]:
        seen, out = set(), []
        for p in profile.chain():
            ident = (p.provider, p.model)
            if ident in seen or p.provider not in self.config.providers:
                continue
            seen.add(ident)
            if self.config.has_key(p.provider):
                out.append(p)
        return out

    def _with_retries(self, p: Profile, system: str, user: str,
                      temperature: float, max_tokens: int, want_json: bool) -> str:
        pcfg = self.config.provider_config(p.provider)
        key = self.config.api_key(p.provider)
        for attempt in range(RETRIES + 1):
            try:
                if pcfg.get("api") == "anthropic":
                    return self._anthropic(pcfg, key, p.model, system, user,
                                           temperature, max_tokens)
                return self._openai_compatible(pcfg, key, p.model, system, user,
                                               temperature, max_tokens, want_json)
            except TransientError as exc:
                if attempt == RETRIES:
                    raise
                wait = exc.retry_after if exc.retry_after is not None else 2 ** (attempt + 1)
                self._sleep(min(wait, BACKOFF_CAP))
        raise LLMError("unreachable")  # pragma: no cover

    @staticmethod
    def _sleep(seconds: float) -> None:
        time.sleep(seconds)

    def list_models(self, provider: str) -> set[str] | None:
        """Model ids the provider says it serves, or None if it can't be asked."""
        try:
            pcfg = self.config.provider_config(provider)
            key = self.config.api_key(provider)
            if pcfg.get("api") == "anthropic":
                return None
            resp = requests.get(pcfg["base_url"].rstrip("/") + "/models",
                                headers={"Authorization": f"Bearer {key}"}, timeout=30)
            if resp.status_code >= 400:
                return None
            return {m.get("id", "") for m in resp.json().get("data", [])}
        except Exception:
            return None

    def ping(self, provider: str) -> tuple[bool, str]:
        try:
            pcfg = self.config.provider_config(provider)
            key = self.config.api_key(provider)
        except Exception as exc:
            return False, str(exc)
        try:
            if pcfg.get("api") == "anthropic":
                url = pcfg["base_url"].rstrip("/") + "/models"
                resp = requests.get(url, headers=self._anthropic_headers(key),
                                    timeout=30)
            else:
                url = pcfg["base_url"].rstrip("/") + "/models"
                resp = requests.get(url, headers={"Authorization": f"Bearer {key}"},
                                    timeout=30)
            if resp.status_code < 400:
                return True, "ok"
            return False, f"HTTP {resp.status_code}: {resp.text[:200]}"
        except requests.RequestException as exc:
            return False, str(exc)


    def _openai_compatible(
        self, pcfg: dict[str, Any], key: str, model: str, system: str,
        user: str, temperature: float, max_tokens: int, want_json: bool,
    ) -> str:
        url = pcfg["base_url"].rstrip("/") + "/chat/completions"
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                   **pcfg.get("headers", {})}
        extra = pcfg.get("extra_body") or {}

        def payload(include_json: bool) -> dict[str, Any]:
            body: dict[str, Any] = {
                "model": model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            body.update(extra)
            if include_json:
                body["response_format"] = {"type": "json_object"}
            return body

        try:
            resp = self._post(url, headers, payload(want_json))
        except LLMError as exc:
            if want_json and "HTTP 400" in str(exc):
                resp = self._post(url, headers, payload(False))
            else:
                raise
        return self._choice_text(resp, max_tokens)

    @staticmethod
    def _choice_text(resp: dict[str, Any], max_tokens: int) -> str:
        try:
            choice = resp["choices"][0]
            content = choice["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"Unexpected response shape: {json.dumps(resp)[:300]}") from exc
        if content and content.strip():
            return content
        finish = choice.get("finish_reason")
        raise LLMError(
            f"Model returned empty content (finish_reason={finish}, "
            f"max_tokens={max_tokens}). If you're on a thinking model, raise "
            f"max_tokens or point the role at a lighter model in sherpa.yaml."
        )


    @staticmethod
    def _anthropic_headers(key: str) -> dict[str, str]:
        return {
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

    def _anthropic(
        self, pcfg: dict[str, Any], key: str, model: str, system: str,
        user: str, temperature: float, max_tokens: int,
    ) -> str:
        url = pcfg["base_url"].rstrip("/") + "/messages"
        payload = {
            "model": model,
            "system": system,
            "messages": [{"role": "user", "content": user}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        resp = self._post(url, self._anthropic_headers(key), payload)
        try:
            parts = resp["content"]
            text = "".join(p.get("text", "") for p in parts)
        except (KeyError, TypeError) as exc:
            raise LLMError(f"Unexpected Anthropic response: {json.dumps(resp)[:300]}") from exc
        if not text.strip():
            raise LLMError(
                f"Model returned empty content (stop_reason="
                f"{resp.get('stop_reason')}, max_tokens={max_tokens}). "
                f"Raise max_tokens in sherpa.yaml."
            )
        return text


    @staticmethod
    def _post(url: str, headers: dict[str, str], payload: dict[str, Any]) -> dict[str, Any]:
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=TIMEOUT)
        except requests.RequestException as exc:
            raise LLMError(f"Request to {url} failed: {exc}") from exc
        if resp.status_code == 429 or resp.status_code >= 500:
            raise TransientError(
                f"HTTP {resp.status_code} (rate limited or busy): {resp.text[:150]}",
                retry_after=_retry_after(resp),
            )
        if resp.status_code >= 400:
            raise LLMError(f"HTTP {resp.status_code} from {url}: {resp.text[:300]}")
        try:
            return resp.json()
        except ValueError as exc:
            raise LLMError(f"Provider returned non-JSON: {resp.text[:300]}") from exc


def _retry_after(resp: requests.Response) -> float | None:
    value = resp.headers.get("Retry-After") if resp.headers else None
    try:
        return float(value) if value is not None else None
    except ValueError:
        return None


def _today() -> str:
    return _dt.date.today().isoformat()


def load_usage() -> dict[str, int]:
    """Successful model calls made today, per provider."""
    try:
        data = json.loads(USAGE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if data.get("date") != _today():
        return {}
    return {k: int(v) for k, v in data.get("calls", {}).items()}


def record_usage(provider: str) -> None:
    calls = load_usage()
    calls[provider] = calls.get(provider, 0) + 1
    try:
        USAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
        USAGE_FILE.write_text(json.dumps({"date": _today(), "calls": calls}),
                              encoding="utf-8")
    except OSError:
        pass  # usage tracking is a convenience, never a reason to fail a hint
