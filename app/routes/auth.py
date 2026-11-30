from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

from database.db import get_db_connection
from utils.telegram_bot import notify_new_user, notify_admin_login

auth = Blueprint("auth", __name__)


# HELPER: TUJUAN SETELAH LOGIN

def redirect_after_login():

    # Admin -> dashboard admin, user biasa -> Home
    if session.get("role") == "admin":
        return redirect(url_for("admin.dashboard"))

    return redirect(url_for("home"))


# REGISTER

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validasi kolom
        if not username or not email or not password or not confirm_password:
            flash("Semua kolom wajib diisi.", "error")
            return redirect(url_for("auth.register"))

        # Validasi username
        if len(username) < 3:
            flash("Nama pengguna minimal 3 karakter.", "error")
            return redirect(url_for("auth.register"))

        # Validasi email
        if "@" not in email or "." not in email:
            flash("Format email tidak valid.", "error")
            return redirect(url_for("auth.register"))

        # Validasi password
        if len(password) < 8:
            flash("Kata sandi minimal 8 karakter.", "error")
            return redirect(url_for("auth.register"))

        # Validasi konfirmasi password
        if password != confirm_password:
            flash("Konfirmasi kata sandi tidak cocok.", "error")
            return redirect(url_for("auth.register"))

        # Hash password
        password_hash = generate_password_hash(password)

        conn = None

        try:
            conn = get_db_connection()

            # Akun dari halaman register SELALU jadi 'user'.
            # Akun admin hanya dibuat lewat create_admin.py
            conn.execute("""
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, 'user')
            """, (username, email, password_hash))

            conn.commit()

            # Notifikasi Telegram ke admin
            notify_new_user(username, email)

            flash("Registrasi berhasil! Silakan masuk menggunakan akun kamu.", "success")
            return redirect(url_for("auth.login"))

        except sqlite3.IntegrityError:
            flash("Nama pengguna atau email sudah digunakan.", "error")
            return redirect(url_for("auth.register"))

        except Exception as e:
            print("Register error:", e)
            flash("Terjadi kesalahan saat registrasi.", "error")
            return redirect(url_for("auth.register"))

        finally:
            if conn:
                conn.close()

    return render_template("register.html")


# LOGIN

@auth.route("/login", methods=["GET", "POST"])
def login():

    # Jika sudah login, langsung arahkan sesuai role
    if request.method == "GET" and session.get("user_id"):
        return redirect_after_login()

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Validasi input
        if not email or not password:
            flash("Email dan kata sandi wajib diisi.", "error")
            return redirect(url_for("auth.login"))

        conn = None

        try:
            conn = get_db_connection()

            user = conn.execute("""
                SELECT id, username, email, password_hash, role
                FROM users
                WHERE email = ?
            """, (email,)).fetchone()

            if user and check_password_hash(user["password_hash"], password):

                # Bersihkan session sebelumnya
                session.clear()

                # Simpan session user
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                session["role"] = user["role"] or "user"
                session["logged_in"] = True

                print(f"Login berhasil: {user['username']} ({session['role']})")

                # Notifikasi Telegram: hanya kalau yang login ADMIN
                if session["role"] == "admin":
                    notify_admin_login(user["username"])

                return redirect_after_login()

            else:
                flash("Email atau kata sandi salah.", "error")
                return redirect(url_for("auth.login"))

        except Exception as e:
            print("Login error:", e)
            flash("Terjadi kesalahan saat login. Silakan coba lagi.", "error")
            return redirect(url_for("auth.login"))

        finally:
            if conn:
                conn.close()

    return render_template("login.html")


# LOGOUT

@auth.route("/logout")
def logout():

    session.clear()

    flash("Kamu berhasil keluar dari akun.", "success")

    return redirect(url_for("home"))