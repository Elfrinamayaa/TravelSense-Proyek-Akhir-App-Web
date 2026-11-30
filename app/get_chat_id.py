# =========================================================
# CARI CHAT ID ADMIN UNTUK BOT TELEGRAM
# ---------------------------------------------------------
# Langkah:
#   1. Isi TELEGRAM_BOT_TOKEN di file .env
#   2. Buka bot kamu di Telegram, tekan Start / kirim pesan apa saja
#   3. Jalankan dari folder "app":  python get_chat_id.py
#   4. Salin angka chat ID ke .env -> TELEGRAM_ADMIN_CHAT_ID=...
# =========================================================

import requests

from utils.telegram_bot import get_config


def main():

    token, _ = get_config()

    if not token:
        print("TELEGRAM_BOT_TOKEN belum diisi di .env")
        return

    try:
        result = requests.get(
            f"https://api.telegram.org/bot{token}/getUpdates",
            timeout=10
        ).json()

    except requests.RequestException as e:
        print("Tidak bisa terhubung ke Telegram:", e)
        return

    if not result.get("ok"):
        print("Token salah atau bot tidak aktif:", result.get("description"))
        return

    chats = {}

    for update in result.get("result", []):

        message = update.get("message") or update.get("channel_post") or {}
        chat = message.get("chat")

        if chat:
            name = chat.get("title") or " ".join(
                filter(None, [chat.get("first_name"), chat.get("last_name")])
            ) or chat.get("username", "-")

            chats[chat["id"]] = (name, chat.get("type"))

    if not chats:
        print("Belum ada pesan masuk ke bot.")
        print("Buka bot kamu di Telegram, kirim pesan apa saja, lalu jalankan script ini lagi.")
        return

    print("Chat yang ditemukan:\n")

    for chat_id, (name, chat_type) in chats.items():
        print(f"  {chat_id}   ->  {name} ({chat_type})")

    print("\nSalin chat ID kamu ke file .env:")
    print(f"  TELEGRAM_ADMIN_CHAT_ID={next(iter(chats))}")


if __name__ == "__main__":
    main()