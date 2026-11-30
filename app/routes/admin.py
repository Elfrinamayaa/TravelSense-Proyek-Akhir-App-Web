from flask import Blueprint, render_template, redirect, url_for, session, flash, request
import os
import shutil
import pandas as pd

from database.db import get_db_connection
from routes.auth_required import admin_required
from utils.telegram_bot import notify_destination_change, notify_review_deleted


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# PATH CONFIGURATION

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../app
PROJECT_DIR = os.path.dirname(APP_DIR)                                   # .../Proyek Akhir_TravelSense

DATASET_PATH = os.path.join(PROJECT_DIR, "data", "clean", "destinasi_clean.csv")
BACKUP_PATH = os.path.join(PROJECT_DIR, "data", "clean", "destinasi_clean.backup.csv")

# Wilayah standar DIY (digabung dengan wilayah yang ada di dataset)
DEFAULT_REGIONS = ["Bantul", "Gunungkidul", "Kota Yogyakarta", "Kulon Progo", "Sleman"]

# Nama kolom opsional yang mungkin ada di CSV
CATEGORY_COLUMNS = ["kategori", "category", "jenis_wisata", "jenis"]
DESCRIPTION_COLUMNS = ["deskripsi", "description", "keterangan"]


# HELPER: SENTIMENT NORMALIZATION

def normalize_sentiment(sentiment):

    if sentiment is None:
        return "pending"

    sentiment = str(sentiment).strip().lower()

    if sentiment in ["positive", "positif", "pos"]:
        return "positive"

    if sentiment in ["negative", "negatif", "neg"]:
        return "negative"

    if sentiment in ["neutral", "netral", "neu"]:
        return "neutral"

    return "pending"

# HELPER: REVIEW STATISTICS

EMPTY_STATS = {
    "total_reviews": 0,
    "positive_reviews": 0,
    "negative_reviews": 0,
    "neutral_reviews": 0,
    "pending_reviews": 0,
}


def get_review_statistics(conn):

    stats = dict(EMPTY_STATS)

    rows = conn.execute("""
        SELECT sentiment, COUNT(*) AS total
        FROM reviews
        GROUP BY sentiment
    """).fetchall()

    for row in rows:
        stats[normalize_sentiment(row["sentiment"]) + "_reviews"] += row["total"]
        stats["total_reviews"] += row["total"]

    return stats


def review_to_dict(row):

    item = dict(row)
    item["sentiment_key"] = normalize_sentiment(item.get("sentiment"))
    item["rating"] = int(item.get("rating") or 0)
    item["created_at"] = item.get("created_at") or "-"

    return item


# HELPER: DESTINATION DATASET (CSV)

def read_destination_df():

    if not os.path.exists(DATASET_PATH):
        print("Destination dataset not found:", DATASET_PATH)
        return None

    df = pd.read_csv(DATASET_PATH)
    df.columns = df.columns.str.strip()

    return df


def save_destination_df(df):

    # Backup otomatis sekali, sebelum dataset pertama kali diubah
    if not os.path.exists(BACKUP_PATH):
        shutil.copyfile(DATASET_PATH, BACKUP_PATH)
        print("Backup dataset dibuat:", BACKUP_PATH)

    df.to_csv(DATASET_PATH, index=False)


def find_column(df, candidates):

    for col in candidates:
        if col in df.columns:
            return col

    return None


def build_image_url(value):

    value = str(value or "").strip()

    if not value or value.lower() == "nan":
        return ""

    if value.startswith(("http://", "https://", "/")):
        return value

    if value.startswith("images/"):
        return url_for("static", filename=value)

    return url_for("static", filename="images/" + value)


def clean(value):

    value = "" if value is None else str(value).strip()
    return "" if value.lower() == "nan" else value


def get_destination_data():

    df = read_destination_df()

    if df is None:
        return [], None, None

    category_col = find_column(df, CATEGORY_COLUMNS)
    description_col = find_column(df, DESCRIPTION_COLUMNS)

    df = df.fillna("")

    destinations = []

    for row in df.to_dict(orient="records"):

        destinations.append({
            "id": clean(row.get("id")),
            "name": clean(row.get("nama_destinasi")) or "Destinasi",
            "region": clean(row.get("kabupaten_kota")) or "-",
            "category": clean(row.get(category_col)) if category_col else "",
            "description": clean(row.get(description_col)) if description_col else "",
            "latitude": clean(row.get("latitude")),
            "longitude": clean(row.get("longitude")),
            "image_raw": clean(row.get("gambar")),
            "image": build_image_url(row.get("gambar")),
        })

    return destinations, category_col, description_col


def read_destination_form():

    return {
        "name": request.form.get("name", "").strip(),
        "region": request.form.get("region", "").strip(),
        "category": request.form.get("category", "").strip(),
        "description": request.form.get("description", "").strip(),
        "latitude": request.form.get("latitude", "").strip(),
        "longitude": request.form.get("longitude", "").strip(),
        "image": request.form.get("image", "").strip(),
    }


def validate_destination_form(data):

    if len(data["name"]) < 3:
        return "Nama destinasi minimal 3 karakter."

    if not data["region"]:
        return "Wilayah wajib dipilih."

    for field, label in [("latitude", "Latitude"), ("longitude", "Longitude")]:

        if data[field]:
            try:
                float(data[field])
            except ValueError:
                return f"{label} harus berupa angka (contoh: -7.7956)."

    return None


def apply_form_to_row(df, index, data):

    df.at[index, "nama_destinasi"] = data["name"]
    df.at[index, "kabupaten_kota"] = data["region"]
    df.at[index, "latitude"] = float(data["latitude"]) if data["latitude"] else ""
    df.at[index, "longitude"] = float(data["longitude"]) if data["longitude"] else ""
    df.at[index, "gambar"] = data["image"]

    category_col = find_column(df, CATEGORY_COLUMNS)
    description_col = find_column(df, DESCRIPTION_COLUMNS)

    if category_col:
        df.at[index, category_col] = data["category"]

    if description_col:
        df.at[index, description_col] = data["description"]


def find_row_index(df, destination_id):

    matches = df.index[df["id"].astype(str).str.strip() == str(destination_id).strip()]

    return matches[0] if len(matches) else None

# HELPER: DATASET STATISTICS (CSV ulasan untuk website)

def get_dataset_statistics():

    try:
        from routes.dashboard import load_dashboard_data
        return load_dashboard_data() or {}

    except Exception as e:
        print("Error loading dataset statistics:", e)
        return {}


# ADMIN DASHBOARD

@admin_bp.route("/")
@admin_bp.route("/dashboard")
@admin_required
def dashboard():

    destinations, _, _ = get_destination_data()

    conn = get_db_connection()

    try:

        stats = get_review_statistics(conn)

        recent_reviews = [
            review_to_dict(row)
            for row in conn.execute("""
                SELECT *
                FROM reviews
                ORDER BY id DESC
                LIMIT 5
            """).fetchall()
        ]

        total_users = conn.execute("""
            SELECT COUNT(*) AS total
            FROM users
            WHERE role = 'user'
        """).fetchone()["total"]

    except Exception as e:

        print("Admin dashboard error:", e)
        flash("Gagal memuat sebagian data dashboard.", "error")

        stats = dict(EMPTY_STATS)
        recent_reviews = []
        total_users = 0

    finally:
        conn.close()

    return render_template(
        "admin/dashboard.html",
        active_page="dashboard",

        **stats,

        recent_reviews=recent_reviews,
        total_destinations=len(destinations),
        total_users=total_users,
        dataset_stats=get_dataset_statistics()
    )


# DESTINATION MANAGEMENT

@admin_bp.route("/destinations")
@admin_required
def destinations():

    destination_data, category_col, description_col = get_destination_data()

    regions = sorted(
        set(DEFAULT_REGIONS) |
        {item["region"] for item in destination_data if item["region"] != "-"}
    )

    categories = sorted({
        item["category"] for item in destination_data if item["category"]
    })

    return render_template(
        "admin/destinations.html",
        active_page="destinations",

        destinations=destination_data,
        total_destinations=len(destination_data),
        total_regions=len({item["region"] for item in destination_data if item["region"] != "-"}),
        total_categories=len(categories),
        regions=regions,
        has_category=bool(category_col),
        has_description=bool(description_col)
    )


@admin_bp.route("/destinations/add", methods=["POST"])
@admin_required
def add_destination():

    data = read_destination_form()
    error = validate_destination_form(data)

    if error:
        flash(error, "error")
        return redirect(url_for("admin.destinations"))

    try:

        df = read_destination_df()

        if df is None:
            flash("Dataset destinasi tidak ditemukan.", "error")
            return redirect(url_for("admin.destinations"))

        # Cegah nama dobel
        existing_names = df["nama_destinasi"].astype(str).str.strip().str.lower()

        if data["name"].lower() in set(existing_names):
            flash(f'Destinasi "{data["name"]}" sudah ada.', "error")
            return redirect(url_for("admin.destinations"))

        # ID baru = ID terbesar + 1
        numeric_ids = pd.to_numeric(df["id"], errors="coerce")
        new_id = int(numeric_ids.max()) + 1 if numeric_ids.notna().any() else 1

        new_index = len(df)
        df.loc[new_index] = [""] * len(df.columns)
        df.at[new_index, "id"] = new_id

        apply_form_to_row(df, new_index, data)
        save_destination_df(df)

        notify_destination_change("add", data["name"], data["region"], session.get("username"))

        flash(f'Destinasi "{data["name"]}" berhasil ditambahkan.', "success")

    except Exception as e:

        print("Add destination error:", e)
        flash("Gagal menambahkan destinasi.", "error")

    return redirect(url_for("admin.destinations"))


@admin_bp.route("/destinations/edit/<destination_id>", methods=["POST"])
@admin_required
def edit_destination(destination_id):

    data = read_destination_form()
    error = validate_destination_form(data)

    if error:
        flash(error, "error")
        return redirect(url_for("admin.destinations"))

    try:

        df = read_destination_df()
        index = find_row_index(df, destination_id) if df is not None else None

        if index is None:
            flash("Destinasi tidak ditemukan.", "error")
            return redirect(url_for("admin.destinations"))

        apply_form_to_row(df, index, data)
        save_destination_df(df)

        notify_destination_change("edit", data["name"], data["region"], session.get("username"))

        flash(f'Destinasi "{data["name"]}" berhasil diperbarui.', "success")

    except Exception as e:

        print("Edit destination error:", e)
        flash("Gagal memperbarui destinasi.", "error")

    return redirect(url_for("admin.destinations"))


@admin_bp.route("/destinations/delete/<destination_id>", methods=["POST"])
@admin_required
def delete_destination(destination_id):

    try:

        df = read_destination_df()
        index = find_row_index(df, destination_id) if df is not None else None

        if index is None:
            flash("Destinasi tidak ditemukan.", "error")
            return redirect(url_for("admin.destinations"))

        name = df.at[index, "nama_destinasi"]
        region = df.at[index, "kabupaten_kota"]

        df = df.drop(index).reset_index(drop=True)
        save_destination_df(df)

        notify_destination_change("delete", name, region, session.get("username"))

        flash(f'Destinasi "{name}" berhasil dihapus.', "success")

    except Exception as e:

        print("Delete destination error:", e)
        flash("Gagal menghapus destinasi.", "error")

    return redirect(url_for("admin.destinations"))


# REVIEW MANAGEMENT

@admin_bp.route("/reviews")
@admin_required
def reviews():

    conn = get_db_connection()

    try:

        reviews_data = [
            review_to_dict(row)
            for row in conn.execute("""
                SELECT *
                FROM reviews
                ORDER BY id DESC
            """).fetchall()
        ]

        stats = get_review_statistics(conn)

    except Exception as e:

        print("Admin reviews error:", e)
        flash("Gagal memuat review.", "error")
        return redirect(url_for("admin.dashboard"))

    finally:
        conn.close()

    return render_template(
        "admin/reviews.html",
        active_page="reviews",

        reviews=reviews_data,
        **stats
    )


@admin_bp.route("/reviews/delete/<int:review_id>", methods=["POST"])
@admin_required
def delete_review(review_id):

    conn = get_db_connection()

    try:

        review = conn.execute(
            "SELECT id, username, destination_name FROM reviews WHERE id = ?",
            (review_id,)
        ).fetchone()

        if not review:
            flash("Review tidak ditemukan.", "error")
            return redirect(url_for("admin.reviews"))

        conn.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
        conn.commit()

        notify_review_deleted(review["destination_name"], review["username"], session.get("username"))

        flash("Review berhasil dihapus.", "success")

    except Exception as e:

        conn.rollback()
        print("Delete review error:", e)
        flash("Gagal menghapus review.", "error")

    finally:
        conn.close()

    return redirect(url_for("admin.reviews"))


@admin_bp.route("/reviews/reanalyze", methods=["POST"])
@admin_required
def reanalyze_pending():

    from utils.sentiment import predict_sentiment

    conn = get_db_connection()

    updated = 0
    failed = 0

    try:

        rows = conn.execute(
            "SELECT id, review_text, sentiment FROM reviews"
        ).fetchall()

        for row in rows:

            if normalize_sentiment(row["sentiment"]) != "pending":
                continue

            try:
                result = predict_sentiment(row["review_text"])

                conn.execute(
                    "UPDATE reviews SET sentiment = ? WHERE id = ?",
                    (result, row["id"])
                )
                updated += 1

            except Exception as e:
                print(f"Reanalyze review {row['id']} gagal:", e)
                failed += 1

        conn.commit()

    finally:
        conn.close()

    if updated == 0 and failed == 0:
        flash("Tidak ada review dengan status Pending.", "success")
    elif failed:
        flash(f"{updated} review diperbarui, {failed} gagal (cek terminal).", "error")
    else:
        flash(f"{updated} review berhasil dianalisis ulang.", "success")

    return redirect(url_for("admin.reviews"))

# ADMIN LOGOUT

@admin_bp.route("/logout")
def logout():

    session.clear()

    flash("Kamu berhasil keluar dari akun admin.", "success")

    return redirect(url_for("auth.login"))