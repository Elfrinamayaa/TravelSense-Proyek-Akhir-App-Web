from functools import wraps
from flask import session, redirect, url_for, flash


# HANYA UNTUK USER YANG SUDAH LOGIN

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            flash(
                "Silakan login terlebih dahulu untuk mengakses halaman ini.",
                "error"
            )
            return redirect(url_for("auth.login"))

        return f(*args, **kwargs)

    return decorated_function

# HANYA UNTUK ADMIN

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        # Belum login
        if "user_id" not in session:
            flash(
                "Silakan login sebagai admin terlebih dahulu.",
                "error"
            )
            return redirect(url_for("auth.login"))

        # Sudah login tapi bukan admin
        if session.get("role") != "admin":
            flash(
                "Kamu tidak punya akses ke halaman admin.",
                "error"
            )
            return redirect(url_for("home"))

        return f(*args, **kwargs)

    return decorated_function