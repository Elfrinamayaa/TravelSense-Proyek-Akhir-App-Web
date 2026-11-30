# =========================================================
# TRAVELSENSE - REKAP HARIAN UNTUK ADMIN (TELEGRAM)
# ---------------------------------------------------------
# Jalankan dari folder "app" (sejajar app.py):
#
#   python daily_report.py                -> kirim rekap hari ini sekarang
#   python daily_report.py --preview      -> tampilkan di terminal saja, tidak dikirim
#   python daily_report.py --jadwal 20:00 -> kirim otomatis setiap hari jam 20:00
#                                            (biarkan terminal tetap terbuka)
#
# Butuh TELEGRAM_BOT_TOKEN dan TELEGRAM_ADMIN_CHAT_ID di .env
# =========================================================

import argparse
import os
import time
from datetime import datetime, timedelta
from html import escape

import pandas as pd

from database.db import get_db_connection
from utils.telegram_bot import send_message, is_enabled, tanggal_indonesia


APP_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(APP_DIR)

DESTINATION_PATH = os.path.join(PROJECT_DIR, "data", "clean", "destinasi_clean.csv")

# SQLite menyimpan CURRENT_TIMESTAMP dalam UTC.
# Indonesia bagian barat (WIB) = UTC+7, jadi waktunya digeser +7 jam
# supaya "hari ini" sesuai jam di Jogja.
TIMEZONE_SHIFT = "+7 hours"


# =========================================================
# AMBIL DATA DARI DATABASE
# =========================================================

def count_rows(conn, query):
    return conn.execute(query).fetchone()[0] or 0


def collect_daily_data():

    conn = get_db_connection()

    today = f"DATE('now', '{TIMEZONE_SHIFT}')"
    created_today = f"DATE(created_at, '{TIMEZONE_SHIFT}') = {today}"

    data = {
        "new_users": count_rows(conn, f"SELECT COUNT(*) FROM users WHERE role = 'user' AND {created_today}"),
        "total_users": count_rows(conn, "SELECT COUNT(*) FROM users WHERE role = 'user'"),
        "new_reviews": count_rows(conn, f"SELECT COUNT(*) FROM reviews WHERE {created_today}"),
        "total_reviews": count_rows(conn, "SELECT COUNT(*) FROM reviews"),
        "low_rating": count_rows(conn, f"SELECT COUNT(*) FROM reviews WHERE rating <= 2 AND {created_today}"),
    }

    avg = conn.execute(f"SELECT AVG(rating) FROM reviews WHERE {created_today}").fetchone()[0]
    data["avg_rating"] = round(avg, 1) if avg else None

    # Destinasi yang paling banyak diulas hari ini (maksimal 3)
    data["top_destinations"] = conn.execute(f"""
        SELECT destination_name, COUNT(*) AS total, ROUND(AVG(rating), 1) AS avg_rating
        FROM reviews
        WHERE {created_today}
        GROUP BY destination_name
        ORDER BY total DESC, avg_rating DESC
        LIMIT 3
    """).fetchall()

    conn.close()

    # Jumlah destinasi dari dataset
    try:
        data["total_destinations"] = len(pd.read_csv(DESTINATION_PATH))
    except Exception:
        data["total_destinations"] = "-"

    return data


# =========================================================
# SUSUN PESAN
# =========================================================

def build_message(data):

    lines = [
        "📊 <b>Rekap Harian TravelSense</b>",
        f"🗓️ {tanggal_indonesia(dengan_hari=True)}",
        "━━━━━━━━━━━━━━━",
        f"👤 User baru: <b>{data['new_users']}</b> (total {data['total_users']})",
        f"💬 Ulasan baru: <b>{data['new_reviews']}</b> (total {data['total_reviews']})",
    ]

    if data["avg_rating"] is not None:
        lines.append(f"⭐ Rata-rata rating: <b>{data['avg_rating']}</b> / 5")

    if data["low_rating"]:
        lines.append(f"⚠️ Rating rendah: <b>{data['low_rating']}</b> ulasan (≤ 2 bintang)")

    lines.append(f"📍 Total destinasi: {data['total_destinations']}")

    if data["top_destinations"]:
        lines += ["", "🏆 <b>Paling banyak diulas hari ini</b>"]

        for number, row in enumerate(data["top_destinations"], start=1):
            lines.append(
                f"{number}. {escape(row['destination_name'])} "
                f"({row['total']} ulasan, ⭐ {row['avg_rating']})"
            )
    else:
        lines += ["", "Belum ada ulasan baru hari ini."]

    lines += ["━━━━━━━━━━━━━━━", "<i>Dikirim otomatis oleh TravelSense Admin Bot</i>"]

    return "\n".join(lines)


# =========================================================
# KIRIM
# =========================================================

def send_report(preview=False):

    message = build_message(collect_daily_data())

    if preview:
        print(message)
        return True

    ok = send_message(message)
    stamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{stamp}] Rekap harian {'terkirim' if ok else 'GAGAL dikirim'}.")

    return ok


def seconds_until(clock_text):
    """Hitung detik sampai jam tertentu (format HH:MM)."""

    target_time = datetime.strptime(clock_text, "%H:%M").time()
    now = datetime.now()
    target = datetime.combine(now.date(), target_time)

    if target <= now:
        target += timedelta(days=1)

    return (target - now).total_seconds(), target


def run_schedule(clock_text):

    print(f"Penjadwal aktif: rekap dikirim setiap hari jam {clock_text}. Tekan Ctrl+C untuk berhenti.")

    while True:
        wait, target = seconds_until(clock_text)
        print(f"Pengiriman berikutnya: {tanggal_indonesia(target, dengan_jam=True)}")

        time.sleep(wait)
        send_report()

        time.sleep(61)   # supaya tidak terkirim dua kali di menit yang sama


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Rekap harian TravelSense ke Telegram admin")
    parser.add_argument("--preview", action="store_true", help="tampilkan pesan tanpa mengirim")
    parser.add_argument("--jadwal", metavar="HH:MM", help="kirim otomatis setiap hari di jam ini")
    args = parser.parse_args()

    if not args.preview and not is_enabled():
        print("TELEGRAM_BOT_TOKEN / TELEGRAM_ADMIN_CHAT_ID belum diisi di .env")
        print("Coba dulu: python daily_report.py --preview")

    elif args.jadwal:
        try:
            run_schedule(args.jadwal)
        except ValueError:
            print("Format jam salah. Contoh: python daily_report.py --jadwal 20:00")
        except KeyboardInterrupt:
            print("\nPenjadwal dihentikan.")

    else:
        send_report(preview=args.preview)