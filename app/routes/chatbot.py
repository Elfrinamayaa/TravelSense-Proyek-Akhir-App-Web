from flask import Blueprint, request, jsonify
import pandas as pd
import os
import random
import re

from routes.auth_required import login_required

chatbot = Blueprint("chatbot", __name__)

# PATH DATASET

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "clean",
    "destinasi_clean.csv"
)

# LOAD DATASET

def load_destinations():

    if not os.path.exists(DATA_PATH):
        return pd.DataFrame()

    try:
        df = pd.read_csv(DATA_PATH)
        df = df.fillna("")

        return df

    except Exception as e:
        print("Error loading destination dataset:", e)
        return pd.DataFrame()

# NORMALISASI TEXT

def normalize_text(text):

    text = text.lower().strip()

    text = re.sub(r"[^\w\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text

# DESTINATION SEARCH

def search_destinations(
    df,
    keyword=None,
    region=None,
    limit=5
):

    if df.empty:
        return []

    filtered = df.copy()

    # FILTER REGION

    if region and "kabupaten_kota" in filtered.columns:

        filtered = filtered[
            filtered["kabupaten_kota"]
            .astype(str)
            .str.contains(
                region,
                case=False,
                na=False
            )
        ]

    # FILTER KEYWORD

    if keyword:

        searchable_columns = [
            col for col in [
                "nama_destinasi",
                "kabupaten_kota"
            ]
            if col in filtered.columns
        ]

        if searchable_columns:

            mask = filtered[
                searchable_columns
            ].astype(str).apply(
                lambda row: row.str.contains(
                    keyword,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            filtered = filtered[mask]

    # RESULT

    if filtered.empty:
        return []

    return filtered.head(limit).to_dict(
        orient="records"
    )

# FORMAT DESTINATION

def format_destinations(destinations):

    if not destinations:
        return ""

    result = []

    for item in destinations:

        name = item.get(
            "nama_destinasi",
            "Destinasi wisata"
        )

        region = item.get(
            "kabupaten_kota",
            ""
        )

        if region:
            result.append(
                f"• {name} ({region})"
            )
        else:
            result.append(
                f"• {name}"
            )

    return "\n".join(result)

# REGION DETECTION

REGIONS = [
    "kulon progo",
    "gunungkidul",
    "gunung kidul",
    "kota yogyakarta",
    "yogyakarta",
    "sleman",
    "bantul"
]


def detect_region(text):

    for region in REGIONS:

        if region in text:

            if region == "gunung kidul":
                return "gunungkidul"

            return region

    return None

# INTENT DETECTION

def detect_intent(text):

    # SAPAAN
    greeting_words = [
        "halo",
        "hai",
        "hello",
        "hi",
        "hey",
        "selamat pagi",
        "selamat siang",
        "selamat sore",
        "selamat malam"
    ]

    if any(word in text for word in greeting_words):
        return "greeting"

    # IDENTITAS BOT
    identity_words = [
        "kamu siapa",
        "siapa kamu",
        "tentang kamu",
        "apa itu travelsense",
        "travel assistant"
    ]

    if any(word in text for word in identity_words):
        return "identity"

    # TERIMA KASIH
    thanks_words = [
        "terima kasih",
        "makasih",
        "thanks",
        "thank you",
        "thx"
    ]

    if any(word in text for word in thanks_words):
        return "thanks"

    # PERPISAHAN
    goodbye_words = [
        "dadah",
        "bye",
        "sampai jumpa",
        "selamat tinggal"
    ]

    if any(word in text for word in goodbye_words):
        return "goodbye"

    # BANTUAN
    help_words = [
        "bisa apa",
        "bantu apa",
        "fitur",
        "cara menggunakan",
        "cara pakai",
        "help"
    ]

    if any(word in text for word in help_words):
        return "help"

    # KULINER
    food_words = [
        "kuliner",
        "makanan",
        "makan",
        "restoran",
        "warung",
        "cafe",
        "kafe",
        "jajan"
    ]

    if any(word in text for word in food_words):
        return "culinary"

    # PANTAI
    beach_words = [
        "pantai",
        "laut",
        "ombak",
        "sunset",
        "sunrise",
        "pasir",
        "pesisir"
    ]

    if any(word in text for word in beach_words):
        return "beach"

    # BUDAYA DAN SEJARAH
    culture_words = [
        "budaya",
        "sejarah",
        "museum",
        "candi",
        "keraton",
        "heritage",
        "tradisional",
        "bersejarah"
    ]

    if any(word in text for word in culture_words):
        return "culture"

    # PETUALANGAN
    adventure_words = [
        "adventure",
        "petualangan",
        "menantang",
        "camping",
        "hiking",
        "tracking",
        "trekking",
        "pendakian"
    ]

    if any(word in text for word in adventure_words):
        return "adventure"

    # ALAM
    nature_words = [
        "alam",
        "healing",
        "refreshing",
        "refresh",
        "menenangkan",
        "tenang",
        "sejuk",
        "hutan",
        "gunung",
        "air terjun",
        "pemandangan",
        "hijau",
        "relax",
        "relaksasi",
        "sunyi"
    ]

    if any(word in text for word in nature_words):
        return "nature"

    # FOTO
    photo_words = [
        "foto",
        "fotografi",
        "instagram",
        "instagramable",
        "aesthetic",
        "estetik",
        "hunting foto",
        "spot foto"
    ]

    if any(word in text for word in photo_words):
        return "photo"

    # KELUARGA
    family_words = [
        "keluarga",
        "family",
        "anak",
        "anak anak",
        "ortu",
        "orang tua"
    ]

    if any(word in text for word in family_words):
        return "family"

    # PASANGAN
    romantic_words = [
        "pacar",
        "pasangan",
        "date",
        "dating",
        "romantis",
        "romantisme",
        "berdua"
    ]

    if any(word in text for word in romantic_words):
        return "romantic"

    # BUDGET
    budget_words = [
        "murah",
        "gratis",
        "low budget",
        "hemat",
        "budget",
        "terjangkau",
        "minim biaya"
    ]

    if any(word in text for word in budget_words):
        return "budget"

    # ITINERARY
    itinerary_words = [
        "itinerary",
        "jadwal",
        "rencana perjalanan",
        "susun perjalanan",
        "berapa hari",
        "sehari",
        "2 hari",
        "3 hari"
    ]

    if any(word in text for word in itinerary_words):
        return "itinerary"

    # REKOMENDASI
    recommendation_words = [
        "rekomendasi",
        "wisata",
        "liburan",
        "jalan jalan",
        "destinasi",
        "tempat",
        "travel",
        "travelling",
        "traveling"
    ]

    if any(word in text for word in recommendation_words):
        return "recommendation"

    return "unknown"

# RESPONSES

def generate_response(message):

    df = load_destinations()

    text = normalize_text(message)

    region = detect_region(text)

    intent = detect_intent(text)

    # GREETING

    if intent == "greeting":

        responses = [
            "Halo! 👋 Selamat datang di TravelSense. Mau menjelajahi Jogja ke mana hari ini?",
            "Hai, traveler! ✨ Lagi merencanakan liburan ke Yogyakarta? Aku siap bantu mencari tempat menarik!",
            "Halo! Senang bisa menemani perjalananmu. Kamu lagi ingin wisata alam, pantai, budaya, atau sekadar jalan-jalan santai?"
        ]

        return random.choice(responses)

    # IDENTITY

    if intent == "identity":

        return (
            "Aku Travel Assistant dari TravelSense! 👋\n\n"
            "Aku siap membantu kamu menjelajahi Yogyakarta "
            "dan menemukan destinasi wisata sesuai keinginanmu.\n\n"
            "Kamu bisa meminta rekomendasi wisata, mencari "
            "destinasi berdasarkan daerah, atau menentukan "
            "tempat berdasarkan aktivitas yang kamu suka."
        )

    # HELP

    if intent == "help":

        return (
            "Tentu! ✨ Aku bisa membantu kamu mencari "
            "inspirasi perjalanan di Yogyakarta.\n\n"
            "Kamu bisa bertanya tentang:\n\n"
            "🌿 Wisata alam dan tempat healing\n"
            "🌊 Pantai dan sunset\n"
            "🏛️ Wisata budaya dan sejarah\n"
            "⛰️ Petualangan\n"
            "📸 Tempat yang bagus untuk foto\n"
            "💕 Tempat jalan bersama pasangan\n"
            "👨‍👩‍👧 Wisata keluarga\n"
            "📍 Destinasi berdasarkan daerah\n"
            "💰 Pilihan wisata hemat\n\n"
            "Coba ceritakan suasana liburan yang kamu inginkan!"
        )

    # THANKS

    if intent == "thanks":

        responses = [
            "Sama-sama! 💙 Semoga perjalananmu di Jogja menyenangkan!",
            "Senang bisa membantu! Jangan lupa menikmati perjalananmu ya. ✨",
            "Sama-sama, traveler! Semoga kamu menemukan tempat yang seru untuk dikunjungi."
        ]

        return random.choice(responses)

    # GOODBYE

    if intent == "goodbye":

        return (
            "Sampai jumpa, traveler! 👋 "
            "Semoga perjalananmu menyenangkan dan penuh cerita. "
            "Jangan lupa mampir lagi ke TravelSense!"
        )

    # REGION SEARCH

    if region:

        recommendations = search_destinations(
            df,
            region=region,
            limit=5
        )

        if recommendations:

            result = format_destinations(
                recommendations
            )

            return (
                f"📍 Ini beberapa destinasi yang bisa "
                f"kamu kunjungi di {region.title()}:\n\n"
                f"{result}\n\n"
                "Kamu ingin mencari wisata alam, budaya, "
                "atau tempat yang cocok untuk aktivitas tertentu?"
            )

        return (
            f"Sepertinya aku belum menemukan data destinasi "
            f"untuk {region.title()}.\n\n"
            "Coba pilih daerah lain seperti Sleman, Bantul, "
            "Kulon Progo, Gunungkidul, atau Kota Yogyakarta."
        )

    # BEACH

    if intent == "beach":

        recommendations = search_destinations(
            df,
            keyword="pantai",
            limit=5
        )

        if recommendations:

            result = format_destinations(
                recommendations
            )

            return (
                "🌊 Kalau kamu ingin menikmati suasana pantai, "
                "ini beberapa destinasi yang bisa kamu cek:\n\n"
                f"{result}\n\n"
                "Kamu lebih suka pantai yang tenang, "
                "pemandangan sunset, atau tempat yang cocok untuk foto?"
            )

        return (
            "🌊 Yogyakarta punya banyak kawasan pantai yang menarik.\n\n"
            "Kamu lebih suka pantai untuk menikmati sunset, "
            "bersantai, bermain air, atau hunting foto?"
        )

    # CULTURE

    if intent == "culture":

        recommendations = search_destinations(
            df,
            keyword="budaya",
            limit=5
        )

        if recommendations:

            result = format_destinations(
                recommendations
            )

            return (
                "🏛️ Kalau kamu tertarik dengan budaya dan sejarah "
                "Yogyakarta, coba lihat beberapa destinasi ini:\n\n"
                f"{result}\n\n"
                "Kamu lebih tertarik dengan candi, museum, "
                "keraton, atau suasana kota lama?"
            )

        return (
            "🏛️ Yogyakarta punya banyak tempat menarik "
            "untuk mengenal sejarah dan budaya.\n\n"
            "Kamu lebih tertarik mengunjungi candi, museum, "
            "keraton, atau melihat tradisi lokal?"
        )

    # ADVENTURE

    if intent == "adventure":

        recommendations = search_destinations(
            df,
            keyword="gunung",
            limit=5
        )

        if recommendations:

            result = format_destinations(
                recommendations
            )

            return (
                "⛰️ Kalau kamu suka petualangan, "
                "Yogyakarta punya banyak tempat menarik!\n\n"
                f"{result}\n\n"
                "Kamu lebih suka petualangan ringan, trekking, "
                "camping, atau aktivitas yang lebih menantang?"
            )

        return (
            "⛰️ Wah, suka petualangan ya!\n\n"
            "Kamu lebih tertarik trekking, camping, "
            "menjelajahi alam, atau aktivitas yang memacu adrenalin?"
        )

    # NATURE / HEALING

    if intent == "nature":

        recommendations = search_destinations(
            df,
            keyword="alam",
            limit=5
        )

        if recommendations:

            result = format_destinations(
                recommendations
            )

            return (
                "🌿 Kalau kamu sedang ingin healing atau "
                "menikmati suasana yang lebih tenang, "
                "wisata alam bisa jadi pilihan.\n\n"
                f"{result}\n\n"
                "Kamu lebih suka udara sejuk, pemandangan hijau, "
                "air terjun, atau suasana yang jauh dari keramaian?"
            )

        return (
            "🌿 Kalau lagi ingin refreshing, "
            "wisata alam bisa menjadi pilihan yang menyenangkan.\n\n"
            "Kamu lebih suka hutan, pegunungan, air terjun, "
            "atau tempat dengan pemandangan terbuka?"
        )

    # PHOTO SPOTS

    if intent == "photo":

        recommendations = search_destinations(
            df,
            keyword="",
            limit=5
        )

        if recommendations:

            result = format_destinations(
                recommendations
            )

            return (
                "📸 Lagi mencari tempat yang menarik untuk foto?\n\n"
                "Ini beberapa destinasi yang bisa kamu jadikan inspirasi:\n\n"
                f"{result}\n\n"
                "Kamu lebih suka foto alam, bangunan unik, "
                "sunset, atau tempat dengan nuansa aesthetic?"
            )

        return (
            "📸 Kamu suka hunting foto ya!\n\n"
            "Kamu lebih suka spot alam, bangunan unik, "
            "pantai, atau tempat yang aesthetic?"
        )

    # =====================================================
    # FAMILY
    # =====================================================

    if intent == "family":

        return (
            "👨‍👩‍👧 Liburan bersama keluarga memang paling menyenangkan!\n\n"
            "Aku bisa bantu mencari destinasi yang cocok "
            "untuk dinikmati bersama.\n\n"
            "Kamu bepergian bersama anak kecil, remaja, "
            "atau keluarga dewasa? Biar rekomendasinya "
            "lebih sesuai."
        )

    # =====================================================
    # ROMANTIC
    # =====================================================

    if intent == "romantic":

        return (
            "💕 Wah, mau jalan berdua nih!\n\n"
            "Kamu bisa memilih suasana yang romantis, "
            "menikmati pemandangan, mencari tempat foto, "
            "atau sekadar jalan santai bersama.\n\n"
            "Kalian lebih suka suasana alam, pantai saat sunset, "
            "atau tempat yang nyaman untuk quality time?"
        )

    # =====================================================
    # CULINARY
    # =====================================================

    if intent == "culinary":

        return (
            "🍜 Wisata kuliner Jogja memang menarik untuk dijelajahi!\n\n"
            "Kamu sedang mencari makanan tradisional, "
            "jajanan khas Jogja, tempat nongkrong, "
            "atau cafe dengan suasana yang nyaman?\n\n"
            "Ceritakan seleramu, biar aku bisa membantu "
            "memberikan inspirasi."
        )

    # =====================================================
    # BUDGET
    # =====================================================

    if intent == "budget":

        return (
            "💰 Mau liburan hemat? Bisa banget!\n\n"
            "Kita bisa mencari destinasi yang tidak membutuhkan "
            "banyak biaya dan menyusun perjalanan agar lebih efisien.\n\n"
            "Kamu ingin wisata alam, pantai, atau jalan-jalan "
            "di sekitar pusat Yogyakarta?"
        )

    # =====================================================
    # ITINERARY
    # =====================================================

    if intent == "itinerary":

        return (
            "🗺️ Aku bisa membantu memberikan gambaran "
            "rencana perjalananmu di Yogyakarta.\n\n"
            "Contoh perjalanan singkat:\n\n"
            "☀️ Pagi — Mengunjungi destinasi utama\n"
            "🍜 Siang — Istirahat dan menikmati kuliner\n"
            "🌿 Sore — Menjelajahi destinasi berikutnya\n"
            "🌅 Menjelang malam — Menikmati suasana Jogja\n\n"
            "Kamu berencana liburan berapa hari dan "
            "ingin lebih banyak wisata alam, budaya, atau kuliner?"
        )

    # =====================================================
    # GENERAL RECOMMENDATION
    # =====================================================

    if intent == "recommendation":

        if not df.empty:

            recommendations = df.head(5).to_dict(
                orient="records"
            )

            result = format_destinations(
                recommendations
            )

            return (
                "✨ Ada banyak tempat menarik di Yogyakarta "
                "yang bisa kamu kunjungi!\n\n"
                f"{result}\n\n"
                "Kamu ingin rekomendasi yang lebih spesifik? "
                "Misalnya wisata alam, pantai, budaya, "
                "tempat foto, atau destinasi yang dekat dengan lokasi tertentu."
            )

        return (
            "✨ Aku siap membantu menemukan destinasi "
            "menarik di Yogyakarta!\n\n"
            "Kamu lebih tertarik wisata alam, pantai, "
            "budaya, kuliner, atau petualangan?"
        )

    # =====================================================
    # UNKNOWN / FALLBACK
    # =====================================================

    fallback_responses = [

        (
            "Hmm, aku ingin memastikan rekomendasinya sesuai "
            "dengan yang kamu cari. 😊\n\n"
            "Kamu sedang ingin liburan santai, mencari "
            "petualangan, menikmati alam, atau menjelajahi budaya Jogja?"
        ),

        (
            "Aku siap bantu kamu menjelajahi Jogja! ✨\n\n"
            "Coba ceritakan sedikit, kamu ingin pergi "
            "ke tempat seperti apa? Suasana sejuk, pantai, "
            "tempat berfoto, atau wisata sejarah?"
        ),

        (
            "Boleh ceritakan lebih lanjut? 😊\n\n"
            "Aku bisa membantu mencari inspirasi wisata, "
            "menentukan lokasi, atau memilih destinasi "
            "sesuai suasana yang kamu inginkan."
        )

    ]

    return random.choice(fallback_responses)


# =========================================================
# CHAT API - LOGIN PROTECTED
# =========================================================

@chatbot.route("/chat", methods=["POST"])
@login_required
def chat():

    data = request.get_json(silent=True) or {}

    message = data.get(
        "message",
        ""
    ).strip()

    if not message:

        return jsonify({
            "response": "Yuk, ceritakan destinasi atau perjalanan yang ingin kamu cari! 😊"
        })

    try:

        response = generate_response(message)

        return jsonify({
            "response": response
        })

    except Exception as e:

        print("Chatbot error:", e)

        return jsonify({
            "response": (
                "Maaf, sepertinya aku mengalami sedikit kendala. "
                "Coba tanyakan kembali ya! 😊"
            )
        }), 500