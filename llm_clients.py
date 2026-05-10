from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests

from .config import ProviderConfig, DEFAULT_PROVIDER_CONFIGS


@dataclass
class LLMResponse:
    text: str
    raw: dict[str, Any] | None = None


class BaseClient:
    def chat(self, messages: list[dict[str, str]], **kwargs) -> LLMResponse:
        raise NotImplementedError


class DeepSeekClient(BaseClient):
    def __init__(self, api_key: str, api_base: str = "https://api.deepseek.com"):
        self.api_key = api_key
        self.api_base = api_base.rstrip("/")

    def chat(self, messages: list[dict[str, str]], model: str = "deepseek-chat", temperature: float = 0.3, max_tokens: int = 2048, timeout: int = 120, **kwargs) -> LLMResponse:
        url = f"{self.api_base}/chat/completions"
        payload = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        r = requests.post(url, json=payload, headers=headers, timeout=timeout)
        r.raise_for_status()
        data = r.json()
        text = data["choices"][0]["message"]["content"]
        return LLMResponse(text=text, raw=data)


class SiliconFlowClient(BaseClient):
    def __init__(self, api_key: str, api_base: str = "https://api.siliconflow.cn/v1"):
        self.api_key = api_key
        self.api_base = api_base.rstrip("/")

    def chat(self, messages: list[dict[str, str]], model: str = "Qwen/Qwen2.5-7B-Instruct", temperature: float = 0.3, max_tokens: int = 2048, timeout: int = 120, **kwargs) -> LLMResponse:
        url = f"{self.api_base}/chat/completions"
        payload = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        r = requests.post(url, json=payload, headers=headers, timeout=timeout)
        try:
            data = r.json()
        except Exception:
            data = {"text": r.text}
        if not r.ok:
            detail = data.get("message") or data.get("error") or data.get("text") or r.text
            raise RuntimeError(f"SiliconFlow 调用失败: HTTP {r.status_code} - {detail}")
        text = data["choices"][0]["message"]["content"]
        return LLMResponse(text=text, raw=data)


class ClaudeClient(BaseClient):
    def __init__(self, api_key: str, api_base: str = "https://code.anyxml.com"):
        self.api_key = api_key
        self.api_base = api_base.rstrip("/")

    def chat(self, messages: list[dict[str, str]], model: str = "claude-sonnet-4-6", temperature: float = 0.3, max_tokens: int = 4096, timeout: int = 120, **kwargs) -> LLMResponse:
        url = f"{self.api_base}/v1/messages"
        system = ""
        user_messages = []
        for m in messages:
            if m.get("role") == "system":
                system += m.get("content", "") + "\n"
            else:
                user_messages.append(m)
        payload = {"model": model, "max_tokens": max_tokens, "temperature": temperature, "system": system.strip(), "messages": user_messages}
        headers = {"x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
        r = requests.post(url, json=payload, headers=headers, timeout=timeout)
        try:
            data = r.json()
        except Exception:
            data = {"text": r.text}
        if not r.ok:
            detail = data.get("message") or data.get("error") or data.get("text") or r.text
            raise RuntimeError(f"Claude 调用失败: HTTP {r.status_code} - {detail}")
        text = "".join(block.get("text", "") for block in data.get("content", []))
        return LLMResponse(text=text, raw=data)


def make_client(provider: str, api_key: str, api_base: str = "") -> BaseClient:
    provider = provider.lower().strip()
    if provider == "deepseek":
        return DeepSeekClient(api_key=api_key or DEFAULT_PROVIDER_CONFIGS["deepseek"]["api_key"], api_base=api_base or DEFAULT_PROVIDER_CONFIGS["deepseek"]["api_base"])
    if provider in {"siliconflow", "硅基流动"}:
        cfg = DEFAULT_PROVIDER_CONFIGS["siliconflow"]
        return SiliconFlowClient(api_key=api_key or cfg["api_key"], api_base=api_base or cfg["api_base"])
    if provider == "claude":
        cfg = DEFAULT_PROVIDER_CONFIGS["claude"]
        return ClaudeClient(api_key=api_key or cfg["api_key"], api_base=api_base or cfg["api_base"])
    raise ValueError(f"不支持的 provider: {provider}")


def make_default_clients() -> dict[str, BaseClient]:
    return {
        name: make_client(name, cfg["api_key"], cfg["api_base"])
        for name, cfg in DEFAULT_PROVIDER_CONFIGS.items()
    }


def get_default_model_name(provider: str) -> str:
    provider = provider.lower().strip()
    return DEFAULT_PROVIDER_CONFIGS.get(provider, {}).get("model_name", "")
