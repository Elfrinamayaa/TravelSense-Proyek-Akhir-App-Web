# =========================================================
# KATEGORI DESTINASI OTOMATIS
# ---------------------------------------------------------
# Dataset Sisparnas tidak punya kolom kategori, jadi
# kategori ditentukan dari kata kunci di nama destinasi.
#
# Aturan dicek dari ATAS ke BAWAH, kategori pertama yang
# cocok yang dipakai. Contoh: "Hutan Mangrove Pantai Pasir"
# masuk "Nature" (bukan "Beach") karena aturan mangrove
# dicek lebih dulu.
#
# Kalau ada destinasi yang kategorinya kurang tepat,
# tambahkan namanya di MANUAL_OVERRIDES.
# =========================================================

import re


# Urutan ini juga dipakai untuk urutan tombol filter
CATEGORIES = [
    {"key": "beach",     "label": "Beach",              "icon": "fa-umbrella-beach"},
    {"key": "nature",    "label": "Nature",             "icon": "fa-mountain-sun"},
    {"key": "heritage",  "label": "Culture & Heritage", "icon": "fa-landmark"},
    {"key": "museum",    "label": "Museum & Art",       "icon": "fa-palette"},
    {"key": "waterpark", "label": "Water Park",         "icon": "fa-person-swimming"},
    {"key": "adventure", "label": "Adventure",          "icon": "fa-person-hiking"},
    {"key": "village",   "label": "Village & Agro",     "icon": "fa-seedling"},
    {"key": "family",    "label": "Family & Recreation","icon": "fa-children"},
]

CATEGORY_BY_KEY = {item["key"]: item for item in CATEGORIES}

DEFAULT_CATEGORY = "family"


# Nama destinasi (huruf kecil) -> kategori.
# Untuk destinasi yang namanya tidak mengandung kata kunci jelas.
MANUAL_OVERRIDES = {
    "chocolate monggo": "family",
    "jnm bloc": "museum",
    "kedai kebun forum": "museum",
    "pasty": "family",
    "xt square jogja": "family",
    "teras kaca": "nature",
    "teras merapi": "nature",
    "hidden oasis": "nature",
    "nawang jagad": "family",
    "stonehenge": "family",
    "stone park": "family",
    "ratu boko": "heritage",
    "sendangsono": "heritage",
    "tirta taman sari": "waterpark",
    "dipowisata urban tourism": "village",
    "omah dolan": "village",
    "omah kecebong": "village",
    "jungwok blue ocean": "beach",
    "rangdo pondok bambu": "family",
    "lumbung mataraman bendung": "village",
    "lumbung mataraman kedungpoh": "village",
    "dewi gumi": "village",
    "watu goyang": "nature",
    "bumi watu obong": "nature",
    "blue lagoon": "nature",
    "hyatt regency golf": "family",
    "merapi golf yogyakarta": "family",
    'museum air "water for life" jogja bay waterpark': "waterpark",
    "museumku gerabah": "museum",
    "wisata seribu batu songgo langit": "nature",
    "kebun buah mangunan": "nature",
}


# (kategori, [kata kunci]) — dicek berurutan
RULES = [
    # Spesifik dulu supaya tidak salah tangkap kata umum
    ("museum",    ["museum", "gallery", "galeri", "art space", "art foundation",
                   "seni", "bentara budaya", "taman budaya", "omah budoyo",
                   "cemeti", "tirtodipuran link"]),
    ("heritage",  ["candi", "kraton", "keraton", "makam", "monumen", "memorial",
                   "taman sari", "gua maria", "goa maria", "puro", "benteng"]),
    ("waterpark", ["waterboom", "waterpark", "water park", "water byur",
                   "kolam renang", "kolam ratu", "umbul", "tirta"]),
    ("adventure", ["tubing", "jetski", "paralayang", "gondola", "kano",
                   "snorkeling", "surfing", "adventure", "lava", "offroad",
                   "rafting"]),
    ("nature",    ["mangrove"]),
    ("beach",     ["pantai", "beach"]),
    ("village",   ["desa wisata", "kampung wisata", "dolan deso", "agrowisata",
                   "agro wisata", "farm", "orchard", "kebun", "salak", "herbal",
                   "plasma nutfah", "farmer", "lumbung"]),
    ("nature",    ["air terjun", "curug", "goa", "gua", "bukit", "puncak",
                   "gunung", "hutan", "forest", "pinus", "kedung", "telaga",
                   "embung", "waduk", "kali", "sungai", "lembah", "valley",
                   "tebing", "watu", "geosite", "geoforest", "tahura", "dam",
                   "bendung", "jurang", "karst", "view", "sendang", "merapi",
                   "kleco", "suroloyo", "pule payung", "kalibiru", "kali biru",
                   "ekowisata", "wisata alam", "gumuk"]),
    ("family",    ["zoo", "park", "edupark", "taman", "studio", "pintar",
                   "flory", "exotarium", "satoloka", "village", "kids",
                   "golf", "square"]),
]


def _contains(name, keyword):
    # Cocokkan per kata supaya "kali" tidak cocok dengan "kaliurang"
    # tetapi frasa seperti "air terjun" tetap bisa.
    return re.search(r"(?<![a-z])" + re.escape(keyword) + r"(?![a-z])", name) is not None


def categorize(name):
    """Mengembalikan key kategori (mis. 'beach') dari nama destinasi."""

    clean = re.sub(r"\s+", " ", str(name or "")).strip().lower()

    if clean in MANUAL_OVERRIDES:
        return MANUAL_OVERRIDES[clean]

    for category, keywords in RULES:
        if any(_contains(clean, keyword) for keyword in keywords):
            return category

    return DEFAULT_CATEGORY


def category_info(key):
    """Label & ikon untuk ditampilkan di template."""

    return CATEGORY_BY_KEY.get(key, CATEGORY_BY_KEY[DEFAULT_CATEGORY])