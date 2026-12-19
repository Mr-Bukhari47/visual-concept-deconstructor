"""Multi-provider free LLM client supporting Groq (gsk_*) and OpenRouter (sk-or-*).

Features:
- Auto-detects provider from key name (`GROQ_API_KEY` / `OPENROUTER_API_KEY`) OR key prefix (`gsk_` vs `sk-or-`).
- Dynamically discovers live models from Groq (`/openai/v1/models`) or OpenRouter (`/api/v1/models`).
- Prioritizes Qwen models first, then Llama / Gemini / Mistral / DeepSeek, with automatic fallback across up to 5 models.
"""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Optional

import httpx
from openai import OpenAI

from src.config import PREFERRED_TEXT_MODEL_KEYWORDS, PREFERRED_VISION_MODEL_KEYWORDS

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

PREFERRED_GROQ_TEXT_KEYWORDS = [
    "qwen/",
    "qwen",
    "llama-3.3-70b",
    "gpt-oss-120b",
    "gpt-oss-20b",
    "llama-4",
    "llama-3.1-8b",
]

PREFERRED_GROQ_VISION_KEYWORDS = [
    "llama-4-scout",
    "llama-4-maverick",
    "llama-4",
    "vision",
    "vl",
]

_MODELS_CACHE: dict[str, dict[str, Any]] = {
    "groq": {"ts": 0.0, "text": [], "vision": []},
    "openrouter": {"ts": 0.0, "text": [], "vision": []},
}
_CACHE_TTL_SECONDS = 600


def _read_secret(name: str) -> str:
    env_val = os.getenv(name, "").strip()
    if env_val and "your-key-here" not in env_val:
        return env_val
    try:
        import streamlit as st

        val = st.secrets.get(name, "")
        if val and str(val).strip() and "your-key-here" not in str(val):
            return str(val).strip()
    except Exception:
        pass
    return ""


def get_api_credentials(override_key: str = "") -> tuple[str, str]:
    """Return (api_key, provider) where provider in {'groq', 'openrouter', ''}."""
    if override_key and override_key.strip():
        k = override_key.strip()
        return k, ("groq" if k.startswith("gsk_") else "openrouter")

    groq_key = _read_secret("GROQ_API_KEY")
    if groq_key:
        return groq_key, "groq"

    or_key = _read_secret("OPENROUTER_API_KEY")
    if or_key:
        # Handle the case where a Groq key (gsk_...) was pasted under OPENROUTER_API_KEY
        if or_key.startswith("gsk_"):
            return or_key, "groq"
        return or_key, "openrouter"

    generic_key = _read_secret("API_KEY")
    if generic_key:
        return generic_key, ("groq" if generic_key.startswith("gsk_") else "openrouter")

    return "", ""


def get_api_key(override_key: str = "") -> str:
    """Backward-compatible helper returning the active API key string."""
    key, _ = get_api_credentials(override_key)
    return key


def _rank_model(model_id: str, keywords: list[str]) -> int:
    mid = model_id.lower()
    for idx, kw in enumerate(keywords):
        if kw in mid:
            return idx
    return len(keywords) + 1


def _discover_groq_models(api_key: str = "", force_refresh: bool = False) -> tuple[list[str], list[str]]:
    now = time.time()
    cache = _MODELS_CACHE["groq"]
    if not force_refresh and cache["text"] and (now - cache["ts"] < _CACHE_TTL_SECONDS):
        return cache["text"], cache["vision"]

    fallback_text = [
        "qwen/qwen3-32b",
        "llama-3.3-70b-versatile",
        "openai/gpt-oss-120b",
        "llama-3.1-8b-instant",
    ]
    fallback_vision = [
        "meta-llama/llama-4-scout-17b-16e-instruct",
        "meta-llama/llama-4-maverick-17b-128e-instruct",
    ]

    if not api_key:
        return fallback_text, fallback_vision

    try:
        resp = httpx.get(
            f"{GROQ_BASE_URL}/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10.0,
        )
        resp.raise_for_status()
        items = resp.json().get("data", [])
    except Exception:
        return fallback_text, fallback_vision

    text_models: list[str] = []
    vision_models: list[str] = []
    skip_markers = ("whisper", "tts", "playai", "guard", "safeguard", "embed", "rerank", "distil-whisper")

    for item in items:
        mid = str(item.get("id", "")).strip()
        if not mid or item.get("active") is False:
            continue
        low = mid.lower()
        if any(s in low for s in skip_markers):
            continue
        text_models.append(mid)
        if any(k in low for k in ("llama-4", "vision", "-vl", "llava")):
            vision_models.append(mid)

    text_models = sorted(set(text_models), key=lambda m: (_rank_model(m, PREFERRED_GROQ_TEXT_KEYWORDS), m))
    vision_models = sorted(set(vision_models), key=lambda m: (_rank_model(m, PREFERRED_GROQ_VISION_KEYWORDS), m))

    if not text_models:
        text_models = fallback_text
    if not vision_models:
        vision_models = fallback_vision

    cache["ts"] = now
    cache["text"] = text_models
    cache["vision"] = vision_models
    return text_models, vision_models


def _discover_openrouter_models(force_refresh: bool = False) -> tuple[list[str], list[str]]:
    now = time.time()
    cache = _MODELS_CACHE["openrouter"]
    if not force_refresh and cache["text"] and (now - cache["ts"] < _CACHE_TTL_SECONDS):
        return cache["text"], cache["vision"]

    fallback_text = [
        "qwen/qwen3-next-80b-a3b-instruct:free",
        "qwen/qwen2.5-72b-instruct:free",
        "google/gemini-2.0-flash-exp:free",
        "meta-llama/llama-3.3-70b-instruct:free",
        "mistralai/mistral-small-3.1-24b-instruct:free",
    ]
    fallback_vision = [
        "qwen/qwen2.5-vl-72b-instruct:free",
        "qwen/qwen2.5-vl-32b-instruct:free",
        "google/gemma-3-27b-it:free",
        "meta-llama/llama-3.2-11b-vision-instruct:free",
        "mistralai/mistral-small-3.1-24b-instruct:free",
    ]

    try:
        resp = httpx.get(f"{OPENROUTER_BASE_URL}/models", timeout=10.0)
        resp.raise_for_status()
        items = resp.json().get("data", [])
    except Exception:
        return fallback_text, fallback_vision

    text_models: list[str] = []
    vision_models: list[str] = []

    for item in items:
        mid = str(item.get("id", ""))
        pricing = item.get("pricing") or {}
        prompt_cost = str(pricing.get("prompt", "1"))
        completion_cost = str(pricing.get("completion", "1"))
        is_free = mid.endswith(":free") or (prompt_cost in ("0", "0.0") and completion_cost in ("0", "0.0"))
        if not is_free:
            continue

        arch = item.get("architecture") or {}
        modalities = [str(m).lower() for m in (arch.get("input_modalities") or [])]
        modality_str = str(arch.get("modality", "")).lower()
        is_vision = (
            "image" in modalities
            or "image->" in modality_str
            or "+image" in modality_str
            or "-vl" in mid.lower()
            or "vision" in mid.lower()
        )

        text_models.append(mid)
        if is_vision:
            vision_models.append(mid)

    text_models = sorted(set(text_models), key=lambda m: (_rank_model(m, PREFERRED_TEXT_MODEL_KEYWORDS), m))
    vision_models = sorted(set(vision_models), key=lambda m: (_rank_model(m, PREFERRED_VISION_MODEL_KEYWORDS), m))

    if not text_models:
        text_models = fallback_text
    if not vision_models:
        vision_models = fallback_vision

    cache["ts"] = now
    cache["text"] = text_models
    cache["vision"] = vision_models
    return text_models, vision_models


def discover_free_models(
    provider: str = "groq",
    api_key: str = "",
    force_refresh: bool = False,
) -> tuple[list[str], list[str]]:
    """Discover live text and vision models for the active provider."""
    if provider == "groq":
        return _discover_groq_models(api_key=api_key, force_refresh=force_refresh)
    return _discover_openrouter_models(force_refresh=force_refresh)


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Robustly extract a JSON object from LLM output, stripping <think> tags and fences."""
    text = (raw_text or "").strip()
    text = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if fence:
        text = fence.group(1).strip()

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        candidate = text[start : end + 1]
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed

    raise ValueError("Model response did not contain a valid JSON object.")


class MultiModelClient:
    """OpenAI-compatible client supporting Groq and OpenRouter with automatic model fallback."""

    def __init__(
        self,
        api_key: str,
        preferred_model: str = "Auto (Qwen-first free)",
        provider: str = "",
    ) -> None:
        self.api_key = api_key
        self.preferred_model = preferred_model
        if not provider:
            provider = "groq" if api_key.startswith("gsk_") else "openrouter"
        self.provider = provider

        if self.provider == "groq":
            self.client = OpenAI(
                base_url=GROQ_BASE_URL,
                api_key=api_key,
                timeout=45.0,
            )
        else:
            self.client = OpenAI(
                base_url=OPENROUTER_BASE_URL,
                api_key=api_key,
                default_headers={
                    "HTTP-Referer": "https://visual-concept-deconstructor.streamlit.app",
                    "X-Title": "Visual Concept Deconstructor",
                },
                timeout=45.0,
            )

    def _candidate_models(self, need_vision: bool = False) -> list[str]:
        text_models, vision_models = discover_free_models(
            provider=self.provider, api_key=self.api_key
        )
        pool = list(vision_models if need_vision else text_models)

        env_override = os.getenv("GROQ_MODELS" if self.provider == "groq" else "OPENROUTER_MODELS", "").strip()
        if env_override:
            custom = [m.strip() for m in env_override.split(",") if m.strip()]
            pool = custom + [m for m in pool if m not in custom]

        if self.preferred_model and not self.preferred_model.startswith("Auto") and self.preferred_model in pool:
            pool = [self.preferred_model] + [m for m in pool if m != self.preferred_model]
        elif self.preferred_model and not self.preferred_model.startswith("Auto") and not need_vision:
            pool = [self.preferred_model] + pool

        return pool[:5]

    def call_json(
        self,
        system_prompt: str,
        user_text: str,
        image_b64: Optional[str] = None,
        image_mime: str = "image/jpeg",
        temperature: float = 0.25,
    ) -> tuple[dict[str, Any], str]:
        """Try up to 5 models in priority order until valid JSON is returned."""
        need_vision = bool(image_b64)
        candidates = self._candidate_models(need_vision=need_vision)
        errors: list[str] = []

        if image_b64:
            user_content: Any = [
                {"type": "text", "text": user_text},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{image_mime};base64,{image_b64}"},
                },
            ]
        else:
            user_content = user_text

        for model_id in candidates:
            try:
                kwargs: dict[str, Any] = {
                    "model": model_id,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content},
                    ],
                    "temperature": temperature,
                    "max_tokens": 2048,
                }
                resp = self.client.chat.completions.create(**kwargs)
                content = (resp.choices[0].message.content or "").strip()
                parsed = extract_json_object(content)
                return parsed, f"{self.provider}:{model_id}"
            except Exception as exc:
                errors.append(f"{model_id}: {str(exc)[:160]}")
                continue

        raise RuntimeError(
            f"All tried {self.provider.upper()} models failed. Details:\n- " + "\n- ".join(errors)
        )
