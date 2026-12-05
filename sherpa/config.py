from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

LEVELS = ("beginner", "intermediate", "advanced")

STATE_DIR = Path(os.environ.get("SHERPA_HOME", Path.home() / ".sherpa"))

DEFAULT_CONFIG: dict[str, Any] = {
    "level": "beginner",
    "scope": {
        "allow": ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"],
        "allow_public": False,
    },
    # Ordered best-first for security work, all free. Sherpa retries a busy
    # model, then walks down the list, skipping providers you have no key for.
    # Full-size models live on NVIDIA's free endpoint (no daily cap, ~40 req/min);
    # OpenRouter's :free models are weaker and capped at 50 calls/day per account.
    "profiles": {
        "planner": {
            "provider": "nvidia",
            "model": "z-ai/glm-5.3",
            "fallbacks": [
                {"provider": "nvidia", "model": "deepseek-ai/deepseek-v4-pro-0813"},
                {"provider": "openrouter", "model": "nvidia/nemotron-3-ultra-550b-a55b:free"},
                {"provider": "openrouter", "model": "google/gemma-4-31b-it:free"},
                {"provider": "gemini", "model": "gemini-flash-latest"},
                {"provider": "groq", "model": "openai/gpt-oss-120b"},
            ],
        },
        "coach": {
            "provider": "nvidia",
            "model": "deepseek-ai/deepseek-v4.1-flash",
            "fallbacks": [
                {"provider": "openrouter", "model": "nvidia/nemotron-3-ultra-550b-a55b:free"},
                {"provider": "openrouter", "model": "google/gemma-4-31b-it:free"},
                {"provider": "gemini", "model": "gemini-flash-latest"},
                {"provider": "groq", "model": "openai/gpt-oss-120b"},
            ],
        },
    },
    "providers": {
        "nvidia": {
            "base_url": "https://integrate.api.nvidia.com/v1",
            "api_key_env": "NVIDIA_API_KEY",
        },
        "openrouter": {
            "base_url": "https://openrouter.ai/api/v1",
            "api_key_env": "OPENROUTER_API_KEY",
            # Reasoning models think before answering; keep it short so the
            # thinking does not eat the whole token budget on a free tier.
            "extra_body": {"reasoning": {"effort": "low"}},
            "headers": {"X-Title": "Sherpa CTF coach"},
        },
        "gemini": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
            "api_key_env": "GEMINI_API_KEY",
        },
        "groq": {
            "base_url": "https://api.groq.com/openai/v1",
            "api_key_env": "GROQ_API_KEY",
        },
        "ollama": {
            "base_url": "http://localhost:11434/v1",
            "api_key_env": "OLLAMA_API_KEY",
        },
        "openai": {
            "base_url": "https://api.openai.com/v1",
            "api_key_env": "OPENAI_API_KEY",
        },
        "anthropic": {
            "api": "anthropic",
            "base_url": "https://api.anthropic.com/v1",
            "api_key_env": "ANTHROPIC_API_KEY",
        },
    },
}


class ConfigError(Exception):
    pass


@dataclass
class Profile:

    provider: str
    model: str
    fallbacks: list["Profile"] = field(default_factory=list)

    def chain(self) -> list["Profile"]:
        """The primary model first, then each fallback in order."""
        return [self, *self.fallbacks]


@dataclass
class Config:
    level: str
    scope_allow: list[str]
    scope_allow_public: bool
    profiles: dict[str, Profile]
    providers: dict[str, dict[str, Any]]
    source: Path | None = field(default=None)

    def provider_config(self, name: str) -> dict[str, Any]:
        if name not in self.providers:
            raise ConfigError(
                f"Unknown provider '{name}'. Known providers: "
                f"{', '.join(sorted(self.providers))}."
            )
        return self.providers[name]

    def has_key(self, provider: str) -> bool:
        try:
            return bool(self.api_key(provider))
        except ConfigError:
            return False

    def api_key(self, provider: str) -> str:
        pcfg = self.provider_config(provider)
        env_name = pcfg.get("api_key_env", "")
        key = os.environ.get(env_name, "").strip()
        if not key:
            raise ConfigError(
                f"No API key for provider '{provider}'. Set {env_name} in your "
                f"environment or .env file. See .env.example for where to get one."
            )
        return key


def _find_config_file(explicit: str | None) -> Path | None:
    if explicit:
        p = Path(explicit).expanduser()
        if not p.is_file():
            raise ConfigError(f"Config file not found: {p}")
        return p
    for candidate in (Path.cwd() / "sherpa.yaml", STATE_DIR / "sherpa.yaml"):
        if candidate.is_file():
            return candidate
    return None


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def _profile(role: str, spec: Any) -> Profile:
    if not isinstance(spec, dict) or "provider" not in spec or "model" not in spec:
        raise ConfigError(f"Profile '{role}' needs a provider and a model.")
    fallbacks = []
    for fb in spec.get("fallbacks") or []:
        if not isinstance(fb, dict) or "provider" not in fb or "model" not in fb:
            raise ConfigError(f"Each fallback of '{role}' needs a provider and a model.")
        fallbacks.append(Profile(provider=fb["provider"], model=fb["model"]))
    return Profile(provider=spec["provider"], model=spec["model"], fallbacks=fallbacks)


def load_config(path: str | None = None) -> Config:
    load_dotenv()

    merged = dict(DEFAULT_CONFIG)
    source: Path | None = None
    cfg_file = _find_config_file(path)
    if cfg_file is not None:
        with cfg_file.open(encoding="utf-8") as fh:
            user_cfg = yaml.safe_load(fh) or {}
        if not isinstance(user_cfg, dict):
            raise ConfigError(f"{cfg_file} must contain a YAML mapping.")
        merged = _deep_merge(merged, user_cfg)
        source = cfg_file

    level = str(merged.get("level", "beginner")).lower()
    if level not in LEVELS:
        raise ConfigError(f"level must be one of {LEVELS}, got '{level}'.")

    scope = merged.get("scope", {})
    profiles = {role: _profile(role, spec)
                for role, spec in merged["profiles"].items()}

    return Config(
        level=level,
        scope_allow=list(scope.get("allow", [])),
        scope_allow_public=bool(scope.get("allow_public", False)),
        profiles=profiles,
        providers=merged["providers"],
        source=source,
    )
