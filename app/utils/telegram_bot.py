# =========================================================
# TRAVELSENSE - BOT NOTIFIKASI TELEGRAM (KHUSUS ADMIN)
# ---------------------------------------------------------
# Bot ini SATU ARAH: hanya mengirim pesan ke admin,
# tidak membaca/membalas pesan.
#
# Butuh 2 isian di file .env:
#   TELEGRAM_BOT_TOKEN=123456:ABC...   (dari @BotFather)
#   TELEGRAM_ADMIN_CHAT_ID=123456789   (dari get_chat_id.py)
#
# Kalau salah satunya kosong, notifikasi dilewati saja dan
# website tetap berjalan normal.
# =========================================================

import os
import threading
from datetime import datetime, timedelta, timezone
from html import escape

import requests


# ---------------------------------------------------------
# BACA .env (supaya script terpisah seperti daily_report.py
# juga bisa membaca token tanpa lewat app.py)
# ---------------------------------------------------------
APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../app
PROJECT_DIR = os.path.dirname(APP_DIR)

try:
    from dotenv import load_dotenv

    load_dotenv(os.path.join(PROJECT_DIR, ".env"))
    load_dotenv(os.path.join(APP_DIR, ".env"))

except ImportError:
    pass


API_URL = "https://api.telegram.org/bot{token}/sendMessage"
TIMEOUT_SECONDS = 10


# =========================================================
# FUNGSI DASAR
# =========================================================

def get_config():
    """Ambil token & chat ID dari environment (.env)."""

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_ADMIN_CHAT_ID", "").strip()

    return token, chat_id


def is_enabled():
    token, chat_id = get_config()
    return bool(token and chat_id)


def send_message(text):
    """
    Kirim pesan ke admin dan TUNGGU hasilnya.
    Mengembalikan True kalau berhasil, False kalau gagal.
    Dipakai oleh script (daily_report.py) dan tes.
    """

    token, chat_id = get_config()

    if not token or not chat_id:
        print("[Telegram] Token/chat ID belum diisi di .env, pesan dilewati.")
        return False

    try:
        response = requests.post(
            API_URL.format(token=token),
            data={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=TIMEOUT_SECONDS,
        )

        result = response.json()

        if not result.get("ok"):
            print("[Telegram] Gagal kirim:", result.get("description"))
            return False

        return True

    except requests.RequestException as e:
        print("[Telegram] Tidak bisa terhubung ke Telegram:", e)
        return False

    except ValueError:
        print("[Telegram] Balasan Telegram tidak valid.")
        return False


def send_in_background(text):
    """
    Kirim pesan TANPA menunggu (pakai thread).
    Dipakai di website supaya halaman tidak jadi lambat
    dan tidak error walaupun internet/Telegram bermasalah.
    """

    if not is_enabled():
        return

    # Di hosting seperti PythonAnywhere, thread di web app bisa tidak jalan.
    # Isi TELEGRAM_SYNC=1 di .env supaya pesan dikirim langsung (tanpa thread).
    if os.environ.get("TELEGRAM_SYNC", "0").strip() == "1":
        send_message(text)
        return

    threading.Thread(target=send_message, args=(text,), daemon=True).start()


# =========================================================
# HELPER FORMAT PESAN
# =========================================================

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


WIB = timezone(timedelta(hours=7))


def now_wib():
    """Jam WIB, walaupun server hosting memakai jam UTC."""
    return datetime.now(WIB)


def tanggal_indonesia(waktu=None, dengan_hari=False, dengan_jam=False):
    """Contoh: 'Minggu, 29 November 2026' atau '29 November 2026, 14:57'."""

    waktu = waktu or now_wib()
    teks = f"{waktu.day} {BULAN[waktu.month - 1]} {waktu.year}"

    if dengan_hari:
        teks = f"{HARI[waktu.weekday()]}, {teks}"

    if dengan_jam:
        teks += waktu.strftime(", %H:%M")

    return teks


def now_text():
    return tanggal_indonesia(dengan_jam=True)


def stars(rating):
    try:
        rating = max(0, min(5, int(rating)))
    except (TypeError, ValueError):
        rating = 0

    return "⭐" * rating + "☆" * (5 - rating)


def shorten(text, limit=200):
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


# =========================================================
# NOTIFIKASI UNTUK ADMIN
# =========================================================

def notify_new_user(username, email):

    text = (
        "👤 <b>User Baru Mendaftar</b>\n"
        "━━━━━━━━━━━━━━━\n"
        f"Username: <b>{escape(username)}</b>\n"
        f"Email: {escape(email)}\n"
        f"Waktu: {now_text()}\n"
        "━━━━━━━━━━━━━━━\n"
        "<i>TravelSense Admin Bot</i>"
    )

    send_in_background(text)


def notify_admin_login(username):
    """Notifikasi hanya untuk login ADMIN (login user biasa tidak dikirim)."""

    text = (
        "🛡️ <b>Admin Login</b>\n"
        "━━━━━━━━━━━━━━━\n"
        f"Username: <b>{escape(username)}</b>\n"
        f"Waktu: {now_text()}\n"
        "━━━━━━━━━━━━━━━\n"
        "<i>Kalau ini bukan kamu, segera ganti password admin.</i>"
    )

    send_in_background(text)


def notify_new_review(username, destination, rating, review_text):

    text = (
        "💬 <b>Ulasan Baru Masuk</b>\n"
        "━━━━━━━━━━━━━━━\n"
        f"📍 <b>{escape(destination)}</b>\n"
        f"👤 {escape(username)}\n"
        f"{stars(rating)} ({rating}/5)\n\n"
        f"“{escape(shorten(review_text))}”\n"
        "━━━━━━━━━━━━━━━\n"
        f"🕒 {now_text()}"
    )

    # Rating rendah diberi penanda supaya admin cepat menindaklanjuti
    try:
        if int(rating) <= 2:
            text = "⚠️ <b>Rating rendah, perlu dicek</b>\n" + text
    except (TypeError, ValueError):
        pass

    send_in_background(text)


DESTINATION_ACTIONS = {
    "add": ("🟢", "Destinasi Ditambahkan"),
    "edit": ("🟡", "Destinasi Diperbarui"),
    "delete": ("🔴", "Destinasi Dihapus"),
}


def notify_destination_change(action, destination_name, region, admin_name):

    icon, title = DESTINATION_ACTIONS.get(action, ("🛠️", "Data Destinasi Berubah"))

    text = (
        f"{icon} <b>{title}</b>\n"
        "━━━━━━━━━━━━━━━\n"
        f"📍 <b>{escape(destination_name)}</b>\n"
        f"🗺️ {escape(region or '-')}\n"
        f"🛠️ Oleh: {escape(admin_name or 'admin')}\n"
        f"🕒 {now_text()}"
    )

    send_in_background(text)


def notify_review_deleted(destination, review_owner, deleted_by):

    text = (
        "🗑️ <b>Ulasan Dihapus</b>\n"
        "━━━━━━━━━━━━━━━\n"
        f"📍 {escape(destination or '-')}\n"
        f"👤 Penulis: {escape(review_owner or '-')}\n"
        f"🛠️ Dihapus oleh: {escape(deleted_by or '-')}\n"
        f"🕒 {now_text()}"
    )

    send_in_background(text)