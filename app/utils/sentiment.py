import os
import re
import joblib


# ==========================================
# MODEL PATH
# ==========================================
# File ini ada di: <project>/app/utils/sentiment.py
# Folder "models" dicari di beberapa lokasi supaya tidak error
# kalau posisinya ternyata di dalam app/ atau di root project.

UTILS_DIR = os.path.dirname(os.path.abspath(__file__))   # .../app/utils
APP_DIR = os.path.dirname(UTILS_DIR)                     # .../app
PROJECT_DIR = os.path.dirname(APP_DIR)                   # .../Proyek Akhir_TravelSense

MODEL_FILENAME = "sentiment_logistic_regression.pkl"
VECTORIZER_FILENAME = "tfidf_vectorizer.pkl"

CANDIDATE_MODEL_DIRS = [
    os.path.join(PROJECT_DIR, "models"),
    os.path.join(APP_DIR, "models"),
    os.path.join(UTILS_DIR, "models"),
]


def _find_model_dir():
    for folder in CANDIDATE_MODEL_DIRS:
        if (
            os.path.exists(os.path.join(folder, MODEL_FILENAME))
            and os.path.exists(os.path.join(folder, VECTORIZER_FILENAME))
        ):
            return folder
    return None


# ==========================================
# LOAD MODEL (sekali saja, tidak bikin app crash)
# ==========================================

sentiment_model = None
tfidf_vectorizer = None
MODEL_ERROR = None


def _load_model():
    global sentiment_model, tfidf_vectorizer, MODEL_ERROR

    if sentiment_model is not None and tfidf_vectorizer is not None:
        return

    model_dir = _find_model_dir()

    if model_dir is None:
        MODEL_ERROR = (
            f"File model tidak ditemukan. Dicari di: {CANDIDATE_MODEL_DIRS}"
        )
        raise FileNotFoundError(MODEL_ERROR)

    try:
        sentiment_model = joblib.load(os.path.join(model_dir, MODEL_FILENAME))
        tfidf_vectorizer = joblib.load(os.path.join(model_dir, VECTORIZER_FILENAME))
        MODEL_ERROR = None
        print(f"[Sentiment] Model loaded from: {model_dir}")
        print(f"[Sentiment] Model classes: {list(sentiment_model.classes_)}")
    except Exception as e:
        sentiment_model = None
        tfidf_vectorizer = None
        MODEL_ERROR = str(e)
        raise


# Coba load saat app start. Kalau gagal, app tetap jalan
# dan reviews.py akan memakai fallback berdasarkan rating.
try:
    _load_model()
except Exception as e:
    print(f"[Sentiment] Gagal load model: {e}")


# ==========================================
# TEXT PREPROCESSING
# ==========================================

def preprocess_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)      # hapus link
    text = re.sub(r"@\w+|#\w+", " ", text)             # hapus mention / hashtag
    text = re.sub(r"(wk)+w*|(ha){2,}|(he){2,}", " ", text)  # hapus tawa: wkwk, haha, hehe
    text = re.sub(r"[^a-z\s]", " ", text)              # hapus angka & tanda baca
    text = re.sub(r"(.)\1{2,}", r"\1", text)           # "bagusss" -> "bagus"
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ==========================================
# NORMALISASI LABEL
# ==========================================
# Supaya hasil model selalu jadi: Positive / Negative / Neutral
# (sama dengan yang dipakai dashboard & halaman reviews).

LABEL_MAP = {
    "positive": "Positive", "positif": "Positive", "pos": "Positive",
    "negative": "Negative", "negatif": "Negative", "neg": "Negative",
    "neutral": "Neutral", "netral": "Neutral", "neu": "Neutral",
}


def normalize_label(prediction):
    label = str(prediction).strip().lower()

    if label in LABEL_MAP:
        return LABEL_MAP[label]

    # Label berupa angka (misal 0/1/2 atau -1/0/1)
    try:
        value = float(label)
        classes = sorted(float(c) for c in sentiment_model.classes_)

        if value == classes[0]:
            return "Negative"
        if value == classes[-1]:
            return "Positive"
        return "Neutral"
    except (ValueError, TypeError):
        pass

    return "Neutral"


# ==========================================
# PREDICT SENTIMENT
# ==========================================

def predict_sentiment(review_text):

    if not review_text or not review_text.strip():
        return "Neutral"

    # Pastikan model sudah ter-load (kalau gagal, error dilempar
    # ke reviews.py dan fallback rating yang dipakai)
    _load_model()

    clean_text = preprocess_text(review_text)

    if not clean_text:
        return "Neutral"

    text_vector = tfidf_vectorizer.transform([clean_text])

    prediction = sentiment_model.predict(text_vector)[0]

    return normalize_label(prediction)