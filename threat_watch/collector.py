"""Collect recent posts from monitored Telegram channels and save them as tagged JSON."""

import asyncio
import json
import logging
from pathlib import Path

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.types import MessageEntityUrl

from .classify import classify_attack, extract_locations, match_keywords
from .config import Settings, load_settings

log = logging.getLogger("threat_watch")


def load_json(path: Path, default):
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            return json.load(fh)
    return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=4)


def to_record(message, keywords: list[str]) -> dict:
    text = message.message or ""
    urls = [
        text[e.offset : e.offset + e.length]
        for e in (message.entities or [])
        if isinstance(e, MessageEntityUrl)
    ]
    return {
        "Message ID": message.id,
        "discovered": message.date.strftime("%Y-%m-%d"),
        "post_title": text or "No Text Content",
        "Attack Type": classify_attack(text),
        "Location": extract_locations(text),
        "URLs": urls,
        "Matched Keywords": match_keywords(text, keywords),
    }


async def collect(settings: Settings) -> dict[str, list[dict]]:
    posts: dict[str, list[dict]] = load_json(settings.output_file, {})
    failed: list[str] = load_json(settings.failed_channels_file, [])

    async with TelegramClient(
        StringSession(settings.session), settings.api_id, settings.api_hash
    ) as client:
        for url in settings.channels:
            try:
                channel = await client.get_entity(url)
            except Exception as exc:  # channel renamed, removed, or private
                log.warning("Could not open %s: %s", url, exc)
                if url not in failed:
                    failed.append(url)
                continue

            existing = {p["Message ID"] for p in posts.get(channel.title, [])}
            messages = await client.get_messages(channel, limit=settings.message_limit)
            new = [to_record(m, settings.keywords) for m in messages if m.id not in existing]

            posts.setdefault(channel.title, []).extend(new)
            log.info("%s: %d new posts", channel.title, len(new))

    save_json(settings.output_file, posts)
    save_json(settings.failed_channels_file, failed)
    return posts


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    asyncio.run(collect(load_settings()))


if __name__ == "__main__":
    main()
