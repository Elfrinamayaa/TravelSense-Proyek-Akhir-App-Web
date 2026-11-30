import os
import joblib

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

MODEL_DIR = os.path.join(BASE_DIR, "models")

KMEANS_PATH = os.path.join(MODEL_DIR, "kmeans_model.pkl")
TFIDF_PATH = os.path.join(MODEL_DIR, "tfidf_clustering.pkl")

kmeans_model = joblib.load(KMEANS_PATH)
tfidf_clustering = joblib.load(TFIDF_PATH)


def predict_topic(review_text):
    

    if not review_text or not review_text.strip():
        return None

    text_vector = tfidf_clustering.transform([review_text])

    cluster = kmeans_model.predict(text_vector)[0]

    return int(cluster)
