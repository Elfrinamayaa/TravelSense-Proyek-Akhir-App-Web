from flask import Blueprint, render_template
import pandas as pd
import os

from routes.auth_required import login_required

dashboard = Blueprint('dashboard', __name__)


# =========================
# PATH DATA
# =========================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

DESTINATION_PATH = os.path.join(
    BASE_DIR, 'data', 'clean', 'destinasi_clean.csv'
)

REVIEW_PATH = os.path.join(
    BASE_DIR, 'data', 'clean', 'ulasan_sentiment.csv'
)


# =========================
# SENTIMENT CONFIG
# =========================
# Kolom yang SAMA dengan halaman Reviews (app.py),
# supaya angka di Home, Dashboard, Reviews, dan Admin selalu cocok.
# Urutan = prioritas; kolom pertama yang ada yang dipakai.

SENTIMENT_COLUMNS = [
    'sentiment_label_predicted',
    'sentiment_label_corrected',
]

SENTIMENT_MAP = {
    'positive': 'positive', 'positif': 'positive', 'pos': 'positive',
    'negative': 'negative', 'negatif': 'negative', 'neg': 'negative',
    'neutral': 'neutral', 'netral': 'neutral', 'neu': 'neutral',
}


def normalize_sentiment(value):

    label = str(value or '').strip().lower()

    return SENTIMENT_MAP.get(label, 'pending')


# =========================
# LOAD DATA HELPERS
# =========================

def load_review_dataset():

    try:

        reviews = pd.read_csv(REVIEW_PATH)
        reviews.columns = reviews.columns.str.strip()

        # Sama seperti app.py: buang ulasan kosong
        if 'review_text_original' in reviews.columns:

            text = reviews['review_text_original'].fillna('').astype(str).str.strip()
            reviews = reviews[(text != '') & (text.str.lower() != 'nan')].copy()

        sentiment_column = next(
            (col for col in SENTIMENT_COLUMNS if col in reviews.columns),
            None
        )

        if sentiment_column:
            reviews['sentiment_key'] = reviews[sentiment_column].apply(normalize_sentiment)
        else:
            reviews['sentiment_key'] = 'pending'

        if 'review_rating' in reviews.columns:
            reviews['review_rating'] = pd.to_numeric(
                reviews['review_rating'], errors='coerce'
            )

        return reviews

    except Exception as e:

        print('Gagal memuat dataset ulasan:', e)
        return pd.DataFrame()


def load_user_reviews():

    try:

        from database.db import get_db_connection

        conn = get_db_connection()

        rows = conn.execute("""
            SELECT destination_name, rating, sentiment
            FROM reviews
        """).fetchall()

        conn.close()

        return pd.DataFrame([{
            'destination_name': row['destination_name'],
            'review_rating': row['rating'],
            'sentiment_key': normalize_sentiment(row['sentiment']),
        } for row in rows])

    except Exception as e:

        print('Gagal memuat review user:', e)
        return pd.DataFrame()


def load_destinations():

    try:

        destinations = pd.read_csv(DESTINATION_PATH)
        destinations.columns = destinations.columns.str.strip()
        return destinations

    except Exception as e:

        print('Gagal memuat dataset destinasi:', e)
        return pd.DataFrame()


# =========================
# LOAD DASHBOARD DATA
# (dipakai Home, Dashboard, dan Admin)
# =========================

def load_dashboard_data():

    destinations = load_destinations()
    dataset_reviews = load_review_dataset()
    user_reviews = load_user_reviews()

    # Gabungan dataset + review user (sama dengan halaman Reviews)
    all_reviews = pd.concat(
        [
            dataset_reviews[[c for c in ['destination_name', 'review_rating', 'sentiment_key']
                             if c in dataset_reviews.columns]],
            user_reviews
        ],
        ignore_index=True
    ) if not dataset_reviews.empty or not user_reviews.empty else pd.DataFrame(
        columns=['destination_name', 'review_rating', 'sentiment_key']
    )

    if 'sentiment_key' not in all_reviews.columns:
        all_reviews['sentiment_key'] = 'pending'

    sentiment_counts = all_reviews['sentiment_key'].value_counts()

    # =========================
    # DESTINATION DISTRIBUTION
    # =========================

    region_data = {}

    region_column = 'kabupaten_kota' if 'kabupaten_kota' in destinations.columns else next(
        (col for col in destinations.columns
         if 'kabupaten' in col.lower() or 'kota' in col.lower()),
        None
    )

    if region_column:

        region_data = (
            destinations[region_column]
            .fillna('Tidak diketahui')
            .astype(str)
            .str.strip()
            .replace('', 'Tidak diketahui')
            .value_counts()
            .head(8)
            .to_dict()
        )

    # =========================
    # POPULARITAS DESTINASI
    # (Top 10 berdasarkan jumlah ulasan)
    # =========================

    top_destinations = []

    if 'destination_name' in all_reviews.columns and not all_reviews.empty:

        grouped = all_reviews.copy()
        grouped['destination_name'] = grouped['destination_name'].fillna('').astype(str).str.strip()
        grouped = grouped[grouped['destination_name'] != '']
        grouped['review_rating'] = pd.to_numeric(grouped.get('review_rating'), errors='coerce')
        grouped['is_positive'] = grouped['sentiment_key'] == 'positive'

        summary = (
            grouped.groupby('destination_name')
            .agg(
                reviews=('destination_name', 'size'),
                avg_rating=('review_rating', 'mean'),
                positive=('is_positive', 'sum'),
            )
            .sort_values(['reviews', 'avg_rating'], ascending=[False, False])
            .head(10)
        )

        for name, row in summary.iterrows():

            top_destinations.append({
                'name': name,
                'reviews': int(row['reviews']),
                'avg_rating': round(float(row['avg_rating']), 1) if pd.notna(row['avg_rating']) else 0,
                'positive_pct': round(row['positive'] / row['reviews'] * 100, 1) if row['reviews'] else 0,
            })

    # =========================
    # RATING DISTRIBUTION
    # =========================

    rating_data = {str(i): 0 for i in range(1, 6)}

    if 'review_rating' in all_reviews.columns:

        ratings = pd.to_numeric(all_reviews['review_rating'], errors='coerce').dropna().round().astype(int)

        for value, count in ratings.value_counts().items():
            if 1 <= value <= 5:
                rating_data[str(value)] = int(count)

    # =========================
    # RETURN DATA
    # =========================

    return {
        'total_destinations': int(len(destinations)),
        'total_reviews': int(len(all_reviews)),
        'dataset_reviews': int(len(dataset_reviews)),
        'user_reviews': int(len(user_reviews)),
        'positive_reviews': int(sentiment_counts.get('positive', 0)),
        'negative_reviews': int(sentiment_counts.get('negative', 0)),
        'neutral_reviews': int(sentiment_counts.get('neutral', 0)),
        'pending_reviews': int(sentiment_counts.get('pending', 0)),
        'region_data': region_data,
        'top_destinations': top_destinations,
        'rating_data': rating_data,
    }


# =========================
# CLUSTERING DATA (K-Means)
# =========================

def load_topic_data():

    try:

        from utils.cluster_analysis import get_topic_analysis_data

        analysis = get_topic_analysis_data() or {}
        topics = analysis.get('topics') or []

        return {
            'labels': [str(topic.get('name', '-')) for topic in topics],
            'values': [int(topic.get('count', 0)) for topic in topics],
            'total_clusters': analysis.get('total_clusters', len(topics)),
        }

    except Exception as e:

        print('Gagal memuat data clustering:', e)
        return {'labels': [], 'values': [], 'total_clusters': 0}


# =========================
# DASHBOARD ROUTE
# =========================

@dashboard.route('/dashboard')
@login_required
def dashboard_page():

    data = load_dashboard_data()
    topics = load_topic_data()

    data['topics'] = topics

    # Data untuk Chart.js (dibaca dashboard.js)
    chart_data = {
        'sentiment': [
            data['positive_reviews'],
            data['negative_reviews'],
            data['neutral_reviews'],
        ],
        'region_labels': list(data['region_data'].keys()),
        'region_values': list(data['region_data'].values()),
        'top_labels': [item['name'] for item in data['top_destinations']],
        'top_values': [item['reviews'] for item in data['top_destinations']],
        'rating_labels': list(data['rating_data'].keys()),
        'rating_values': list(data['rating_data'].values()),
        'topic_labels': topics['labels'],
        'topic_values': topics['values'],
    }

    return render_template(
        'dashboard.html',
        data=data,
        chart_data=chart_data
    )