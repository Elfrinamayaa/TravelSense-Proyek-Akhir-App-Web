from flask import Flask, render_template
import pandas as pd
import os

app = Flask(__name__)

# ==============================
# PATH PROJECT
# ==============================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR,
    "data",
    "clean",
    "destinasi_clean.csv"
)


# ==============================
# LOAD DATA DESTINASI
# ==============================
def load_destinasi():
    try:
        df = pd.read_csv(DATASET_PATH)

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
                raise ValueError(f"Kolom '{col}' tidak ditemukan.")

        df = df[required_columns].copy()

        df["nama_destinasi"] = df["nama_destinasi"].fillna("Destinasi")
        df["kabupaten_kota"] = df["kabupaten_kota"].fillna("Yogyakarta")
        df["gambar"] = df["gambar"].fillna("")
        df["latitude"] = df["latitude"].fillna("")
        df["longitude"] = df["longitude"].fillna("")

        return df.to_dict(orient="records")

    except Exception as e:
        print("Gagal memuat dataset:", e)
        return []


# ==============================
# HOME
# ==============================
@app.route("/")
def home():
    return render_template("index.html")


# ==============================
# EXPLORE
# ==============================
@app.route("/explore")
def explore():
    destinasi = load_destinasi()

    wilayah = sorted({
        str(item["kabupaten_kota"]).strip()
        for item in destinasi
        if item["kabupaten_kota"]
    })

    return render_template(
        "explore.html",
        destinasi=destinasi,
        total_destinasi=len(destinasi),
        wilayah=wilayah
    )


# ==============================
# RUN APP
# ==============================
if __name__ == "__main__":
    app.run(debug=True)