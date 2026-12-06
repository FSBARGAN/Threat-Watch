"""Runtime settings, read from environment variables (and an optional .env file)."""

import json
import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # python-dotenv is optional; plain env vars still work
    pass


class ConfigError(RuntimeError):
    """Raised when a required setting is missing or invalid."""


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigError(f"Missing required environment variable: {name}")
    return value


def _load_json_list(path: Path) -> list[str]:
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, list):
        raise ConfigError(f"{path} must contain a JSON list of strings")
    return [str(item).strip() for item in data if str(item).strip()]


@dataclass(frozen=True)
class Settings:
    api_id: int
    api_hash: str
    session: str
    channels: list[str]
    keywords: list[str]
    output_file: Path
    failed_channels_file: Path
    message_limit: int


def load_settings() -> Settings:
    """Build settings from the environment. Secrets never live in the code."""
    api_id_raw = _required("TELEGRAM_API_ID")
    try:
        api_id = int(api_id_raw)
    except ValueError as exc:
        raise ConfigError("TELEGRAM_API_ID must be a number") from exc

    channels = _load_json_list(Path(os.getenv("CHANNELS_FILE", "config/channels.json")))

    # Keywords can come from a JSON string (handy for CI secrets) or from a file.
    keywords_json = os.getenv("KEYWORDS_JSON", "").strip()
    if keywords_json:
        keywords = [str(k).strip() for k in json.loads(keywords_json) if str(k).strip()]
    else:
        keywords_file = Path(os.getenv("KEYWORDS_FILE", "config/keywords.json"))
        if not keywords_file.exists():
            keywords_file = Path("config/keywords.example.json")
        keywords = _load_json_list(keywords_file)

    return Settings(
        api_id=api_id,
        api_hash=_required("TELEGRAM_API_HASH"),
        session=_required("TELEGRAM_SESSION"),
        channels=channels,
        keywords=keywords,
        output_file=Path(os.getenv("OUTPUT_FILE", "data/posts.json")),
        failed_channels_file=Path(os.getenv("FAILED_CHANNELS_FILE", "data/failed_channels.json")),
        message_limit=int(os.getenv("MESSAGE_LIMIT", "100")),
    )
