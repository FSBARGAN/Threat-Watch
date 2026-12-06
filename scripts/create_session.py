"""One-time helper: log in to Telegram and print a session string.

Run it locally, then store the printed value as TELEGRAM_SESSION in your
.env file or as a GitHub Actions secret. Treat it like a password: anyone
with it can act as your Telegram account.
"""

import os

from telethon.sessions import StringSession
from telethon.sync import TelegramClient

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

api_id = int(os.environ["TELEGRAM_API_ID"])
api_hash = os.environ["TELEGRAM_API_HASH"]

with TelegramClient(StringSession(), api_id, api_hash) as client:
    print("\nTELEGRAM_SESSION value (keep it secret):\n")
    print(client.session.save())
