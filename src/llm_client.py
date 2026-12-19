"""Multi-provider free LLM client supporting Groq (gsk_*), Google Gemini (AIza*), and OpenRouter (sk-or-*).

Features:
- Auto-detects ALL configured keys from environment / Streamlit Secrets (`GROQ_API_KEY`,
  `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `OPENROUTER_API_KEY`, `API_KEY`) and routes by prefix too.
- Uses Gemini's official OpenAI-compatible endpoint (zero extra SDK dependencies).
- Dynamically discovers live models per provider, prioritizing Qwen on Groq/OpenRouter and
  Gemini Flash for fast reasoning & vision.
- Automatic cross-provider fallback: if Groq is rate-limited or lacks a vision model, it
  seamlessly falls back to Gemini (or OpenRouter) when configured.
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
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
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

GEMINI_TEXT_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-1.5-flash",
]

GEMINI_VISION_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
]

_MODELS_CACHE: dict[str, dict[str, Any]] = {
    "groq": {"ts": 0.0, "text": [], "vision": []},
    "gemini": {"ts": 0.0, "text": GEMINI_TEXT_MODELS, "vision": GEMINI_VISION_MODELS},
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


def _infer_provider(key: str, default: str = "openrouter") -> str:
    k = key.strip()
    if k.startswith("gsk_"):
        return "groq"
    if k.startswith("AIza"):
        return "gemini"
    if k.startswith("sk-or-"):
        return "openrouter"
    return default


def get_all_provider_keys(override_key: str = "") -> dict[str, str]:
    """Return a dict mapping provider -> api_key for every configured provider."""
    found: dict[str, str] = {}

    if override_key and override_key.strip():
        k = override_key.strip()
        found[_infer_provider(k, "groq")] = k

    for secret_name, default_prov in (
        ("GROQ_API_KEY", "groq"),
        ("GEMINI_API_KEY", "gemini"),
        ("GOOGLE_API_KEY", "gemini"),
        ("OPENROUTER_API_KEY", "openrouter"),
        ("API_KEY", "groq"),
    ):
        val = _read_secret(secret_name)
        if val:
            prov = _infer_provider(val, default_prov)
            found.setdefault(prov, val)

    return found


def get_api_credentials(override_key: str = "") -> tuple[str, str]:
    """Return primary (api_key, provider) in priority order: groq -> gemini -> openrouter."""
    all_keys = get_all_provider_keys(override_key)
    for prov in ("groq", "gemini", "openrouter"):
        if prov in all_keys:
            return all_keys[prov], prov
    return "", ""


def get_api_key(override_key: str = "") -> str:
    """Backward-compatible helper returning the primary API key string."""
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
    """Discover live text and vision models for the specified provider."""
    if provider == "groq":
        return _discover_groq_models(api_key=api_key, force_refresh=force_refresh)
    if provider == "gemini":
        return list(GEMINI_TEXT_MODELS), list(GEMINI_VISION_MODELS)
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


def _make_openai_client(provider: str, api_key: str) -> OpenAI:
    if provider == "groq":
        return OpenAI(base_url=GROQ_BASE_URL, api_key=api_key, timeout=45.0)
    if provider == "gemini":
        return OpenAI(base_url=GEMINI_BASE_URL, api_key=api_key, timeout=45.0)
    return OpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=api_key,
        default_headers={
            "HTTP-Referer": "https://visual-concept-deconstructor.streamlit.app",
            "X-Title": "Visual Concept Deconstructor",
        },
        timeout=45.0,
    )


class MultiModelClient:
    """Multi-provider OpenAI-compatible client with automatic cross-provider fallback."""

    def __init__(
        self,
        api_key: str,
        preferred_model: str = "Auto (Qwen-first free)",
        provider: str = "",
        extra_keys: Optional[dict[str, str]] = None,
    ) -> None:
        self.api_key = api_key
        self.preferred_model = preferred_model
        self.provider = provider or _infer_provider(api_key, "groq")

        # Build ordered provider->key map for seamless fallback (Groq <-> Gemini <-> OpenRouter)
        self.provider_keys: dict[str, str] = {self.provider: self.api_key}
        if extra_keys:
            for p, k in extra_keys.items():
                if k and p not in self.provider_keys:
                    self.provider_keys[p] = k

    def _execution_plan(self, need_vision: bool = False) -> list[tuple[str, str, str]]:
        """Return list of (provider, api_key, model_id) attempts."""
        plan: list[tuple[str, str, str]] = []

        # For vision images, prefer Gemini first if configured (strongest free multimodal OCR)
        ordered_providers = list(self.provider_keys.keys())
        if need_vision and "gemini" in ordered_providers:
            ordered_providers = ["gemini"] + [p for p in ordered_providers if p != "gemini"]

        for prov in ordered_providers:
            pkey = self.provider_keys[prov]
            text_models, vision_models = discover_free_models(provider=prov, api_key=pkey)
            pool = list(vision_models if need_vision else text_models)

            if (
                prov == self.provider
                and self.preferred_model
                and not self.preferred_model.startswith("Auto")
                and not need_vision
            ):
                pool = [self.preferred_model] + [m for m in pool if m != self.preferred_model]

            for mid in pool[:3]:
                plan.append((prov, pkey, mid))

        return plan[:7]

    def call_json(
        self,
        system_prompt: str,
        user_text: str,
        image_b64: Optional[str] = None,
        image_mime: str = "image/jpeg",
        temperature: float = 0.25,
    ) -> tuple[dict[str, Any], str]:
        """Try prioritized models across all configured providers until valid JSON is returned."""
        need_vision = bool(image_b64)
        plan = self._execution_plan(need_vision=need_vision)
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

        clients_cache: dict[str, OpenAI] = {}
        for prov, pkey, model_id in plan:
            try:
                client = clients_cache.setdefault(prov, _make_openai_client(prov, pkey))
                resp = client.chat.completions.create(
                    model=model_id,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content},
                    ],
                    temperature=temperature,
                    max_tokens=2048,
                )
                content = (resp.choices[0].message.content or "").strip()
                parsed = extract_json_object(content)
                return parsed, f"{prov}:{model_id}"
            except Exception as exc:
                errors.append(f"{prov}/{model_id}: {str(exc)[:150]}")
                continue

        raise RuntimeError(
            "All tried free models failed across configured providers. Details:\n- " + "\n- ".join(errors)
        )
