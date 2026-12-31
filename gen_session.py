"""Generate a Telethon StringSession for golam-userbot.

Run locally or in Google Colab (never share the output):
  pip install telethon
  python gen_session.py
It asks for API_ID, API_HASH, phone number, then the Telegram login
code (and 2FA password if set). Copy the printed SESSION string into
Render -> golam-userbot -> Environment -> SESSION, then Save/redeploy.
Treat SESSION like a password: anyone with it can use your account.
"""
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

api_id = int(input('API_ID: ').strip())
api_hash = input('API_HASH: ').strip()
with TelegramClient(StringSession(), api_id, api_hash) as client:
    print('\nSESSION (copy this into Render SESSION env var):')
    print(client.session.save())
