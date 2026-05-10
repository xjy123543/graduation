from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
import json
import os


APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
DATA_DIR = APP_DIR / "data"
KNOWLEDGE_DIR = APP_DIR / "knowledge"
EXPORT_DIR = APP_DIR / "exports"
PROMPT_DIR = APP_DIR / "prompts"
SETTINGS_FILE = APP_DIR / "user_settings.json"


DEFAULT_PROVIDER_CONFIGS = {
    "deepseek": {
        "api_key": os.getenv("DEEPSEEK_API_KEY", "sk-60c83dc1c51e48fa9432cfb376bd4d50"),
        "api_base": "https://api.deepseek.com",
        "model_name": "deepseek-chat",
    },
    "siliconflow": {
        "api_key": os.getenv("SILICONFLOW_API_KEY", "sk-fxejhxybubifpxthtfoknabvodjoducpehzkdnhtnrqtpzqp"),
        "api_base": "https://api.siliconflow.cn/v1",
        "model_name": "Pro/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
    },
    "claude": {
        "api_key": os.getenv("CLAUDE_API_KEY", "sk-hB4n9hgIdpkQd5slz3IeSYEHm9y9dsP8OFDY24Fy0XTqzCWw"),
        "api_base": "https://code.anyxml.com",
        "model_name": "claude-sonnet-4-6",
    },
}


@dataclass
class ProviderConfig:
    api_key: str = ""
    api_base: str = ""
    model_name: str = ""


@dataclass
class AppSettings:
    provider: str = "claude"
    model_name: str = "claude-sonnet-4-6"
    api_key: str = field(default_factory=lambda: DEFAULT_PROVIDER_CONFIGS["claude"]["api_key"])
    api_base: str = field(default_factory=lambda: DEFAULT_PROVIDER_CONFIGS["claude"]["api_base"])
    temperature: float = 0.3
    max_tokens: int = 2048
    timeout: int = 120
    multi_model_enabled: bool = False
    multi_model_list: list[str] = field(default_factory=lambda: ["deepseek", "siliconflow", "claude"])
    provider_configs: dict[str, ProviderConfig] = field(default_factory=lambda: {
        name: ProviderConfig(**cfg) for name, cfg in DEFAULT_PROVIDER_CONFIGS.items()
    })
    data_files: list[str] = field(default_factory=list)

    @classmethod
    def load(cls) -> "AppSettings":
        if SETTINGS_FILE.exists():
            try:
                data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                pconfigs = data.get("provider_configs", {})
                if isinstance(pconfigs, dict):
                    data["provider_configs"] = {
                        k: ProviderConfig(**v) if isinstance(v, dict) else v for k, v in pconfigs.items()
                    }
                obj = cls(**data)
            except Exception:
                obj = cls()
        else:
            obj = cls()

        for name, cfg in DEFAULT_PROVIDER_CONFIGS.items():
            if name not in obj.provider_configs:
                obj.provider_configs[name] = ProviderConfig(**cfg)
            else:
                current = obj.provider_configs[name]
                if not current.api_key:
                    current.api_key = cfg["api_key"]
                if not current.api_base:
                    current.api_base = cfg["api_base"]
                if not current.model_name:
                    current.model_name = cfg["model_name"]

        # 强制修正容易出错的默认模型名，避免硅基流动落到错误模型或空模型
        if "siliconflow" in obj.provider_configs:
            obj.provider_configs["siliconflow"].model_name = DEFAULT_PROVIDER_CONFIGS["siliconflow"]["model_name"]
        if "deepseek" in obj.provider_configs and not obj.provider_configs["deepseek"].model_name:
            obj.provider_configs["deepseek"].model_name = DEFAULT_PROVIDER_CONFIGS["deepseek"]["model_name"]

        if not obj.api_key and obj.provider in obj.provider_configs:
            obj.api_key = obj.provider_configs[obj.provider].api_key
        if not obj.api_base and obj.provider in obj.provider_configs:
            obj.api_base = obj.provider_configs[obj.provider].api_base
        if not obj.model_name and obj.provider in obj.provider_configs:
            obj.model_name = obj.provider_configs[obj.provider].model_name
        if not obj.provider:
            obj.provider = os.getenv("APP_PROVIDER", "claude")
        return obj

    def save(self) -> None:
        data = asdict(self)
        data["provider_configs"] = {k: asdict(v) for k, v in self.provider_configs.items()}
        SETTINGS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def get_provider_config(self, provider: str | None = None) -> ProviderConfig:
        key = (provider or self.provider).strip().lower()
        if key in self.provider_configs:
            return self.provider_configs[key]
        return ProviderConfig(api_key=self.api_key, api_base=self.api_base, model_name=self.model_name)

    def set_provider_config(self, provider: str, api_key: str = "", api_base: str = "", model_name: str = "") -> None:
        key = provider.strip().lower()
        self.provider_configs[key] = ProviderConfig(
            api_key=api_key or self.provider_configs.get(key, ProviderConfig()).api_key,
            api_base=api_base or self.provider_configs.get(key, ProviderConfig()).api_base,
            model_name=model_name or self.provider_configs.get(key, ProviderConfig()).model_name,
        )


def ensure_dirs() -> None:
    for p in (DATA_DIR, KNOWLEDGE_DIR, EXPORT_DIR, PROMPT_DIR):
        p.mkdir(parents=True, exist_ok=True)


def default_knowledge_paths() -> list[Path]:
    return [
        KNOWLEDGE_DIR / "knowledge_base.md",
        KNOWLEDGE_DIR / "thesis_index_kb.md",
        KNOWLEDGE_DIR / "results_index_kb.md",
    ]


def env_or_default(key: str, default: str = "") -> str:
    return os.getenv(key, default)
