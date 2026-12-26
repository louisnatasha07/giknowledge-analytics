# ============================================================
# GIKNOWLEDGE BUILDING 2025
# 01 - DATA UNDERSTANDING & DATA CLEANING
# ============================================================

# %% 1. IMPORT LIBRARIES

import pandas as pd
import numpy as np
import re

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.institusi import normalisasi_institusi


# Konfigurasi tampilan pandas
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 60)
pd.set_option("display.width", 150)


# %% 2. SETUP DIRECTORY

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

FILE_PATH = RAW_DIR / "MASTER DATA - GIKNOWLEDGE BUILDING 2025.xlsx"

if not FILE_PATH.exists():
    raise FileNotFoundError(f"File tidak ditemukan: {FILE_PATH}")

print("=" * 70)
print("GIKNOWLEDGE BUILDING 2025 - DATA CLEANING")
print("=" * 70)


# %% 3. LOAD DATASET

with pd.ExcelFile(FILE_PATH, engine="openpyxl") as xls:

    print("\nAvailable sheets:")
    print(xls.sheet_names)

    df_pendaftar = pd.read_excel(
        xls,
        sheet_name="DATA PENDAFTAR"
    )

    df_peserta = pd.read_excel(
        xls,
        sheet_name="DATA PESERTA"
    )

    df_evaluasi = pd.read_excel(
        xls,
        sheet_name="SURVEI EVALUASI PROGRAM"
    )


datasets = {
    "Pendaftar": df_pendaftar,
    "Peserta": df_peserta,
    "Evaluasi": df_evaluasi
}


# %% 4. DATA UNDERSTANDING

print("\n" + "=" * 70)
print("DATA UNDERSTANDING")
print("=" * 70)

for name, df in datasets.items():

    print(f"\nDataset: {name}")
    print(f"Total Rows    : {df.shape[0]}")
    print(f"Total Columns : {df.shape[1]}")

    print("\nColumn Names:")

    for i, column in enumerate(df.columns, start=1):
        print(f"{i}. {column}")

    print("\nData Information:")
    df.info()

    print("-" * 70)


# %% 5. DATA QUALITY ASSESSMENT

def data_quality_check(df):

    summary = pd.DataFrame({
        "Data Type": df.dtypes,
        "Non Null": df.notna().sum(),
        "Missing Values": df.isna().sum(),
        "Missing (%)": (df.isna().mean() * 100).round(2),
        "Unique Values": df.nunique()
    })

    return summary


for name, df in datasets.items():

    print("\n" + "=" * 70)
    print(f"DATA QUALITY ASSESSMENT - {name.upper()}")
    print("=" * 70)

    print(data_quality_check(df).to_string())


# %% 6. CHECK DUPLICATE & EMPTY ROWS

print("\n" + "=" * 70)
print("DUPLICATE AND EMPTY ROWS")
print("=" * 70)

for name, df in datasets.items():

    print(f"\nDataset: {name}")
    print(f"Total Rows      : {len(df)}")
    print(f"Duplicate Rows  : {df.duplicated().sum()}")
    print(f"Empty Rows      : {df.isna().all(axis=1).sum()}")

    print("-" * 40)


# %% 7. CREATE DATA COPY

# Menjaga dataframe asli untuk kebutuhan validasi

pendaftar = df_pendaftar.copy()
peserta = df_peserta.copy()
evaluasi = df_evaluasi.copy()


# %% 8. STANDARDIZE COLUMN NAMES

# Validasi struktur kolom sebelum melakukan rename

expected_pendaftar = [
    "Timestamp",
    "Asal Instansi",
    "Jenis kelamin",
    "Fakultas/sekolah asal",
    "Prodi asal",
    "Semester kuliah",
    "Jenjang pendidikan asal",
    "Dari mana",
    "Apa yang membuatmu"
]

expected_peserta = [
    "Jenis Kelamin",
    "Fakultas/Sekolah Asal",
    "Prodi Asal",
    "Semester",
    "Asal Instansi"
]


def validate_columns(df, expected, dataset_name):

    if len(df.columns) != len(expected):
        raise ValueError(
            f"Jumlah kolom {dataset_name} tidak sesuai."
        )

    for actual, prefix in zip(df.columns, expected):

        if not str(actual).strip().lower().startswith(prefix.lower()):
            raise ValueError(
                f"Kolom {dataset_name} tidak sesuai: {actual}"
            )


validate_columns(
    pendaftar,
    expected_pendaftar,
    "Pendaftar"
)

validate_columns(
    peserta,
    expected_peserta,
    "Peserta"
)

validate_columns(
    evaluasi,
    [f"5.{i}." for i in range(1, 23)],
    "Evaluasi"
)


# Rename kolom pendaftar

pendaftar.columns = [
    "timestamp",
    "universitas",
    "jenis_kelamin",
    "fakultas",
    "program_studi",
    "semester",
    "jenjang",
    "sumber_informasi",
    "motivasi"
]


# Rename kolom peserta

peserta.columns = [
    "jenis_kelamin",
    "fakultas",
    "program_studi",
    "semester",
    "universitas"
]


# Rename kolom evaluasi

evaluasi.columns = [
    "kepuasan_mentor",
    "alasan_tidak_puas_mentor",
    "metode_pembelajaran",
    "kepuasan_metode",
    "kepuasan_materi",
    "alasan_tidak_puas_materi",
    "kesesuaian_materi",
    "relevansi_karier",
    "kepercayaan_diri",
    "dampak_program",
    "jadwal_durasi",
    "kepuasan_fasilitas",
    "alasan_tidak_puas_fasilitas",
    "kepuasan_tim_gik",
    "alasan_tidak_puas_tim_gik",
    "manfaat_program",
    "hal_terbaik",
    "harapan",
    "rekomendasi",
    "alasan_rekomendasi",
    "pengalaman_berkesan",
    "kritik_saran"
]


# %% 9. BASIC TEXT CLEANING

def clean_text(value):

    if pd.isna(value):
        return pd.NA

    if isinstance(value, str):

        # Menghapus spasi awal dan akhir
        value = value.strip()

        # Menghapus spasi berlebih
        value = re.sub(r"\s+", " ", value)

        # Mengubah string kosong menjadi missing value
        if value == "":
            return pd.NA

    return value


def clean_dataframe(df):

    df = df.copy()

    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:
        df[column] = df[column].map(clean_text)

    return df


pendaftar = clean_dataframe(pendaftar)
peserta = clean_dataframe(peserta)
evaluasi = clean_dataframe(evaluasi)


# %% 10. REMOVE COMPLETELY EMPTY ROWS

pendaftar = pendaftar.dropna(how="all").reset_index(drop=True)
peserta = peserta.dropna(how="all").reset_index(drop=True)
evaluasi = evaluasi.dropna(how="all").reset_index(drop=True)

print("\nTotal rows setelah menghapus baris kosong:")

print(f"Pendaftar : {len(pendaftar)}")
print(f"Peserta   : {len(peserta)}")
print(f"Evaluasi  : {len(evaluasi)}")


# %% 11. CHECK UNIQUE VALUES

def check_unique_values(df, columns):

    for column in columns:

        print("\n" + "-" * 60)
        print(f"Column: {column}")
        print("-" * 60)

        print(df[column].value_counts(dropna=False).to_string())


print("\nUNIQUE VALUES - PENDAFTAR")

check_unique_values(
    pendaftar,
    [
        "universitas",
        "jenis_kelamin",
        "semester",
        "jenjang",
        "sumber_informasi"
    ]
)


print("\nUNIQUE VALUES - PESERTA")

check_unique_values(
    peserta,
    [
        "universitas",
        "jenis_kelamin",
        "semester"
    ]
)


# %% 12. STANDARDIZE UNIVERSITY NAMES

university_mapping = {

    "ugm": "Universitas Gadjah Mada",
    "universitas gadjah mada": "Universitas Gadjah Mada",
    "universitas gajah mada": "Universitas Gadjah Mada",

    "uny": "Universitas Negeri Yogyakarta",
    "universitas negeri yogyakarta":
        "Universitas Negeri Yogyakarta",

    "uad": "Universitas Ahmad Dahlan",
    "universitas ahmad dahlan":
        "Universitas Ahmad Dahlan",
    "universitas ahmad dachlan":
        "Universitas Ahmad Dahlan",

    "uty": "Universitas Teknologi Yogyakarta",
    "universitas teknologi yogyakarta":
        "Universitas Teknologi Yogyakarta",

    "uii": "Universitas Islam Indonesia",
    "universitas islam indonesia":
        "Universitas Islam Indonesia",

    "umy": "Universitas Muhammadiyah Yogyakarta",
    "universitas muhammadiyah yogyakarta":
        "Universitas Muhammadiyah Yogyakarta",

    "utdi": "Universitas Teknologi Digital Indonesia",
    "universitas teknologi digital indonesia":
        "Universitas Teknologi Digital Indonesia",

    "upn veteran yogyakarta":
        "UPN Veteran Yogyakarta",

    "universitas pembangunan nasional veteran yogyakarta":
        "UPN Veteran Yogyakarta",

    "uin sunan kalijaga":
        "UIN Sunan Kalijaga Yogyakarta",

    "uin sunan kalijaga yogyakarta":
        "UIN Sunan Kalijaga Yogyakarta"
}


def standardize_university(value):

    if pd.isna(value):
        return pd.NA

    key = str(value).strip().casefold()

    return university_mapping.get(key, value)


for df in [pendaftar, peserta]:

    # Menyimpan kategori sebelum standardisasi
    df["universitas_original"] = df["universitas"]

    df["universitas"] = normalisasi_institusi(
        df["universitas"].apply(standardize_university)
    )


print("\nUNIVERSITY AFTER STANDARDIZATION")

print("\nPendaftar:")
print(pendaftar["universitas"].value_counts(dropna=False))

print("\nPeserta:")
print(peserta["universitas"].value_counts(dropna=False))


# %% 13. STANDARDIZE GENDER

gender_mapping = {
    "laki-laki": "Laki-laki",
    "laki laki": "Laki-laki",
    "laki": "Laki-laki",
    "pria": "Laki-laki",
    "male": "Laki-laki",
    "l": "Laki-laki",

    "perempuan": "Perempuan",
    "wanita": "Perempuan",
    "female": "Perempuan",
    "p": "Perempuan"
}


def standardize_gender(value):

    if pd.isna(value):
        return pd.NA

    key = str(value).strip().casefold()

    return gender_mapping.get(key, value)


for df in [pendaftar, peserta]:

    df["jenis_kelamin"] = df["jenis_kelamin"].apply(
        standardize_gender
    )


# %% 14. STANDARDIZE EDUCATION LEVEL

education_mapping = {

    "akademik (sarjana/s1)": "S1",

    "akademik (pascasarjana/s2)": "S2",

    "vokasi (sarjana terapan/d4)": "Vokasi",

    "alumni ugm": "Alumni",

    "sekolah profesi": "Profesi"
}


def standardize_education(value):

    if pd.isna(value):
        return pd.NA

    key = str(value).strip().casefold()

    return education_mapping.get(key, value)


pendaftar["jenjang_original"] = pendaftar["jenjang"]

pendaftar["jenjang"] = pendaftar["jenjang"].apply(
    standardize_education
)

print("\nEDUCATION LEVEL")

print(pendaftar["jenjang"].value_counts(dropna=False))


# %% 15. CLEAN SEMESTER DATA

def extract_semester(series):

    return (
        series.astype("string")
        .str.extract(
            r"(?i)^(?:semester\s*)?(\d+)$",
            expand=False
        )
        .astype("Int64")
    )


for df in [pendaftar, peserta]:

    df["semester_original"] = df["semester"]

    df["semester"] = extract_semester(
        df["semester_original"]
    )


# Status berdasarkan informasi yang tersedia

pendaftar["status"] = "Tidak diketahui"

pendaftar.loc[
    pendaftar["semester"].notna(),
    "status"
] = "Mahasiswa aktif"

pendaftar.loc[
    pendaftar["jenjang"].eq("Alumni"),
    "status"
] = "Alumni"


peserta["status"] = "Tidak diketahui"

peserta.loc[
    peserta["semester"].notna(),
    "status"
] = "Mahasiswa aktif"

peserta.loc[
    peserta["semester_original"]
    .astype("string")
    .str.casefold()
    .eq("alumni"),
    "status"
] = "Alumni"


# %% 16. CLEAN TIMESTAMP

pendaftar["timestamp"] = pd.to_datetime(
    pendaftar["timestamp"],
    errors="coerce"
)

# Membuat variabel waktu untuk analisis

pendaftar["tanggal"] = pendaftar["timestamp"].dt.date

pendaftar["tahun"] = pendaftar["timestamp"].dt.year

pendaftar["bulan"] = pendaftar["timestamp"].dt.month

pendaftar["jam"] = pendaftar["timestamp"].dt.hour

pendaftar["hari_ke"] = pendaftar["timestamp"].dt.dayofweek


day_mapping = {
    0: "Senin",
    1: "Selasa",
    2: "Rabu",
    3: "Kamis",
    4: "Jumat",
    5: "Sabtu",
    6: "Minggu"
}

pendaftar["hari"] = pendaftar["hari_ke"].map(
    day_mapping
)


print("\nREGISTRATION PERIOD")

print(f"Start Date : {pendaftar['timestamp'].min()}")
print(f"End Date   : {pendaftar['timestamp'].max()}")
print(f"Invalid    : {pendaftar['timestamp'].isna().sum()}")


# %% 17. CLEAN EVALUATION DATA

# Kolom yang menggunakan skala kepuasan

satisfaction_columns = [
    "kepuasan_mentor",
    "kepuasan_metode",
    "kepuasan_materi",
    "kepuasan_fasilitas",
    "kepuasan_tim_gik"
]


# Mapping skala ordinal Likert

likert_mapping = {
    "sangat tidak puas": 1,
    "tidak puas": 2,
    "netral": 3,
    "puas": 4,
    "sangat puas": 5
}


for column in satisfaction_columns:

    normalized = (
        evaluasi[column]
        .astype("string")
        .str.strip()
        .str.casefold()
    )

    evaluasi[f"{column}_score"] = (
        normalized
        .map(likert_mapping)
        .astype("Int64")
    )

    # Mengecek kategori yang belum berhasil dipetakan

    unmapped = normalized[
        normalized.notna()
        & ~normalized.isin(likert_mapping)
    ].unique()

    if len(unmapped) > 0:

        print(f"\nUnmapped values pada {column}:")
        print(unmapped)


# %% 18. CREATE SATISFACTION INDICATOR

score_columns = [
    f"{column}_score"
    for column in satisfaction_columns
]


# Jumlah aspek kepuasan yang dijawab

evaluasi["jumlah_aspek_dijawab"] = (
    evaluasi[score_columns]
    .notna()
    .sum(axis=1)
)


# Rata-rata hanya dihitung untuk lima aspek lengkap

evaluasi["rata_rata_kepuasan"] = (
    evaluasi[score_columns]
    .mean(axis=1, skipna=False)
    .round(2)
)


print("\nSATISFACTION SCORE SUMMARY")

print(evaluasi[score_columns].describe())


# %% 19. CLEAN OPEN-ENDED RESPONSES

text_columns = [
    "manfaat_program",
    "hal_terbaik",
    "harapan",
    "pengalaman_berkesan",
    "kritik_saran"
]


def clean_response(value):

    if pd.isna(value):
        return pd.NA

    value = str(value).strip()

    # Menghapus jawaban yang hanya mengandung tanda baca
    if not re.search(r"\w", value):
        return pd.NA

    return value


for column in text_columns:

    evaluasi[f"{column}_clean"] = (
        evaluasi[column]
        .apply(clean_response)
    )


# %% 20. CHECK DUPLICATION AFTER CLEANING

print("\n" + "=" * 70)
print("DUPLICATION AFTER CLEANING")
print("=" * 70)


# Menggunakan atribut utama peserta untuk mengecek
# profil yang identik tanpa menghapus responden

participant_columns = [
    "jenis_kelamin",
    "fakultas",
    "program_studi",
    "semester",
    "universitas",
    "status"
]


peserta["profil_berulang"] = peserta.duplicated(
    subset=participant_columns,
    keep=False
)


print(
    "Pendaftar:",
    pendaftar.duplicated().sum()
)

print(
    "Peserta (pengulangan setelah profil pertama):",
    peserta.duplicated(subset=participant_columns).sum()
)

print(
    "Evaluasi:",
    evaluasi.duplicated().sum()
)


# Tidak menggunakan drop_duplicates()
# karena tidak tersedia ID unik peserta.


# %% 21. FINAL DATA QUALITY CHECK

cleaned_datasets = {
    "Pendaftar": pendaftar,
    "Peserta": peserta,
    "Evaluasi": evaluasi
}


for name, df in cleaned_datasets.items():

    print("\n" + "=" * 70)
    print(f"FINAL DATA QUALITY - {name.upper()}")
    print("=" * 70)

    print(data_quality_check(df).to_string())


# %% 22. DATA VALIDATION

# Memastikan tidak ada baris berisi data yang hilang

for name, df in cleaned_datasets.items():

    original_rows = len(
        clean_dataframe(datasets[name]).dropna(how="all")
    )

    if len(df) != original_rows:

        raise ValueError(
            f"Jumlah baris {name} tidak sesuai."
        )


# Validasi timestamp

if pendaftar["timestamp"].isna().any():

    raise ValueError(
        "Ditemukan timestamp yang tidak valid."
    )


# Validasi skor kepuasan

for column in score_columns:

    valid_scores = evaluasi[column].dropna()

    if not valid_scores.between(1, 5).all():

        raise ValueError(
            f"Skor tidak valid pada {column}."
        )


# Memastikan seluruh kategori kepuasan berhasil dipetakan

for column in satisfaction_columns:

    if (
        evaluasi[column].notna().sum()
        != evaluasi[f"{column}_score"].notna().sum()
    ):

        raise ValueError(
            f"Mapping skor belum lengkap pada {column}."
        )


print("\nDATA VALIDATION PASSED")


# %% 23. CREATE CLEANING SUMMARY

cleaning_summary = []

for name, raw_df in datasets.items():

    clean_df = cleaned_datasets[name]

    cleaning_summary.append({

        "dataset": name,

        "rows_before": len(raw_df),

        "rows_after": len(clean_df),

        "rows_removed": len(raw_df) - len(clean_df),

        "columns_before": raw_df.shape[1],

        "columns_after": clean_df.shape[1],

        "empty_rows_before": raw_df.isna().all(axis=1).sum(),

        "empty_rows_after": clean_df.isna().all(axis=1).sum()
    })


cleaning_summary = pd.DataFrame(cleaning_summary)

print("\n" + "=" * 70)
print("DATA CLEANING SUMMARY")
print("=" * 70)

print(cleaning_summary.to_string(index=False))


# %% 24. EXPORT CLEANED DATA

pendaftar.to_csv(
    PROCESSED_DIR / "pendaftar_clean.csv",
    index=False,
    encoding="utf-8-sig"
)

peserta.to_csv(
    PROCESSED_DIR / "peserta_clean.csv",
    index=False,
    encoding="utf-8-sig"
)

evaluasi.to_csv(
    PROCESSED_DIR / "evaluasi_clean.csv",
    index=False,
    encoding="utf-8-sig"
)

cleaning_summary.to_csv(
    PROCESSED_DIR / "cleaning_summary.csv",
    index=False,
    encoding="utf-8-sig"
)


# %% 25. FINAL OUTPUT

print("\n" + "=" * 70)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 70)

print(f"\nOutput Directory: {PROCESSED_DIR}")

print("\nGenerated Files:")

print("1. pendaftar_clean.csv")
print("2. peserta_clean.csv")
print("3. evaluasi_clean.csv")
print("4. cleaning_summary.csv")

print("\nFinal Dataset:")

print(f"Pendaftar : {len(pendaftar)} rows")
print(f"Peserta   : {len(peserta)} rows")
print(f"Evaluasi  : {len(evaluasi)} rows")

print("=" * 70)