from __future__ import annotations

import json
from typing import Any

import requests

from .config import Config

TIMEOUT = 120


class LLMError(Exception):
    pass


class LLMClient:
    def __init__(self, config: Config):
        self.config = config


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
        pcfg = self.config.provider_config(profile.provider)
        key = self.config.api_key(profile.provider)

        if pcfg.get("api") == "anthropic":
            return self._anthropic(pcfg, key, profile.model, system, user,
                                   temperature, max_tokens)
        return self._openai_compatible(pcfg, key, profile.model, system, user,
                                       temperature, max_tokens, want_json)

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
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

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
        if resp.status_code == 429:
            raise LLMError(
                "Rate limited by the provider (HTTP 429). On a free tier this "
                "just means you've hit the per-minute or per-day cap — wait a "
                "bit, or switch the profile to another provider in sherpa.yaml."
            )
        if resp.status_code >= 400:
            raise LLMError(f"HTTP {resp.status_code} from {url}: {resp.text[:300]}")
        try:
            return resp.json()
        except ValueError as exc:
            raise LLMError(f"Provider returned non-JSON: {resp.text[:300]}") from exc
