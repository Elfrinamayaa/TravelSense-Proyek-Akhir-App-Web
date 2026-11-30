# 🌴 TravelSense

**Smart Tourism Recommendation & Analytics System in Yogyakarta**

TravelSense adalah aplikasi web berbasis **Flask** untuk menjelajahi destinasi wisata di Daerah Istimewa Yogyakarta. Aplikasi ini menggabungkan rekomendasi wisata, ulasan pengguna, **analisis sentimen (Logistic Regression)**, **clustering topik ulasan (K-Means)**, dashboard analitik, panel admin, serta **bot notifikasi Telegram** untuk admin.

> Proyek Akhir mata kuliah **Aplikasi Web** dan **Scripting Language**.

---

## 📑 Daftar Isi

- [Fitur](#-fitur)
- [Teknologi](#-teknologi)
- [Struktur Folder](#-struktur-folder)
- [Instalasi](#-instalasi)
- [Konfigurasi .env](#-konfigurasi-env)
- [Membuat Akun Admin](#-membuat-akun-admin)
- [Bot Notifikasi Telegram](#-bot-notifikasi-telegram-scripting-language)
- [Dataset & Model](#-dataset--model)
- [Catatan & Keterbatasan](#-catatan--keterbatasan)
- [Pengembang](#-pengembang)

---

## ✨ Fitur

### 👤 Pengguna (Traveler)
| Fitur | Keterangan |
|---|---|
| **Login & Register** | Autentikasi dengan password ter-hash (Werkzeug) dan session Flask |
| **Halaman Utama** | Hero, statistik dinamis (jumlah destinasi, wilayah, ulasan), ringkasan dashboard, dan chatbot |
| **Tourism Explorer** | Cari destinasi berdasarkan nama, **wilayah** (kabupaten/kota), dan **kategori otomatis** (pantai, alam, sejarah, museum, wahana air, petualangan, desa wisata, keluarga) |
| **Detail Destinasi** | Deskripsi, rating rata-rata, distribusi rating, persentase sentimen, topik ulasan K-Means, peta Google Maps + petunjuk arah, daftar ulasan, form ulasan, dan **3 destinasi terdekat** (haversine) |
| **Travel Assistant** | Chatbot berbasis aturan (rule-based) untuk tanya jawab seputar wisata Jogja |
| **Ulasan Wisata** | Menulis ulasan + rating bintang; sentimen diprediksi otomatis oleh model |
| **Traveler Stories** | Kumpulan ulasan dataset + pengguna dengan filter pencarian, destinasi, sentimen, dan tombol *Load More* |
| **Dashboard Analitik** | Grafik Chart.js: distribusi sentimen, ulasan per wilayah, 10 destinasi terpopuler, distribusi rating, topik K-Means, serta insight otomatis |

### 🛡️ Admin
| Fitur | Keterangan |
|---|---|
| **Login khusus admin** | Akun admin hanya dibuat lewat `create_admin.py` (register publik selalu membuat role `user`) |
| **Dashboard Admin** | Statistik user, ulasan, sentimen, dan ulasan terbaru |
| **Kelola Destinasi** | Tambah, edit, hapus data destinasi (CSV otomatis di-backup sekali sebelum diubah) |
| **Kelola Ulasan** | Lihat detail, hapus ulasan, dan analisis ulang ulasan berstatus *Pending* |

### 🤖 Scripting Language: Bot Telegram Admin
Bot **satu arah** yang mengirim notifikasi otomatis ke admin secara realtime:

| Notifikasi | Pemicu |
|---|---|
| 👤 User Baru Mendaftar | Ada akun baru di halaman Register |
| 💬 Ulasan Baru Masuk | User mengirim ulasan (rating ≤ 2 diberi tanda ⚠️) |
| 🟢🟡🔴 Perubahan Destinasi | Admin menambah / mengedit / menghapus destinasi |
| 🗑️ Ulasan Dihapus | Ulasan dihapus oleh user atau admin |
| 📊 Rekap Harian | Dijalankan lewat `daily_report.py` (manual atau terjadwal) |

---

## 🛠️ Teknologi

- **Backend:** Python, Flask (Blueprints), Jinja2
- **Database:** SQLite
- **Data & ML:** pandas, scikit-learn (TF-IDF + Logistic Regression, K-Means), joblib
- **Frontend:** HTML, CSS, JavaScript, Chart.js, Font Awesome, Google Fonts (DM Sans & Playfair Display)
- **Integrasi:** Telegram Bot API (`requests`), Google Maps Embed
- **Konfigurasi:** python-dotenv (`.env`)

---

## 📁 Struktur Folder

```
Proyek Akhir_TravelSense/
├── app/
│   ├── app.py                  # Aplikasi utama Flask
│   ├── create_admin.py         # Membuat / menaikkan akun admin
│   ├── daily_report.py         # Rekap harian ke Telegram
│   ├── get_chat_id.py          # Mengambil chat ID Telegram admin
│   ├── test_bot.py             # Cek koneksi bot Telegram
│   ├── database/
│   │   └── db.py               # Koneksi & inisialisasi SQLite
│   ├── routes/
│   │   ├── auth.py             # Login, register, logout
│   │   ├── auth_required.py    # Decorator login_required & admin_required
│   │   ├── admin.py            # Panel admin
│   │   ├── chatbot.py          # Travel Assistant
│   │   ├── dashboard.py        # Dashboard analitik
│   │   └── reviews.py          # Kirim & hapus ulasan
│   ├── utils/
│   │   ├── sentiment.py        # Prediksi sentimen
│   │   ├── categories.py       # Kategori destinasi otomatis
│   │   └── telegram_bot.py     # Bot notifikasi Telegram
│   ├── templates/              # File HTML (Jinja2) + partials/ + admin/
│   └── static/                 # CSS, JavaScript, gambar
├── data/
│   └── clean/
│       ├── destinasi_clean.csv
│       └── ulasan_sentiment.csv
├── models/
│   ├── sentiment_logistic_regression.pkl
│   └── tfidf_vectorizer.pkl
├── notebooks/                  # Notebook preprocessing, training, clustering
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 Instalasi

### 1. Clone repository
```bash
git clone https://github.com/USERNAME/TravelSense.git
cd TravelSense
```

### 2. Buat & aktifkan virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install library
```bash
pip install -r requirements.txt
```
> Pastikan `requirements.txt` memuat: `flask`, `pandas`, `scikit-learn`, `joblib`, `python-dotenv`, `requests`.

### 4. Buat file `.env`
Lihat bagian [Konfigurasi .env](#-konfigurasi-env).

### 5. Jalankan aplikasi
```bash
cd app
python app.py
```
Buka **http://127.0.0.1:5000** di browser. Database `travelsense.db` dibuat otomatis saat pertama kali dijalankan.

---

## 🔐 Konfigurasi .env

Buat file `.env` di folder utama proyek (sejajar `README.md`) atau di dalam folder `app/`:

```env
SECRET_KEY=isi-dengan-kunci-acak
FLASK_DEBUG=1

TELEGRAM_BOT_TOKEN=
TELEGRAM_ADMIN_CHAT_ID=
TELEGRAM_SYNC=0
```

| Variabel | Keterangan |
|---|---|
| `SECRET_KEY` | Kunci rahasia session Flask. Buat dengan `python -c "import secrets; print(secrets.token_hex(32))"` |
| `FLASK_DEBUG` | `1` untuk pengembangan, `0` untuk presentasi/deploy |
| `TELEGRAM_BOT_TOKEN` | Token bot dari @BotFather (boleh kosong, web tetap jalan) |
| `TELEGRAM_ADMIN_CHAT_ID` | Chat ID admin dari `get_chat_id.py` |
| `TELEGRAM_SYNC` | `1` jika di-hosting di PythonAnywhere (kirim tanpa thread) |

> ⚠️ File `.env` **tidak boleh** di-upload ke GitHub, dan sudah tercantum di `.gitignore`.

---

## 👑 Membuat Akun Admin

```bash
cd app
python create_admin.py
```
Masukkan username, email, dan password. Jika email sudah terdaftar sebagai user, akun tersebut akan dinaikkan menjadi admin. Setelah login, admin otomatis diarahkan ke **/admin/dashboard**.

---

## 🤖 Bot Notifikasi Telegram (Scripting Language)

### Setup
1. Buka **@BotFather** di Telegram → kirim `/newbot` → salin **token**.
2. Isi `TELEGRAM_BOT_TOKEN` di `.env`.
3. Buka bot kamu lalu tekan **Start** (atau kirim pesan `halo`).
4. Ambil chat ID:
   ```bash
   python get_chat_id.py
   ```
   Salin hasilnya ke `TELEGRAM_ADMIN_CHAT_ID` di `.env`.
5. Cek koneksi:
   ```bash
   python test_bot.py
   ```
6. Jalankan ulang `python app.py`, dan notifikasi akan masuk otomatis.

### Rekap Harian
```bash
python daily_report.py --preview       # tampilkan isi rekap di terminal
python daily_report.py                 # kirim rekap sekarang
python daily_report.py --jadwal 20:00  # kirim otomatis setiap hari pukul 20:00
```
> Mode `--jadwal` berjalan selama terminalnya tetap terbuka.

### Konsep Scripting yang Diterapkan
| Konsep | Implementasi |
|---|---|
| HTTP request ke API eksternal | `requests.post()` ke Telegram Bot API |
| Event-driven (hook) | Fungsi `notify_*()` dipanggil saat register, ulasan, dan perubahan data |
| Threading | Notifikasi dikirim di background agar web tidak lambat |
| Environment variable | Token & chat ID disimpan di `.env` |
| Penjadwalan | `daily_report.py --jadwal` |
| Argumen command line | `--preview`, `--jadwal` (argparse) |
| Query SQL & agregasi data | Rekap user baru, ulasan, rata-rata rating, destinasi terpopuler |
| Error handling | Jika token kosong / internet mati, web tetap berjalan normal |

---

## 📊 Dataset & Model

- **`destinasi_clean.csv`**: data destinasi wisata DIY (nama, kabupaten/kota, koordinat, gambar).
- **`ulasan_sentiment.csv`**: ulasan wisata beserta rating, tanggal, label sentimen hasil prediksi, dan topik cluster K-Means.
- **Sentimen:** teks dipreprocessing (lowercase, hapus URL, tawa seperti "wkwk", karakter non-huruf, huruf berulang) → **TF-IDF** → **Logistic Regression** → label *Positive / Negative / Neutral*.
- **Fallback:** jika model gagal memprediksi, sentimen ditentukan dari rating (≥ 4 Positive, 3 Neutral, ≤ 2 Negative).
- **Clustering:** **K-Means** mengelompokkan ulasan ke dalam topik-topik pembahasan.
- **Kategori destinasi:** ditentukan otomatis dengan aturan kata kunci pada nama destinasi (`utils/categories.py`), dengan koreksi manual lewat `MANUAL_OVERRIDES`.

<!-- Isi dengan hasil evaluasi dari notebook kamu -->
| Metrik Model Sentimen | Nilai |
|---|---|
| Accuracy | _isi dari notebook_ |
| Precision / Recall / F1 | _isi dari notebook_ |

---

## 📝 Catatan & Keterbatasan

- Jumlah ulasan dataset dibatasi sekitar 4–5 ulasan per destinasi.
- Prediksi sentimen tidak selalu sesuai dengan isi ulasan karena keterbatasan data latih dan model.
- Kategori otomatis berbasis kata kunci, sehingga beberapa destinasi bisa masuk kategori yang kurang tepat.
- Data destinasi yang diubah admin disimpan langsung ke CSV (backup otomatis: `destinasi_clean.backup.csv`).
- Waktu "hari ini" pada rekap harian menggunakan zona **WIB (UTC+7)**.

---

## 👨‍💻 Pengembang

| Nama | NIM | Program Studi |
|---|---|---|
| Elfrina Maya prayela | 24051130009 | Teknologi Informasi / Universitas Negeri Yogyakarata |

---