from flask import Flask, render_template, abort
from datetime import datetime
import pandas as pd
import math
import os
import secrets

from database.db import init_db, get_db_connection
from routes.auth import auth
from routes.auth_required import login_required
from routes.chatbot import chatbot
from routes.dashboard import dashboard, load_dashboard_data
from routes.reviews import reviews as reviews_blueprint, init_reviews_table
from routes.admin import admin_bp
from utils.cluster_analysis import get_topic_analysis_data
from utils.categories import CATEGORIES, categorize, category_info


# PATH PROJECT

APP_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(APP_DIR)


# ENVIRONMENT VARIABLES (.env)

try:
    from dotenv import load_dotenv

    load_dotenv(os.path.join(BASE_DIR, ".env"))
    load_dotenv(os.path.join(APP_DIR, ".env"))

except ImportError:
    print("[Config] python-dotenv belum terpasang. Jalankan: pip install python-dotenv")


app = Flask(__name__)

# AUTHENTICATION CONFIGURATION

SECRET_KEY = os.environ.get("SECRET_KEY")

if not SECRET_KEY:
    # Cadangan supaya app tetap jalan. Kuncinya berubah setiap
    # restart, jadi semua user akan ter-logout saat server dimatikan.
    SECRET_KEY = secrets.token_hex(32)
    print("[Config] SECRET_KEY tidak ditemukan di .env, memakai kunci sementara.")

app.secret_key = SECRET_KEY

# REGISTER BLUEPRINT

app.register_blueprint(auth)
app.register_blueprint(chatbot)
app.register_blueprint(dashboard)
app.register_blueprint(reviews_blueprint)
app.register_blueprint(admin_bp)


# DATABASE INITIALIZATION

init_db()
init_reviews_table()


# PATH DATA

DESTINASI_PATH = os.path.join(
    BASE_DIR,
    "data",
    "clean",
    "destinasi_clean.csv"
)

ULASAN_PATH = os.path.join(
    BASE_DIR,
    "data",
    "clean",
    "ulasan_sentiment.csv"
)


PLACEHOLDER_IMAGE = "images2/destinasi.png"


# NORMALISASI LABEL SENTIMEN
# Semua label diseragamkan jadi:
# Positive / Negative / Neutral / Pending
SENTIMENT_MAP = {
    "positive": "Positive",
    "positif": "Positive",
    "pos": "Positive",
    "negative": "Negative",
    "negatif": "Negative",
    "neg": "Negative",
    "neutral": "Neutral",
    "netral": "Neutral",
    "neu": "Neutral",
}


def normalize_sentiment(value):

    label = str(value or "").strip().lower()

    if label in SENTIMENT_MAP:
        return SENTIMENT_MAP[label]

    return "Pending"


# LOAD DATA DESTINASI
def load_destinasi():

    try:

        df = pd.read_csv(DESTINASI_PATH)
        df.columns = df.columns.str.strip()

        required_columns = [
            "id",
            "nama_destinasi",
            "kabupaten_kota",
            "latitude",
            "longitude",
            "gambar"
        ]

        for col in required_columns:

            if col not in df.columns:
                raise ValueError(
                    f"Kolom '{col}' tidak ditemukan."
                )

        df = df[required_columns].copy()

        df["nama_destinasi"] = (
            df["nama_destinasi"].fillna("Destinasi").astype(str)
            .str.replace(r"\s+", " ", regex=True).str.strip()
        )
        df["kabupaten_kota"] = df["kabupaten_kota"].fillna("Yogyakarta").astype(str).str.strip()
        df["gambar"] = df["gambar"].fillna("").astype(str).str.strip()
        df["latitude"] = df["latitude"].fillna("")
        df["longitude"] = df["longitude"].fillna("")

        # Gambar bawaan Sisparnas ("destinasi.png") dianggap tidak ada foto
        df.loc[df["gambar"].str.endswith(PLACEHOLDER_IMAGE), "gambar"] = ""

        # Kategori otomatis dari nama destinasi
        df["kategori"] = df["nama_destinasi"].apply(categorize)

        records = df.to_dict(orient="records")

        for item in records:
            info = category_info(item["kategori"])
            item["kategori_label"] = info["label"]
            item["kategori_icon"] = info["icon"]

        return records

    except Exception as e:

        print("Gagal memuat dataset destinasi:", e)

        return []


# LOAD DATA ULASAN
def load_ulasan():

    try:

        df = pd.read_csv(ULASAN_PATH)

        df.columns = df.columns.str.strip()

        required_columns = [
            "destination_name",
            "regency_city",
            "review_rating",
            "review_date",
            "review_text_original",
            "sentiment_label_predicted",
            "kmeans_cluster_topic"
        ]

        for col in required_columns:

            if col not in df.columns:
                raise ValueError(
                    f"Kolom ulasan '{col}' tidak ditemukan."
                )

        df = df[required_columns].copy()

        # Hilangkan ulasan kosong
        df = df.dropna(
            subset=["review_text_original"]
        )

        df["review_text_original"] = (
            df["review_text_original"]
            .astype(str)
            .str.strip()
        )

        df = df[
            (df["review_text_original"] != "") &
            (df["review_text_original"].str.lower() != "nan")
        ]

        # Bersihkan data kosong
        df["destination_name"] = (
            df["destination_name"]
            .fillna("Destinasi")
        )

        df["regency_city"] = (
            df["regency_city"]
            .fillna("Yogyakarta")
        )

        df["kmeans_cluster_topic"] = (
            df["kmeans_cluster_topic"]
            .astype("object")
            .fillna("Umum")
        )

        # Normalisasi label sentimen
        df["sentiment_label_predicted"] = (
            df["sentiment_label_predicted"]
            .apply(normalize_sentiment)
        )

        # Debug sentimen
        print("\n===== DEBUG SENTIMENT =====")

        print(
            df["sentiment_label_predicted"]
            .value_counts()
        )

        # Rating
        df["review_rating"] = pd.to_numeric(
            df["review_rating"],
            errors="coerce"
        ).fillna(0).astype(int)

        # Tanggal
        df["review_date"] = (
            df["review_date"]
            .fillna("-")
            .astype(str)
        )

        # Urutkan berdasarkan rating tertinggi
        df = df.sort_values(
            by="review_rating",
            ascending=False
        )

        return df.to_dict(
            orient="records"
        )

    except Exception as e:

        print(
            "Gagal memuat dataset ulasan:",
            e
        )

        return []

# FORMAT REVIEW UNTUK TEMPLATE
# Menambahkan key yang dibaca oleh kartu

def to_card_format(item, source_label):

    item["username"] = item.get("username") or "Traveler"
    item["created_at"] = item.get("review_date") or "-"
    item["review_text"] = item.get("review_text_original") or ""
    item["rating"] = int(item.get("review_rating") or 0)
    item["sentiment"] = item.get("sentiment_label_predicted") or "Pending"
    item["location"] = item.get("regency_city") or "-"
    item["source"] = source_label

    return item


# HELPER: NAMA & TANGGAL

def name_key(name):

    # "Pule Payung " dan "pule payung" dianggap sama
    return " ".join(str(name or "").split()).lower()


@app.template_filter("format_date")
def format_date(value):

    # "2026-11-19T15:37:34.513Z" atau "2026-11-28 08:24:33" -> "19 Nov 2026"
    text = str(value or "").strip()

    if not text or text == "-":
        return "-"

    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")[:19]).strftime("%d %b %Y")
    except ValueError:
        return text[:10]


# HELPER: SEMUA ULASAN (DATASET + USER)
def load_all_reviews():

    reviews_list = [to_card_format(item, "Dataset") for item in load_ulasan()]

    conn = get_db_connection()

    rows = conn.execute("""
        SELECT *
        FROM reviews
        ORDER BY created_at DESC
    """).fetchall()

    conn.close()

    user_reviews = [
        to_card_format({
            "destination_name": row["destination_name"],
            "regency_city": "-",
            "review_rating": row["rating"],
            "review_date": row["created_at"],
            "review_text_original": row["review_text"],
            "sentiment_label_predicted": normalize_sentiment(row["sentiment"]),
            "kmeans_cluster_topic": None,
            "username": row["username"],
        }, "User Review")
        for row in rows
    ]

    return user_reviews + reviews_list


def summarize_reviews(reviews_list):

    total = len(reviews_list)
    ratings = [item["rating"] for item in reviews_list if item["rating"]]

    counts = {"Positive": 0, "Negative": 0, "Neutral": 0, "Pending": 0}

    for item in reviews_list:
        counts[item["sentiment"]] = counts.get(item["sentiment"], 0) + 1

    def pct(value):
        return round(value / total * 100, 1) if total else 0

    return {
        "total": total,
        "avg_rating": round(sum(ratings) / len(ratings), 1) if ratings else 0,
        "positive": counts["Positive"],
        "negative": counts["Negative"],
        "neutral": counts["Neutral"],
        "pending": counts["Pending"],
        "positive_pct": pct(counts["Positive"]),
        "negative_pct": pct(counts["Negative"]),
        "neutral_pct": pct(counts["Neutral"]),
        "pending_pct": pct(counts["Pending"]),
    }


def distance_km(lat1, lon1, lat2, lon2):

    # Rumus Haversine: jarak dua titik koordinat di permukaan bumi
    try:
        lat1, lon1, lat2, lon2 = map(float, (lat1, lon1, lat2, lon2))
    except (TypeError, ValueError):
        return None

    r = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )

    return round(r * 2 * math.asin(math.sqrt(a)), 1)

# HOME
@app.route("/")
def home():

    dashboard_data = load_dashboard_data()

    return render_template(
        "index.html",
        dashboard_data=dashboard_data
    )

# EXPLORE
@app.route("/explore")
@login_required
def explore():

    destinasi = load_destinasi()

    wilayah = sorted({
        str(item["kabupaten_kota"]).strip()
        for item in destinasi
        if item["kabupaten_kota"]
    })

    # Ringkasan ulasan per destinasi (rating & jumlah ulasan di kartu)
    grouped = {}

    for review in load_all_reviews():
        grouped.setdefault(name_key(review["destination_name"]), []).append(review)

    for item in destinasi:
        item["review_summary"] = summarize_reviews(
            grouped.get(name_key(item["nama_destinasi"]), [])
        )

    # Kategori + jumlah destinasinya (untuk tombol filter)
    kategori = []

    for category in CATEGORIES:

        total = sum(1 for item in destinasi if item["kategori"] == category["key"])

        if total:
            kategori.append({**category, "total": total})

    return render_template(
        "explore.html",
        destinasi=destinasi,
        total_destinasi=len(destinasi),
        wilayah=wilayah,
        kategori=kategori
    )

# DESTINATION DETAIL
@app.route("/destination/<int:destination_id>")
@login_required
def destination_detail(destination_id):

    destinasi = load_destinasi()

    destination = next(
        (item for item in destinasi if str(item["id"]).strip() == str(destination_id)),
        None
    )

    if destination is None:
        abort(404)

    key = name_key(destination["nama_destinasi"])

    # Ulasan untuk destinasi ini (review user paling atas)
    destination_reviews = [
        review for review in load_all_reviews()
        if name_key(review["destination_name"]) == key
    ]

    summary = summarize_reviews(destination_reviews)

    # Sebaran rating 1-5
    rating_counts = {star: 0 for star in range(5, 0, -1)}

    for review in destination_reviews:
        if review["rating"] in rating_counts:
            rating_counts[review["rating"]] += 1

    # Topik hasil K-Means yang sering dibahas di destinasi ini
    topic_counts = {}

    for review in destination_reviews:

        topic = str(review.get("kmeans_cluster_topic") or "").strip()

        if topic and topic.lower() not in ("nan", "umum", "user review"):
            topic_counts[topic] = topic_counts.get(topic, 0) + 1

    topics = sorted(topic_counts.items(), key=lambda pair: pair[1], reverse=True)[:5]

    # 3 destinasi terdekat (pakai koordinat)
    nearby = []

    for item in destinasi:

        if item["id"] == destination["id"]:
            continue

        km = distance_km(
            destination["latitude"], destination["longitude"],
            item["latitude"], item["longitude"]
        )

        if km is not None:
            nearby.append({**item, "distance": km})

    nearby = sorted(nearby, key=lambda item: item["distance"])[:3]

    return render_template(
        "destination_detail.html",
        destination=destination,
        reviews=destination_reviews,
        summary=summary,
        rating_counts=rating_counts,
        topics=topics,
        nearby=nearby
    )


# TOURISM REVIEWS

@app.route("/reviews")
@login_required
def reviews():

    # 1. LOAD REVIEW DATASET (CSV)
    ulasan_dataset = [
        to_card_format(item, "Dataset")
        for item in load_ulasan()
    ]


    # 1b. PETA LOKASI DESTINASI
    #     (nama destinasi -> kabupaten/kota)
    #     dipakai untuk mengisi lokasi review user

    lokasi_map = {}

    for item in load_destinasi():

        nama = str(item.get("nama_destinasi", "")).strip().lower()

        if nama:
            lokasi_map[nama] = item.get("kabupaten_kota") or "-"

    for item in ulasan_dataset:

        nama = str(item.get("destination_name", "")).strip().lower()
        kota = item.get("regency_city")

        if nama and kota and nama not in lokasi_map:
            lokasi_map[nama] = kota


    # 2. LOAD USER REVIEWS (SQLITE)

    conn = get_db_connection()

    review_user = conn.execute("""
        SELECT *
        FROM reviews
        ORDER BY created_at DESC
    """).fetchall()

    conn.close()

    # 3. CONVERT USER REVIEW TO DICTIONARY
    ulasan_user = []

    for item in review_user:

        ulasan_user.append(to_card_format({

            "destination_name": item["destination_name"],
            "regency_city": lokasi_map.get(
                str(item["destination_name"]).strip().lower(),
                "-"
            ),
            "review_rating": item["rating"],
            "review_date": item["created_at"],
            "review_text_original": item["review_text"],
            "sentiment_label_predicted": normalize_sentiment(item["sentiment"]),
            "kmeans_cluster_topic": "User Review",
            "username": item["username"],

        }, "User Review"))



    # 4. COMBINE USER REVIEWS + DATASET
    # review user ditaruh paling atas
 
    ulasan = ulasan_user + ulasan_dataset

    # 5. DESTINATION FILTER
    destinasi = sorted({

        str(item["destination_name"]).strip()

        for item in ulasan

        if item.get("destination_name")

    })


    # 6. SENTIMENT FILTER

    sentimen = sorted({

        str(item["sentiment_label_predicted"]).strip()

        for item in ulasan

        if item.get("sentiment_label_predicted")

    })

    # 7. SENTIMENT STATISTICS
    total_ulasan = len(ulasan)

    positif = sum(
        1 for item in ulasan
        if item["sentiment_label_predicted"] == "Positive"
    )

    negatif = sum(
        1 for item in ulasan
        if item["sentiment_label_predicted"] == "Negative"
    )

    netral = sum(
        1 for item in ulasan
        if item["sentiment_label_predicted"] == "Neutral"
    )

    # 8. DEBUG STATISTICS
    print("\n===== STATISTIK REVIEWS =====")

    print("Review Dataset:", len(ulasan_dataset))
    print("Review User:", len(ulasan_user))
    print("Total:", total_ulasan)
    print("Positive:", positif)
    print("Negative:", negatif)
    print("Neutral:", netral)


    # 9. K-MEANS TOPIC ANALYSIS
    topic_analysis = get_topic_analysis_data()

    # 10. RENDER REVIEWS PAGE
    return render_template(
        "reviews.html",
        ulasan=ulasan,
        destinasi=destinasi,
        sentimen=sentimen,
        total_ulasan=total_ulasan,
        positif=positif,
        negatif=negatif,
        netral=netral,
        topic_analysis=topic_analysis
    )

# TRAVEL ASSISTANT
@app.route("/assistant")
@login_required
def assistant():

    return render_template("assistant.html")


# RUN APP
if __name__ == "__main__":

    # Mode debug diatur dari .env (FLASK_DEBUG=1 saat pengembangan)
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"

    app.run(debug=debug_mode)