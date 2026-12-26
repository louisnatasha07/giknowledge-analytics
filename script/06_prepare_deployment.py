# ============================================================
# GIKNOWLEDGE BUILDING 2025
# 06 - PREPARE DEPLOYMENT DATA
# ============================================================

import sys
import gzip
import base64

import pandas as pd

from pathlib import Path


# ============================================================
# 1. DIRECTORY CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(BASE_DIR))

from utils.revisi import channels

from utils.institusi import normalisasi_institusi

DATA_DIR = BASE_DIR / "data" / "processed"

print("=" * 70)
print("PREPARING DEPLOYMENT DATA")
print("=" * 70)


# ============================================================
# 2. LOAD DATA
# ============================================================

applicants = pd.read_csv(
    DATA_DIR / "pendaftar_eda.csv"
)

participants = pd.read_csv(
    DATA_DIR / "peserta_eda.csv"
)

evaluation = pd.read_csv(
    DATA_DIR / "evaluasi_mixed_methods.csv"
)


# ============================================================
# 3. COMMON DEMOGRAPHIC COLUMNS
# ============================================================

for frame in (applicants, participants):
    frame["universitas"] = normalisasi_institusi(frame["universitas"])

common_columns = [

    "universitas",

    "jenis_kelamin",

    "fakultas",

    "program_studi",

    "estimasi_angkatan",

    "status"
]


# ============================================================
# 4. PREPARE APPLICANT DATA
# ============================================================

channel_flags = channels(
    applicants["sumber_informasi"]
)

applicants = applicants[

    common_columns + [

        "timestamp",

        "hari",

        "jam",

        "jenjang"
    ]

].copy()


# Menghilangkan detail menit dan detik

applicants["timestamp"] = (

    pd.to_datetime(
        applicants["timestamp"]
    )

    .dt.floor("h")
)


# Menggunakan kategori kanal informasi

applicants["sumber_informasi"] = (

    channel_flags.apply(

        lambda row: "|".join(
            row.index[row]
        ),

        axis=1
    )
)


# ============================================================
# 5. PREPARE PARTICIPANT DATA
# ============================================================

participants = participants[

    common_columns + [

        "semester_original"
    ]

].copy()


# ============================================================
# 6. PREPARE EVALUATION DATA
# ============================================================

evaluation_columns = [

    "kepuasan_mentor",

    "metode_pembelajaran",

    "kepuasan_metode",

    "kepuasan_materi",

    "kesesuaian_materi",

    "relevansi_karier",

    "kepercayaan_diri",

    "dampak_program",

    "jadwal_durasi",

    "kepuasan_fasilitas",

    "kepuasan_tim_gik",

    "rekomendasi",

    "rata_rata_kepuasan",

    "kategori_kepuasan"
]


additional_columns = [

    column

    for column in evaluation.columns

    if column.endswith(

        (
            "_score",
            "_tema",
            "_processed"
        )
    )
]


evaluation = evaluation[

    evaluation_columns
    + additional_columns

].copy()


# ============================================================
# 7. STANDARDIZE LEARNING METHODS
# ============================================================

allowed_methods = [

    "Diskusi",

    "Ceramah",

    "Kegiatan interaktif",

    "Praktik dan simulasi",

    "Kunjungan lapangan"
]


evaluation["metode_pembelajaran"] = (

    evaluation["metode_pembelajaran"]

    .where(

        evaluation["metode_pembelajaran"]
        .isin(allowed_methods),

        "Lainnya"
    )
)


# ============================================================
# 8. RESTRICT QUALITATIVE KEYWORDS
# ============================================================

allowed_words = {

    "materi",
    "waktu",
    "mentor",
    "kelas",
    "praktik",
    "diskusi",
    "sesi",
    "topik",
    "fasilitas",
    "industri",
    "kerja",
    "jadwal",
    "proyek",
    "simulasi",
    "interaktif",
    "tim",
    "metode",
    "karier",
    "durasi",
    "informasi",
    "komunikasi",
    "studi",
    "kasus"
}


processed_columns = [

    column

    for column in evaluation.columns

    if column.endswith("_processed")
]


for column in processed_columns:

    evaluation[column] = (

        evaluation[column]

        .fillna("")

        .map(

            lambda text: " ".join(

                sorted(

                    allowed_words.intersection(
                        text.split()
                    )
                )
            )
        )
    )


# ============================================================
# 9. DATA VALIDATION
# ============================================================

print("\nDEPLOYMENT DATA SUMMARY")

print(
    f"Applicants   : {len(applicants)} rows"
)

print(
    f"Participants : {len(participants)} rows"
)

print(
    f"Evaluation   : {len(evaluation)} rows"
)

print("\nApplicant columns:")

print(applicants.columns.tolist())

print("\nParticipant columns:")

print(participants.columns.tolist())

print("\nEvaluation columns:")

print(evaluation.columns.tolist())


# ============================================================
# 10. COMPRESS DATA
# ============================================================

datasets = {

    "a": applicants,

    "p": participants,

    "e": evaluation
}


lines = ["[gik]"]


for key, df in datasets.items():

    # Mengacak urutan baris

    shuffled = df.sample(
        frac=1
    )

    # Mengubah dataframe menjadi CSV

    raw_data = shuffled.to_csv(
        index=False
    ).encode("utf-8")

    # Kompresi data

    compressed = gzip.compress(
        raw_data
    )

    # Encoding agar dapat disimpan dalam TOML

    encoded = base64.b64encode(
        compressed
    ).decode("utf-8")

    lines.append(
        f'{key} = "{encoded}"'
    )


# ============================================================
# 11. EXPORT DEPLOYMENT CONFIGURATION
# ============================================================

output_file = DATA_DIR / "deployment.toml"

output_file.write_text(

    "\n".join(lines),

    encoding="utf-8"
)


# ============================================================
# 12. FINAL SUMMARY
# ============================================================

print("\n" + "=" * 70)

print("DEPLOYMENT DATA PREPARATION COMPLETED")

print("=" * 70)

print(f"\nOutput: {output_file}")

print(
    f"File Size: "
    f"{output_file.stat().st_size / 1024:.2f} KB"
)

print("\nIMPORTANT:")

print("Do not upload deployment.toml to GitHub.")

print("Use this file only for Streamlit Secrets.")

print("=" * 70)