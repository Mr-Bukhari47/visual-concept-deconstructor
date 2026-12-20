"""Multi-provider free LLM client supporting Google Gemini (native REST), Groq, and OpenRouter.

Fixes:
- Calls Google Gemini's native `v1beta/models/{model}:generateContent` endpoint directly with
  `responseMimeType: "application/json"` (eliminates OpenAI-compat 404s and image-gen model noise).
- Passes `response_format={"type": "json_object"}` on Groq (with automatic fallback if a model
  rejects it) and increases `max_tokens` to 4096 so reasoning models never truncate mid-JSON.
- Repairs common LLM JSON quirks (trailing commas, <think> blocks, markdown fences).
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
GEMINI_MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

PREFERRED_GROQ_TEXT_KEYWORDS = [
    "llama-3.3-70b",
    "qwen/",
    "qwen",
    "llama-4",
    "llama-3.1-8b",
    "gpt-oss-120b",
]

PREFERRED_GROQ_VISION_KEYWORDS = [
    "llama-4-scout",
    "llama-4-maverick",
    "llama-4",
    "vision",
    "vl",
]

PREFERRED_GEMINI_KEYWORDS = [
    "gemini-4",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3-flash",
    "gemini-flash-latest",
    "gemini-3",
    "gemini-pro-latest",
]

FALLBACK_GEMINI_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3-flash-preview",
    "gemini-flash-latest",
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
    skip = (
        "embedding", "aqa", "imagen", "veo", "tts", "audio",
        "robotics", "computer-use", "-image", "native-audio", "live",
        "gemini-1.", "gemini-2.0", "gemini-2.5",
    )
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

    def _gemini_sort_key(m: str) -> tuple[int, float, int, str]:
        rank = _rank_model(m, PREFERRED_GEMINI_KEYWORDS)
        ver_match = re.search(r"gemini-(\d+(?:\.\d+)?)", m.lower())
        ver = float(ver_match.group(1)) if ver_match else 0.0
        is_flash = 0 if "flash" in m.lower() else 1
        return (rank, -ver, is_flash, m)

    models = sorted(set(models), key=_gemini_sort_key)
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
        "llama-3.3-70b-versatile",
        "qwen/qwen3-32b",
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
    if provider == "gemini":
        return _discover_gemini_models(api_key=api_key, force_refresh=force_refresh)
    if provider == "groq":
        return _discover_groq_models(api_key=api_key, force_refresh=force_refresh)
    return _discover_openrouter_models(force_refresh=force_refresh)


def list_all_selectable_models(provider_keys: dict[str, str]) -> list[tuple[str, str]]:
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
    """Extract and lightly repair a JSON object from LLM output."""
    text = (raw_text or "").strip()
    text = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if fence:
        text = fence.group(1).strip()

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        text = text[start : end + 1]

    for candidate in (
        text,
        re.sub(r",\s*([}\]])", r"\1", text),  # remove trailing commas
    ):
        try:
            parsed = json.loads(candidate, strict=False)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

    raise ValueError("Model response did not contain a valid JSON object.")


def _call_gemini_native(
    api_key: str,
    model_id: str,
    system_prompt: str,
    user_text: str,
    image_b64: Optional[str] = None,
    image_mime: str = "image/jpeg",
    temperature: float = 0.25,
) -> dict[str, Any]:
    """Call Google Gemini native generateContent REST API with JSON mime type."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent"
    parts: list[dict[str, Any]] = [{"text": user_text}]
    if image_b64:
        parts.append({"inlineData": {"mimeType": image_mime, "data": image_b64}})

    payload: dict[str, Any] = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": 4096,
            "responseMimeType": "application/json",
        },
    }
    resp = httpx.post(url, params={"key": api_key}, json=payload, timeout=45.0)
    if resp.status_code >= 400:
        raise RuntimeError(f"Error code: {resp.status_code} - {resp.text[:160]}")
    body = resp.json()
    candidates = body.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini returned no candidates.")
    text_parts = [
        p.get("text", "")
        for p in (candidates[0].get("content", {}).get("parts") or [])
        if p.get("text")
    ]
    return extract_json_object("\n".join(text_parts))


def _call_openai_compat(
    provider: str,
    api_key: str,
    model_id: str,
    system_prompt: str,
    user_text: str,
    image_b64: Optional[str] = None,
    image_mime: str = "image/jpeg",
    temperature: float = 0.25,
) -> dict[str, Any]:
    base_url = GROQ_BASE_URL if provider == "groq" else OPENROUTER_BASE_URL
    headers = {}
    if provider == "openrouter":
        headers = {
            "HTTP-Referer": "https://visual-concept-deconstructor.streamlit.app",
            "X-Title": "Visual Concept Deconstructor",
        }
    client = OpenAI(base_url=base_url, api_key=api_key, default_headers=headers or None, timeout=45.0)

    if image_b64:
        user_content: Any = [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": f"data:{image_mime};base64,{image_b64}"}},
        ]
    else:
        user_content = user_text

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    # Try with response_format json_object first for cleaner JSON on Groq
    try:
        resp = client.chat.completions.create(
            model=model_id,
            messages=messages,
            temperature=temperature,
            max_tokens=4096,
            response_format={"type": "json_object"},
        )
    except Exception:
        resp = client.chat.completions.create(
            model=model_id,
            messages=messages,
            temperature=temperature,
            max_tokens=4096,
        )

    content = (resp.choices[0].message.content or "").strip()
    return extract_json_object(content)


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
        plan: list[tuple[str, str, str]] = []
        seen: set[tuple[str, str]] = set()

        def _add(prov: str, mid: str) -> None:
            if prov in self.provider_keys and (prov, mid) not in seen:
                seen.add((prov, mid))
                plan.append((prov, self.provider_keys[prov], mid))

        # 1. Put user's explicit selected model FIRST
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

        # 2. Smart auto-routing across all connected providers
        if need_vision:
            prov_order = [p for p in ("gemini", "groq", "openrouter") if p in self.provider_keys]
        elif task_hint in ("diagram", "explanation", "analogy"):
            prov_order = [p for p in ("groq", "gemini", "openrouter") if p in self.provider_keys]
        else:
            prov_order = [p for p in ("gemini", "groq", "openrouter") if p in self.provider_keys]

        for prov in prov_order:
            t_mods, v_mods = discover_free_models(prov, self.provider_keys[prov])
            pool = v_mods if need_vision else t_mods
            for mid in pool[:6]:
                _add(prov, mid)

        return plan[:12]

    def call_json(
        self,
        system_prompt: str,
        user_text: str,
        image_b64: Optional[str] = None,
        image_mime: str = "image/jpeg",
        temperature: float = 0.25,
        task_hint: str = "general",
    ) -> tuple[dict[str, Any], str]:
        need_vision = bool(image_b64)
        plan = self._execution_plan(need_vision=need_vision, task_hint=task_hint)
        if not plan:
            raise RuntimeError("No API keys configured in Secrets.")

        errors: list[str] = []
        for prov, pkey, model_id in plan:
            try:
                if prov == "gemini":
                    parsed = _call_gemini_native(
                        api_key=pkey,
                        model_id=model_id,
                        system_prompt=system_prompt,
                        user_text=user_text,
                        image_b64=image_b64,
                        image_mime=image_mime,
                        temperature=temperature,
                    )
                else:
                    parsed = _call_openai_compat(
                        provider=prov,
                        api_key=pkey,
                        model_id=model_id,
                        system_prompt=system_prompt,
                        user_text=user_text,
                        image_b64=image_b64,
                        image_mime=image_mime,
                        temperature=temperature,
                    )
                return parsed, f"{prov}:{model_id}"
            except Exception as exc:
                errors.append(f"{prov}/{model_id}: {str(exc)[:150]}")
                continue

        raise RuntimeError(
            "All tried models failed across connected providers. Details:\n- " + "\n- ".join(errors)
        )
