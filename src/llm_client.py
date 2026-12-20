"""Multi-provider free LLM client supporting Google Gemini, Groq, and OpenRouter.

Fixes & capabilities:
- Reads ALL configured keys from Streamlit Secrets / environment (including nested sections).
- Live-discovers models for Gemini, Groq, and OpenRouter with thread-safe caching.
- Lists ALL models from ALL integrated providers in one unified selector (`provider:model_id`).
- Strictly honors the user's selected model first; in `auto` mode, smart-switches per task
  (e.g. Gemini Flash for Vision OCR & reasoning, Qwen/Llama on Groq for ultra-fast text).
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from typing import Any, Optional

import httpx
from openai import OpenAI

from src.config import PREFERRED_TEXT_MODEL_KEYWORDS, PREFERRED_VISION_MODEL_KEYWORDS

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
GEMINI_MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"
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

PREFERRED_GEMINI_KEYWORDS = [
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-",
]

FALLBACK_GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.5-pro",
    "gemini-1.5-flash",
]

_CACHE_LOCK = threading.Lock()
_MODELS_CACHE: dict[str, dict[str, Any]] = {
    "groq": {"ts": 0.0, "text": [], "vision": []},
    "gemini": {"ts": 0.0, "text": [], "vision": []},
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
        # Check common nested tables in secrets.toml
        for section in ("secrets", "api_keys", "keys", "general"):
            sub = st.secrets.get(section)
            if isinstance(sub, dict) and name in sub:
                sval = str(sub[name]).strip()
                if sval and "your-key-here" not in sval:
                    return sval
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
    """Return provider -> api_key for every integrated provider."""
    found: dict[str, str] = {}

    if override_key and override_key.strip():
        k = override_key.strip()
        found[_infer_provider(k, "groq")] = k

    for secret_name, default_prov in (
        ("GEMINI_API_KEY", "gemini"),
        ("GOOGLE_API_KEY", "gemini"),
        ("GEMINI_KEY", "gemini"),
        ("GROQ_API_KEY", "groq"),
        ("GROQ_KEY", "groq"),
        ("OPENROUTER_API_KEY", "openrouter"),
        ("API_KEY", "groq"),
    ):
        val = _read_secret(secret_name)
        if val:
            prov = _infer_provider(val, default_prov)
            found.setdefault(prov, val)

    return found


def get_api_credentials(override_key: str = "") -> tuple[str, str]:
    """Return primary (api_key, provider) in priority order."""
    all_keys = get_all_provider_keys(override_key)
    for prov in ("gemini", "groq", "openrouter"):
        if prov in all_keys:
            return all_keys[prov], prov
    return "", ""


def get_api_key(override_key: str = "") -> str:
    key, _ = get_api_credentials(override_key)
    return key


def _rank_model(model_id: str, keywords: list[str]) -> int:
    mid = model_id.lower()
    for idx, kw in enumerate(keywords):
        if kw in mid:
            return idx
    return len(keywords) + 1


def _discover_gemini_models(api_key: str = "", force_refresh: bool = False) -> tuple[list[str], list[str]]:
    now = time.time()
    with _CACHE_LOCK:
        cache = _MODELS_CACHE["gemini"]
        if not force_refresh and cache["text"] and (now - cache["ts"] < _CACHE_TTL_SECONDS):
            return list(cache["text"]), list(cache["vision"])

    if not api_key:
        return list(FALLBACK_GEMINI_MODELS), list(FALLBACK_GEMINI_MODELS)

    try:
        resp = httpx.get(GEMINI_MODELS_URL, params={"key": api_key}, timeout=10.0)
        resp.raise_for_status()
        items = resp.json().get("models", [])
    except Exception:
        return list(FALLBACK_GEMINI_MODELS), list(FALLBACK_GEMINI_MODELS)

    models: list[str] = []
    skip = ("embedding", "aqa", "imagen", "veo", "tts", "audio", "robotics", "computer-use")
    for item in items:
        methods = item.get("supportedGenerationMethods") or []
        if "generateContent" not in methods:
            continue
        raw_name = str(item.get("name", ""))
        mid = raw_name.replace("models/", "").strip()
        low = mid.lower()
        if not mid or "gemini" not in low or any(s in low for s in skip):
            continue
        models.append(mid)

    models = sorted(set(models), key=lambda m: (_rank_model(m, PREFERRED_GEMINI_KEYWORDS), m))
    if not models:
        models = list(FALLBACK_GEMINI_MODELS)

    with _CACHE_LOCK:
        _MODELS_CACHE["gemini"] = {"ts": now, "text": models, "vision": models}
    return list(models), list(models)


def _discover_groq_models(api_key: str = "", force_refresh: bool = False) -> tuple[list[str], list[str]]:
    now = time.time()
    with _CACHE_LOCK:
        cache = _MODELS_CACHE["groq"]
        if not force_refresh and cache["text"] and (now - cache["ts"] < _CACHE_TTL_SECONDS):
            return list(cache["text"]), list(cache["vision"])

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

    with _CACHE_LOCK:
        _MODELS_CACHE["groq"] = {"ts": now, "text": text_models, "vision": vision_models}
    return list(text_models), list(vision_models)


def _discover_openrouter_models(force_refresh: bool = False) -> tuple[list[str], list[str]]:
    now = time.time()
    with _CACHE_LOCK:
        cache = _MODELS_CACHE["openrouter"]
        if not force_refresh and cache["text"] and (now - cache["ts"] < _CACHE_TTL_SECONDS):
            return list(cache["text"]), list(cache["vision"])

    fallback_text = [
        "qwen/qwen3-next-80b-a3b-instruct:free",
        "qwen/qwen2.5-72b-instruct:free",
        "google/gemini-2.0-flash-exp:free",
        "meta-llama/llama-3.3-70b-instruct:free",
    ]
    fallback_vision = [
        "qwen/qwen2.5-vl-72b-instruct:free",
        "google/gemma-3-27b-it:free",
        "meta-llama/llama-3.2-11b-vision-instruct:free",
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

    with _CACHE_LOCK:
        _MODELS_CACHE["openrouter"] = {"ts": now, "text": text_models, "vision": vision_models}
    return list(text_models), list(vision_models)


def discover_free_models(
    provider: str = "gemini",
    api_key: str = "",
    force_refresh: bool = False,
) -> tuple[list[str], list[str]]:
    """Discover live text and vision models for the specified provider."""
    if provider == "gemini":
        return _discover_gemini_models(api_key=api_key, force_refresh=force_refresh)
    if provider == "groq":
        return _discover_groq_models(api_key=api_key, force_refresh=force_refresh)
    return _discover_openrouter_models(force_refresh=force_refresh)


def list_all_selectable_models(provider_keys: dict[str, str]) -> list[tuple[str, str]]:
    """Return [(value, display_label), ...] across ALL connected providers."""
    options: list[tuple[str, str]] = [("auto", "Auto (Smart Switch · Best per task)")]
    seen: set[str] = set()

    for prov in ("gemini", "groq", "openrouter"):
        if prov not in provider_keys:
            continue
        t_mods, _ = discover_free_models(provider=prov, api_key=provider_keys[prov])
        label_prefix = "Gemini" if prov == "gemini" else ("Groq" if prov == "groq" else "OpenRouter")
        for mid in t_mods[:10]:
            val = f"{prov}:{mid}"
            if val not in seen:
                seen.add(val)
                options.append((val, f"{label_prefix} · {mid}"))

    return options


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
    """Multi-provider client honoring exact model selection OR smart auto-switching."""

    def __init__(
        self,
        api_key: str = "",
        preferred_model: str = "auto",
        provider: str = "",
        extra_keys: Optional[dict[str, str]] = None,
    ) -> None:
        self.preferred_model = (preferred_model or "auto").strip()
        self.provider_keys: dict[str, str] = {}

        if extra_keys:
            for p, k in extra_keys.items():
                if k:
                    self.provider_keys[p] = k

        if api_key:
            prov = provider or _infer_provider(api_key, "groq")
            self.provider_keys.setdefault(prov, api_key)

        self.provider = provider or next(iter(self.provider_keys.keys()), "gemini")

    def _execution_plan(
        self, need_vision: bool = False, task_hint: str = "general"
    ) -> list[tuple[str, str, str]]:
        """Build ordered list of (provider, api_key, model_id) attempts."""
        plan: list[tuple[str, str, str]] = []
        seen: set[tuple[str, str]] = set()

        def _add(prov: str, mid: str) -> None:
            if prov in self.provider_keys and (prov, mid) not in seen:
                seen.add((prov, mid))
                plan.append((prov, self.provider_keys[prov], mid))

        # 1. If user explicitly chose a specific "provider:model_id", put it FIRST!
        if self.preferred_model and not self.preferred_model.lower().startswith("auto"):
            if ":" in self.preferred_model:
                sel_prov, sel_mid = self.preferred_model.split(":", 1)
                if sel_prov in self.provider_keys:
                    if need_vision:
                        _, v_mods = discover_free_models(sel_prov, self.provider_keys[sel_prov])
                        if sel_mid in v_mods or sel_prov == "gemini" or "vision" in sel_mid or "-vl" in sel_mid or "llama-4" in sel_mid:
                            _add(sel_prov, sel_mid)
                    else:
                        _add(sel_prov, sel_mid)

        # 2. Smart auto-routing by task need across all connected providers
        if need_vision:
            prov_order = [p for p in ("gemini", "groq", "openrouter") if p in self.provider_keys]
        elif task_hint in ("diagram", "explanation", "analogy"):
            prov_order = [p for p in ("groq", "gemini", "openrouter") if p in self.provider_keys]
        else:
            prov_order = [p for p in ("gemini", "groq", "openrouter") if p in self.provider_keys]

        for prov in prov_order:
            t_mods, v_mods = discover_free_models(prov, self.provider_keys[prov])
            pool = v_mods if need_vision else t_mods
            for mid in pool[:3]:
                _add(prov, mid)

        return plan[:8]

    def call_json(
        self,
        system_prompt: str,
        user_text: str,
        image_b64: Optional[str] = None,
        image_mime: str = "image/jpeg",
        temperature: float = 0.25,
        task_hint: str = "general",
    ) -> tuple[dict[str, Any], str]:
        """Try ordered (provider, model) candidates until valid JSON is returned."""
        need_vision = bool(image_b64)
        plan = self._execution_plan(need_vision=need_vision, task_hint=task_hint)
        if not plan:
            raise RuntimeError("No API keys configured in Secrets.")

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
            "All tried models failed across connected providers. Details:\n- " + "\n- ".join(errors)
        )
