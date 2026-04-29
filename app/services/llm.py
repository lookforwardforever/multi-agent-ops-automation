from __future__ import annotations

import json
import urllib.request
from typing import Any

from app.core.config import settings


class LLMService:
    """Optional OpenAI-compatible chat completion helper.

    The system is designed to run without LLM credentials. When OPS_USE_LLM=false
    or OPENAI_API_KEY is missing, callers should use deterministic fallbacks.
    """

    def enabled(self) -> bool:
        return bool(settings.use_llm and settings.openai_api_key)

    def generate_text(self, system: str, user: str, temperature: float = 0.2) -> str:
        if not self.enabled():
            return ""
        payload = {
            "model": settings.llm_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.openai_api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]

    def generate_json(self, system: str, user: str) -> dict[str, Any]:
        text = self.generate_text(system, user + "\n请只返回 JSON。", temperature=0.1)
        if not text:
            return {}
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return {}
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return {}


llm_service = LLMService()
