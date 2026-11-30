# ==========================================================
# MEMBUAT AKUN ADMIN TRAVELSENSE
# ----------------------------------------------------------
# Jalankan dari folder "app" (folder yang sama dengan app.py):
#
#     python create_admin.py
#
# - Kalau email belum terdaftar  -> dibuat akun admin baru
# - Kalau email sudah terdaftar  -> akun itu dijadikan admin
#                                   (password ikut diganti)
# ==========================================================

import getpass
import sqlite3

from werkzeug.security import generate_password_hash

from database.db import init_db, get_db_connection


def main():

    # Pastikan tabel & kolom role sudah ada
    init_db()

    print("\n=== BUAT AKUN ADMIN TRAVELSENSE ===\n")

    username = input("Username admin : ").strip()
    email = input("Email admin    : ").strip().lower()
    password = getpass.getpass("Password (min. 8 karakter, tidak terlihat saat diketik): ")
    confirm = getpass.getpass("Ulangi password: ")

    # Validasi
    if len(username) < 3:
        print("\n[GAGAL] Username minimal 3 karakter.")
        return

    if "@" not in email or "." not in email:
        print("\n[GAGAL] Format email tidak valid.")
        return

    if len(password) < 8:
        print("\n[GAGAL] Password minimal 8 karakter.")
        return

    if password != confirm:
        print("\n[GAGAL] Konfirmasi password tidak cocok.")
        return

    password_hash = generate_password_hash(password)

    conn = get_db_connection()

    try:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:

            conn.execute("""
                UPDATE users
                SET role = 'admin', password_hash = ?
                WHERE id = ?
            """, (password_hash, existing["id"]))

            print(f"\n[OK] Akun {email} sekarang menjadi ADMIN.")

        else:

            conn.execute("""
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, 'admin')
            """, (username, email, password_hash))

            print(f"\n[OK] Akun admin {username} ({email}) berhasil dibuat.")

        conn.commit()
        print("Silakan login di /login dengan email & password tadi.\n")

    except sqlite3.IntegrityError:
        print("\n[GAGAL] Username sudah dipakai akun lain. Coba username lain.")

    finally:
        conn.close()


if __name__ == "__main__":
    main()