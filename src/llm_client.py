"""OpenRouter free multi-model client with live model discovery (Qwen-first) and automatic fallback."""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any, Optional

import httpx
from openai import OpenAI

from src.config import PREFERRED_TEXT_MODEL_KEYWORDS, PREFERRED_VISION_MODEL_KEYWORDS

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
_MODELS_CACHE: dict[str, Any] = {"ts": 0.0, "text": [], "vision": []}
_CACHE_TTL_SECONDS = 600


def get_api_key(override_key: str = "") -> str:
    """Resolve OpenRouter API key from sidebar override, environment, or Streamlit secrets."""
    if override_key and override_key.strip():
        return override_key.strip()
    env_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        import streamlit as st

        val = st.secrets.get("OPENROUTER_API_KEY", "")
        if val and str(val).strip() and "your-key-here" not in str(val):
            return str(val).strip()
    except Exception:
        pass
    return ""


def _rank_model(model_id: str, keywords: list[str]) -> int:
    mid = model_id.lower()
    for idx, kw in enumerate(keywords):
        if kw in mid:
            return idx
    return len(keywords) + 1


def discover_free_models(force_refresh: bool = False) -> tuple[list[str], list[str]]:
    """Fetch currently active :free text and vision models from OpenRouter, prioritizing Qwen."""
    now = time.time()
    if not force_refresh and _MODELS_CACHE["text"] and (now - _MODELS_CACHE["ts"] < _CACHE_TTL_SECONDS):
        return _MODELS_CACHE["text"], _MODELS_CACHE["vision"]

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
        is_vision = "image" in modalities or "image->" in modality_str or "+image" in modality_str or "-vl" in mid.lower() or "vision" in mid.lower()

        text_models.append(mid)
        if is_vision:
            vision_models.append(mid)

    text_models = sorted(set(text_models), key=lambda m: (_rank_model(m, PREFERRED_TEXT_MODEL_KEYWORDS), m))
    vision_models = sorted(set(vision_models), key=lambda m: (_rank_model(m, PREFERRED_VISION_MODEL_KEYWORDS), m))

    if not text_models:
        text_models = fallback_text
    if not vision_models:
        vision_models = fallback_vision

    _MODELS_CACHE["ts"] = now
    _MODELS_CACHE["text"] = text_models
    _MODELS_CACHE["vision"] = vision_models
    return text_models, vision_models


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Robustly extract a JSON object from LLM output, stripping <think> tags and fences."""
    text = (raw_text or "").strip()
    # Strip reasoning blocks emitted by Qwen3 / DeepSeek models
    text = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    # Strip markdown code fences
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE)
    if fence:
        text = fence.group(1).strip()

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass

    # Fallback: locate first balanced { ... } block
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        candidate = text[start : end + 1]
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed

    raise ValueError("Model response did not contain a valid JSON object.")


class MultiModelClient:
    """Thin OpenAI-compatible client targeting OpenRouter free models with fallback retries."""

    def __init__(self, api_key: str, preferred_model: str = "Auto (Qwen-first free)") -> None:
        self.api_key = api_key
        self.preferred_model = preferred_model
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
        text_models, vision_models = discover_free_models()
        pool = list(vision_models if need_vision else text_models)

        env_override = os.getenv("OPENROUTER_MODELS", "").strip()
        if env_override:
            custom = [m.strip() for m in env_override.split(",") if m.strip()]
            pool = custom + [m for m in pool if m not in custom]

        if self.preferred_model and not self.preferred_model.startswith("Auto"):
            pool = [self.preferred_model] + [m for m in pool if m != self.preferred_model]

        return pool[:5]

    def call_json(
        self,
        system_prompt: str,
        user_text: str,
        image_b64: Optional[str] = None,
        image_mime: str = "image/jpeg",
        temperature: float = 0.25,
    ) -> tuple[dict[str, Any], str]:
        """Try up to 5 free models in priority order until valid JSON is returned."""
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
                resp = self.client.chat.completions.create(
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
                return parsed, model_id
            except Exception as exc:
                errors.append(f"{model_id}: {str(exc)[:140]}")
                continue

        raise RuntimeError(
            "All tried free models failed or were rate-limited. Details:\n- " + "\n- ".join(errors)
        )
