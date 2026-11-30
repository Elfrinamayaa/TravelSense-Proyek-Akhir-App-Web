import os
import joblib
import pandas as pd

# ==========================================
# PATH
# ==========================================
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

MODEL_DIR = os.path.join(BASE_DIR, "models")
DATA_DIR = os.path.join(BASE_DIR, "data", "clean")

KMEANS_PATH = os.path.join(MODEL_DIR, "kmeans_model.pkl")
TFIDF_PATH = os.path.join(MODEL_DIR, "tfidf_clustering.pkl")

DATASET_PATH = os.path.join(
    DATA_DIR,
    "ulasan_hasil_clustering.csv"
)


# ==========================================
# LOAD MODEL
# ==========================================
kmeans_model = joblib.load(KMEANS_PATH)
tfidf_vectorizer = joblib.load(TFIDF_PATH)


# ==========================================
# LOAD REVIEW DATASET
# ==========================================
def load_reviews():

    print("\nMemuat dataset review...")

    if not os.path.exists(DATASET_PATH):
        print("Dataset tidak ditemukan:", DATASET_PATH)
        return pd.DataFrame(columns=["review_text"])

    df = pd.read_csv(DATASET_PATH)

    print("Dataset used: ulasan_hasil_clustering.csv")
    print("Kolom dataset:", df.columns.tolist())

    # Kandidat kolom teks review
    possible_columns = [
        "review_text_original",
        "review_text",
        "review",
        "ulasan",
        "text",
        "komentar"
    ]

    # Mencari kolom review
    review_column = None

    for column in possible_columns:

        if column in df.columns:
            review_column = column
            break

    if review_column is None:

        print("Kolom review tidak ditemukan!")

        return pd.DataFrame(columns=["review_text"])

    print("Review column:", review_column)

    # Menghapus data kosong
    df = df.dropna(subset=[review_column]).copy()

    # Mengubah review menjadi string
    df["review_text"] = df[review_column].astype(str)

    # Menghapus review kosong
    df = df[
        df["review_text"].str.strip() != ""
    ]

    print("Total review berhasil dimuat:", len(df))

    return df[["review_text"]]


# ==========================================
# GET CLUSTER KEYWORDS
# ==========================================
def get_cluster_keywords(top_n=10):

    feature_names = tfidf_vectorizer.get_feature_names_out()

    cluster_centers = kmeans_model.cluster_centers_

    cluster_topics = {}

    for cluster_id, center in enumerate(cluster_centers):

        top_indices = center.argsort()[::-1][:top_n]

        keywords = [
            feature_names[index]
            for index in top_indices
        ]

        cluster_topics[int(cluster_id)] = keywords

    return cluster_topics


# ==========================================
# ANALYZE REVIEW CLUSTERS
# ==========================================
def analyze_reviews(df):

    if df.empty:

        print("Review dataset kosong.")

        return df

    print("\nMelakukan analisis K-Means...")

    reviews = df["review_text"].astype(str)

    # TF-IDF Transformation
    review_vectors = tfidf_vectorizer.transform(reviews)

    # Prediksi cluster
    df["cluster"] = kmeans_model.predict(review_vectors)

    print("Analisis cluster berhasil!")

    return df


# ==========================================
# DISPLAY CLUSTER ANALYSIS
# ==========================================
def display_cluster_analysis(
    df,
    top_n=10,
    sample_n=5
):

    keywords = get_cluster_keywords(top_n=top_n)

    print("\n" + "=" * 60)
    print("             K-MEANS TOPIC ANALYSIS")
    print("=" * 60)

    for cluster_id in sorted(df["cluster"].unique()):

        cluster_reviews = df[
            df["cluster"] == cluster_id
        ]

        print(f"\nCLUSTER {cluster_id}")
        print("-" * 60)

        print("Jumlah review:", len(cluster_reviews))

        # Kata dominan
        print("\nKata dominan:")

        cluster_keyword = keywords.get(
            cluster_id,
            []
        )

        print(", ".join(cluster_keyword))

        # Contoh review
        print("\nContoh review:")

        samples = cluster_reviews[
            "review_text"
        ].sample(
            n=min(sample_n, len(cluster_reviews)),
            random_state=42
        )

        for i, review in enumerate(
            samples,
            start=1
        ):

            review = str(review).replace(
                "\n",
                " "
            ).strip()

            print(f"{i}. {review[:300]}")


# ==========================================
# GET TOPIC ANALYSIS DATA FOR WEBSITE
# ==========================================
def get_topic_analysis_data():

    # Load dataset
    df = load_reviews()

    if df.empty:

        return {
            "total_reviews": 0,
            "total_clusters": 0,
            "topics": [],
            "top_topic": None
        }

    # Prediksi cluster review
    df = analyze_reviews(df)

    # Ambil keywords setiap cluster
    keywords = get_cluster_keywords(top_n=8)

    total_reviews = len(df)

    topics = []

    # Nama topik setiap cluster
    topic_names = {
        0: "Kebersihan dan Pelayanan",
        1: "Ekspektasi Pengunjung",
        2: "Harga dan Pengalaman",
        3: "Kunjungan Singkat",
        4: "Review Beragam",
        5: "Kondisi dan Fasilitas",
        6: "Pengalaman Umum",
        7: "Kunjungan Santai",
        8: "Kebersihan dan Kenyamanan"
    }

    # Mengolah setiap cluster
    for cluster_id in sorted(df["cluster"].unique()):

        cluster_reviews = df[
            df["cluster"] == cluster_id
        ]

        jumlah = len(cluster_reviews)

        # Menghitung persentase
        persentase = (
            jumlah / total_reviews * 100
            if total_reviews > 0
            else 0
        )

        # Mengambil contoh review
        examples = (
            cluster_reviews["review_text"]
            .dropna()
            .head(3)
            .tolist()
        )

        # Menyimpan informasi cluster
        topics.append({
            "cluster_id": int(cluster_id),
            "name": topic_names.get(
                int(cluster_id),
                f"Topik {cluster_id}"
            ),
            "count": jumlah,
            "percentage": round(persentase, 1),
            "keywords": keywords.get(
                int(cluster_id),
                []
            ),
            "examples": examples
        })

    # Mengurutkan topik dari review terbanyak
    topics = sorted(
        topics,
        key=lambda x: x["count"],
        reverse=True
    )

    # Topik paling dominan
    top_topic = topics[0] if topics else None

    # Data siap dikirim ke Flask
    return {
        "total_reviews": total_reviews,
        "total_clusters": len(topics),
        "topics": topics,
        "top_topic": top_topic
    }


# ==========================================
# MAIN PROGRAM
# ==========================================
if __name__ == "__main__":

    # Load data
    df = load_reviews()

    if not df.empty:

        # Prediksi cluster
        df = analyze_reviews(df)

        # Tampilkan hasil analisis
        display_cluster_analysis(
            df,
            top_n=10,
            sample_n=5
        )

    else:

        print("\nTidak ada data review yang dapat dianalisis.")