# ============================================================
# GIKNOWLEDGE BUILDING 2025
# 04 - QUALITATIVE ANALYSIS
# ============================================================

# %% 1. IMPORT LIBRARIES

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import re

from pathlib import Path
from collections import Counter
from functools import lru_cache

from wordcloud import WordCloud

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
    CountVectorizer
)

from Sastrawi.Stemmer.StemmerFactory import (
    StemmerFactory
)

from Sastrawi.StopWordRemover.StopWordRemoverFactory import (
    StopWordRemoverFactory
)


# %% 2. DIRECTORY SETUP

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "output" / "qualitative"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# %% 3. LOAD DATA

df = pd.read_csv(
    DATA_DIR / "evaluasi_clean.csv"
)

df["response_id"] = range(1, len(df) + 1)

print("=" * 70)
print("QUALITATIVE ANALYSIS")
print("=" * 70)


# %% 4. INITIALIZE SASTRAWI

stemmer = StemmerFactory().create_stemmer()

stopword_factory = StopWordRemoverFactory()

stopwords = set(
    stopword_factory.get_stop_words()
)

custom_stopwords = {
    "gik",
    "giknowledge",
    "building",
    "program",
    "kegiatan",
    "saya",
    "aku",
    "kami",
    "nya",
    "yg",
    "dan",
    "atau",
    "untuk",
    "dengan",
    "dari",
    "agar",
    "lebih",
    "bisa",
    "semoga",
    "mungkin",
    "menurut",
    "terima",
    "kasih",
    "terimakasih",
    "kedepannya",
    "kedepan",
    "sangat",
    "juga",
    "sudah",
    "lagi"
}

stopwords.update(custom_stopwords)

# Mempertahankan kata negasi

stopwords.difference_update({
    "tidak",
    "kurang",
    "belum",
    "bukan",
    "jangan"
})


# %% 5. TEXT NORMALIZATION

def normalize_text(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    # Menghapus URL
    text = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        text
    )

    # Menghapus email
    text = re.sub(
        r"\S+@\S+",
        " ",
        text
    )

    # Menghapus mention
    text = re.sub(
        r"@\w+",
        " ",
        text
    )

    # Menyisakan huruf
    text = re.sub(
        r"[^a-z\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# %% 6. IDENTIFY NON-SUBSTANTIVE RESPONSES

empty_responses = {
    "",
    "tidak ada",
    "ga ada",
    "gak ada",
    "nggak ada",
    "tidak ada saran",
    "tidak ada kritik",
    "tidak ada kritik dan saran",
    "belum ada",
    "nihil",
    "none",
    "no",
    "na",
    "n a"
}


def is_substantive(text):

    normalized = normalize_text(text)

    return normalized not in empty_responses


# %% 7. STEMMING

@lru_cache(maxsize=30000)
def stem_word(word):

    return stemmer.stem(word)


def preprocess_text(text):

    text = normalize_text(text)

    if text in empty_responses:
        return ""

    tokens = text.split()

    tokens = [
        token
        for token in tokens
        if token not in stopwords
        and len(token) > 2
    ]

    tokens = [
        stem_word(token)
        for token in tokens
    ]

    return " ".join(tokens)


# %% 8. THEMATIC DICTIONARY

themes = {

    "Jadwal dan Durasi": [
        "jadwal",
        "waktu",
        "durasi",
        "jam",
        "bentrok",
        "terlambat",
        "molor",
        "singkat",
        "lama",
        "timing"
    ],

    "Materi dan Relevansi": [
        "materi",
        "topik",
        "kurikulum",
        "relevan",
        "mendalam",
        "pembahasan",
        "industri",
        "karier",
        "karir",
        "kompetensi",
        "skill"
    ],

    "Praktik dan Interaktivitas": [
        "praktik",
        "praktek",
        "simulasi",
        "interaktif",
        "diskusi",
        "studi kasus",
        "case study",
        "workshop",
        "project",
        "proyek",
        "hands on",
        "kunjungan"
    ],

    "Mentor dan Narasumber": [
        "mentor",
        "pemateri",
        "narasumber",
        "pembicara",
        "fasilitator",
        "praktisi",
        "pengajar"
    ],

    "Fasilitas dan Kenyamanan": [
        "fasilitas",
        "ruangan",
        "ruang",
        "kelas",
        "ac",
        "kursi",
        "wifi",
        "internet",
        "konsumsi",
        "snack",
        "makanan",
        "parkir"
    ],

    "Informasi dan Koordinasi": [
        "informasi",
        "info",
        "komunikasi",
        "koordinasi",
        "pengumuman",
        "panitia",
        "administrasi",
        "reminder",
        "pemberitahuan"
    ],

    "Networking dan Kolaborasi": [
        "networking",
        "relasi",
        "koneksi",
        "kolaborasi",
        "jejaring",
        "teman",
        "kelompok"
    ],

    "Keberlanjutan Program": [
        "lanjutan",
        "berkelanjutan",
        "dilanjutkan",
        "rutin",
        "batch",
        "periode",
        "diadakan kembali",
        "diadakan lagi",
        "berlanjut"
    ],

    "Kesempatan dan Pengembangan Karier": [
        "magang",
        "internship",
        "lowongan",
        "rekrutmen",
        "sertifikasi",
        "sertifikat",
        "portofolio",
        "portfolio",
        "cv",
        "interview"
    ]
}


# %% 9. THEMATIC CLASSIFICATION

def classify_theme(text):

    normalized = normalize_text(text)

    if normalized in empty_responses:
        return []

    detected = []

    for theme, keywords in themes.items():

        for keyword in keywords:

            pattern = (
                r"\b"
                + re.escape(keyword)
                + r"\b"
            )

            if re.search(pattern, normalized):

                detected.append(theme)

                break

    if not detected:
        return ["Lainnya / Perlu Review"]

    return detected


# %% 10. WORD FREQUENCY

def word_frequency(series, name):

    words = " ".join(
        series.dropna()
    ).split()

    frequency = Counter(words)

    result = pd.DataFrame(
        frequency.most_common(50),
        columns=["kata", "frekuensi"]
    )

    result.to_csv(
        OUTPUT_DIR / f"{name}_word_frequency.csv",
        index=False
    )

    print(f"\nTOP WORDS - {name.upper()}")
    print(result.head(15).to_string(index=False))

    return frequency


# %% 11. WORD CLOUD

def create_wordcloud(frequency, name):

    if not frequency:
        return

    cloud = WordCloud(
        width=1600,
        height=900,
        background_color="white",
        colormap="viridis",
        max_words=100,
        collocations=False,
        random_state=42
    ).generate_from_frequencies(frequency)

    cloud.to_file(
        str(OUTPUT_DIR / f"{name}_wordcloud.png")
    )


# %% 12. TF-IDF ANALYSIS

def tfidf_analysis(series, name):

    documents = [
        text
        for text in series.dropna()
        if text.strip()
    ]

    if len(documents) < 2:
        return

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_features=1000
    )

    try:

        matrix = vectorizer.fit_transform(
            documents
        )

    except ValueError:

        print(f"TF-IDF tidak tersedia untuk {name}")
        return

    scores = np.asarray(
        matrix.mean(axis=0)
    ).flatten()

    result = pd.DataFrame({
        "term": vectorizer.get_feature_names_out(),
        "tfidf_score": scores
    })

    result = result.sort_values(
        "tfidf_score",
        ascending=False
    )

    result.head(50).to_csv(
        OUTPUT_DIR / f"{name}_tfidf.csv",
        index=False
    )

    print(f"\nTOP TF-IDF - {name.upper()}")
    print(result.head(15).to_string(index=False))


# %% 13. BIGRAM ANALYSIS

def bigram_analysis(series, name):

    documents = [
        text
        for text in series.dropna()
        if text.strip()
    ]

    if len(documents) < 2:
        return

    vectorizer = CountVectorizer(
        ngram_range=(2, 2),
        min_df=2
    )

    try:

        matrix = vectorizer.fit_transform(
            documents
        )

    except ValueError:
        return

    counts = np.asarray(
        matrix.sum(axis=0)
    ).flatten()

    result = pd.DataFrame({
        "bigram": vectorizer.get_feature_names_out(),
        "frekuensi": counts
    })

    result = result.sort_values(
        "frekuensi",
        ascending=False
    )

    result.head(50).to_csv(
        OUTPUT_DIR / f"{name}_bigram.csv",
        index=False
    )


# %% 14. THEME SUMMARY

def theme_analysis(data, column, name):

    valid = data[
        data[column].apply(is_substantive)
    ].copy()

    valid["tema"] = valid[column].apply(
        classify_theme
    )

    exploded = valid.explode("tema")

    summary = (
        exploded["tema"]
        .value_counts()
        .rename_axis("tema")
        .reset_index(name="jumlah_responden")
    )

    summary["persentase"] = (
        summary["jumlah_responden"]
        / max(len(valid), 1) * 100
    ).round(2)

    summary["total_respons_substantif"] = len(valid)

    summary.to_csv(
        OUTPUT_DIR / f"{name}_theme_summary.csv",
        index=False,
        encoding="utf-8-sig"
    )

    top_three = summary[
        summary["tema"] != "Lainnya / Perlu Review"
    ].head(3)

    top_three.to_csv(
        OUTPUT_DIR / f"{name}_top_3_themes.csv",
        index=False
    )

    print("\n" + "=" * 60)
    print(f"TOP 3 THEMES - {name.upper()}")
    print("=" * 60)

    print(top_three.to_string(index=False))

    # Visualisasi tema

    chart = summary.sort_values(
        "jumlah_responden"
    )

    fig, ax = plt.subplots(figsize=(12, 7))

    bars = ax.barh(
        chart["tema"],
        chart["jumlah_responden"],
        color="#227B94"
    )

    ax.bar_label(
        bars,
        padding=4
    )

    ax.set_title(
        f"Distribusi Tema {name.replace('_', ' ').title()}"
    )

    ax.set_xlabel("Jumlah Responden")

    ax.margins(x=0.15)

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"{name}_themes.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    return summary


# %% 15. PROCESS TEXT DATA

text_columns = {
    "kritik_saran_clean": "kritik_saran",
    "harapan_clean": "harapan",
    "hal_terbaik_clean": "hal_terbaik",
    "manfaat_program_clean": "manfaat_program"
}


for column, name in text_columns.items():

    print(f"\nProcessing: {name}")

    df[f"{name}_processed"] = df[column].apply(
        preprocess_text
    )

    df[f"{name}_tema"] = df[column].apply(
        lambda x: "|".join(classify_theme(x))
    )

    df[f"{name}_substantif"] = df[column].apply(
        is_substantive
    )

    frequency = word_frequency(
        df[f"{name}_processed"],
        name
    )

    create_wordcloud(
        frequency,
        name
    )

    tfidf_analysis(
        df[f"{name}_processed"],
        name
    )

    bigram_analysis(
        df[f"{name}_processed"],
        name
    )

    theme_analysis(
        df,
        column,
        name
    )


# %% 16. COMBINED TOP THREE THEMES

combined_themes = []

for _, row in df.iterrows():

    criticism = classify_theme(
        row["kritik_saran_clean"]
    )

    hopes = classify_theme(
        row["harapan_clean"]
    )

    detected = set(criticism + hopes)

    detected.discard("Lainnya / Perlu Review")

    for theme in sorted(detected):

        combined_themes.append({
            "response_id": row["response_id"],
            "tema": theme
        })


combined_df = pd.DataFrame(
    combined_themes,
    columns=["response_id", "tema"]
)

combined_summary = (
    combined_df.groupby("tema")["response_id"]
    .nunique()
    .sort_values(ascending=False)
    .rename("jumlah_responden")
    .reset_index()
)

valid_combined = (
    df["kritik_saran_substantif"]
    | df["harapan_substantif"]
).sum()

combined_summary["persentase"] = (
    combined_summary["jumlah_responden"]
    / max(valid_combined, 1) * 100
).round(2)

combined_summary.to_csv(
    OUTPUT_DIR / "combined_theme_summary.csv",
    index=False
)

combined_summary.head(3).to_csv(
    OUTPUT_DIR / "combined_top_3_themes.csv",
    index=False
)

print("\nTOP THREE COMBINED THEMES")
print(combined_summary.head(3).to_string(index=False))


# %% 17. EXPORT FOR MANUAL VALIDATION

review_columns = [
    "response_id",
    "kritik_saran_clean",
    "kritik_saran_tema",
    "harapan_clean",
    "harapan_tema"
]

review = df[review_columns].copy()

review["tema_kritik_manual"] = ""
review["tema_harapan_manual"] = ""

review.to_csv(
    DATA_DIR / "manual_theme_review.csv",
    index=False,
    encoding="utf-8-sig"
)


# %% 18. EXPORT PROCESSED DATA

df.to_csv(
    DATA_DIR / "evaluasi_qualitative.csv",
    index=False,
    encoding="utf-8-sig"
)


print("\n" + "=" * 70)
print("QUALITATIVE ANALYSIS COMPLETED")
print(f"Output: {OUTPUT_DIR}")
print("=" * 70)