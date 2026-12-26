# ============================================================
# GIKNOWLEDGE BUILDING 2025
# 02 - EXPLORATORY DATA ANALYSIS
# ============================================================

# %% 1. IMPORT LIBRARIES

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.institusi import normalisasi_institusi


# %% 2. DIRECTORY SETUP

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "output" / "eda"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# %% 3. VISUALIZATION CONFIGURATION

sns.set_theme(style="whitegrid")

NAVY = "#16325B"
BLUE = "#227B94"
GOLD = "#E5B94C"
GREEN = "#289672"

plt.rcParams["figure.dpi"] = 120
plt.rcParams["font.size"] = 11
plt.rcParams["axes.titleweight"] = "bold"


# %% 4. LOAD DATA

pendaftar = pd.read_csv(DATA_DIR / "pendaftar_clean.csv")
peserta = pd.read_csv(DATA_DIR / "peserta_clean.csv")
evaluasi = pd.read_csv(DATA_DIR / "evaluasi_clean.csv")

pendaftar["timestamp"] = pd.to_datetime(
    pendaftar["timestamp"],
    errors="coerce"
)

print("=" * 70)
print("EXPLORATORY DATA ANALYSIS")
print("=" * 70)


# %% 5. ADDITIONAL UNIVERSITY STANDARDIZATION

university_mapping = {
    "upn yogyakarta": "UPN Veteran Yogyakarta",
    "upnv yk": "UPN Veteran Yogyakarta",
    "upn yogyakartaa": "UPN Veteran Yogyakarta",
    "upnvy": "UPN Veteran Yogyakarta",

    "uin yogyakata": "UIN Sunan Kalijaga Yogyakarta",
    "uin suka": "UIN Sunan Kalijaga Yogyakarta",
    "uin sunan kalijaga yog": "UIN Sunan Kalijaga Yogyakarta",
    "universitas islam negeri sunan kalijaga":
        "UIN Sunan Kalijaga Yogyakarta",

    "uty yogyakarta": "Universitas Teknologi Yogyakarta",


}


def standardize_university(value):

    if pd.isna(value):
        return pd.NA

    key = str(value).strip().casefold()

    return university_mapping.get(key, value)


for df in [pendaftar, peserta]:

    df["universitas"] = normalisasi_institusi(
        df["universitas"].apply(standardize_university)
    )


# %% 6. PROGRAM OVERVIEW

overview = pd.DataFrame({
    "indikator": [
        "Total Pendaftar",
        "Total Peserta",
        "Total Responden Evaluasi",
        "Jumlah Universitas Pendaftar",
        "Jumlah Universitas Peserta",
        "Rasio Peserta terhadap Pendaftar (%)",
        "Rasio Respons terhadap Peserta (%)"
    ],

    "nilai": [
        len(pendaftar),
        len(peserta),
        len(evaluasi),
        pendaftar["universitas"].nunique(),
        peserta["universitas"].nunique(),
        round(len(peserta) / len(pendaftar) * 100, 2),
        round(len(evaluasi) / len(peserta) * 100, 2)
    ]
})

print("\nPROGRAM OVERVIEW")
print(overview.to_string(index=False))

overview.to_csv(
    OUTPUT_DIR / "program_overview.csv",
    index=False
)


# %% 7. FREQUENCY DISTRIBUTION FUNCTION

def frequency_table(df, column):

    result = (
        df[column]
        .astype("string")
        .fillna("Tidak diketahui")
        .value_counts()
        .rename_axis("kategori")
        .reset_index(name="jumlah")
    )

    result["persentase"] = (
        result["jumlah"] / len(df) * 100
    ).round(2)

    return result


# %% 8. BAR CHART FUNCTION

def create_bar_chart(
    df,
    column,
    title,
    filename,
    color=NAVY,
    top_n=None
):

    summary = frequency_table(df, column)

    summary.to_csv(
        OUTPUT_DIR / f"{filename}.csv",
        index=False
    )

    print(f"\n{title}")
    print(summary.to_string(index=False))

    if top_n:
        summary = summary.head(top_n)

    summary = summary.sort_values("jumlah")

    fig, ax = plt.subplots(figsize=(11, 6))

    bars = ax.barh(
        summary["kategori"],
        summary["jumlah"],
        color=color
    )

    ax.bar_label(
        bars,
        padding=4,
        fontsize=10
    )

    ax.set_title(title, fontsize=15, pad=15)
    ax.set_xlabel("Jumlah")
    ax.set_ylabel("")

    ax.margins(x=0.15)

    sns.despine()

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"{filename}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# %% 9. APPLICANT DEMOGRAPHICS

create_bar_chart(
    pendaftar,
    "jenis_kelamin",
    "Distribusi Jenis Kelamin Pendaftar",
    "pendaftar_gender"
)

create_bar_chart(
    pendaftar,
    "universitas",
    "10 Universitas dengan Pendaftar Terbanyak",
    "pendaftar_universitas",
    BLUE,
    10
)

create_bar_chart(
    pendaftar,
    "jenjang",
    "Distribusi Jenjang Pendidikan Pendaftar",
    "pendaftar_jenjang",
    GOLD
)

create_bar_chart(
    pendaftar,
    "semester",
    "Distribusi Semester Pendaftar",
    "pendaftar_semester",
    GREEN
)

create_bar_chart(
    pendaftar,
    "fakultas",
    "10 Fakultas dengan Pendaftar Terbanyak",
    "pendaftar_fakultas",
    NAVY,
    10
)

create_bar_chart(
    pendaftar,
    "program_studi",
    "10 Program Studi dengan Pendaftar Terbanyak",
    "pendaftar_prodi",
    BLUE,
    10
)

create_bar_chart(
    pendaftar,
    "sumber_informasi",
    "Sumber Informasi Pendaftaran",
    "sumber_informasi",
    GOLD,
    10
)


# %% 10. PARTICIPANT DEMOGRAPHICS

create_bar_chart(
    peserta,
    "jenis_kelamin",
    "Distribusi Jenis Kelamin Peserta",
    "peserta_gender"
)

create_bar_chart(
    peserta,
    "universitas",
    "10 Universitas dengan Peserta Terbanyak",
    "peserta_universitas",
    BLUE,
    10
)

create_bar_chart(
    peserta,
    "semester",
    "Distribusi Semester Peserta",
    "peserta_semester",
    GREEN
)

create_bar_chart(
    peserta,
    "fakultas",
    "10 Fakultas dengan Peserta Terbanyak",
    "peserta_fakultas",
    NAVY,
    10
)

create_bar_chart(
    peserta,
    "program_studi",
    "10 Program Studi dengan Peserta Terbanyak",
    "peserta_prodi",
    BLUE,
    10
)


# %% 11. ESTIMATED COHORT

# Asumsi semester ganjil tahun akademik 2025/2026.
# Berlaku jika mahasiswa mengikuti progres semester reguler.

for df in [pendaftar, peserta]:

    semester = pd.to_numeric(
        df["semester"],
        errors="coerce"
    )

    valid = (
        semester.notna()
        & semester.gt(0)
        & semester.mod(2).eq(1)
        & df["status"].ne("Alumni")
    )

    df["estimasi_angkatan"] = (
        2025 - ((semester - 1) // 2)
    ).where(valid).astype("Int64")


create_bar_chart(
    pendaftar,
    "estimasi_angkatan",
    "Estimasi Angkatan Pendaftar",
    "estimasi_angkatan_pendaftar",
    NAVY
)

create_bar_chart(
    peserta,
    "estimasi_angkatan",
    "Estimasi Angkatan Peserta",
    "estimasi_angkatan_peserta",
    BLUE
)


# %% 12. DAILY REGISTRATION TREND

daily_registration = (
    pendaftar
    .set_index("timestamp")
    .resample("D")
    .size()
    .rename("jumlah")
    .reset_index()
)

daily_registration["kumulatif"] = (
    daily_registration["jumlah"].cumsum()
)

daily_registration.to_csv(
    OUTPUT_DIR / "daily_registration.csv",
    index=False
)

fig, ax = plt.subplots(figsize=(13, 6))

ax.plot(
    daily_registration["timestamp"],
    daily_registration["jumlah"],
    color=NAVY,
    marker="o",
    linewidth=2
)

ax.fill_between(
    daily_registration["timestamp"],
    daily_registration["jumlah"],
    color=BLUE,
    alpha=0.15
)

ax.set_title("Tren Pendaftaran Harian")
ax.set_xlabel("Tanggal")
ax.set_ylabel("Jumlah Pendaftar")

plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "daily_registration.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# %% 13. HOURLY REGISTRATION

hourly_registration = (
    pendaftar["timestamp"]
    .dt.hour
    .value_counts()
    .reindex(range(24), fill_value=0)
    .rename_axis("jam")
    .reset_index(name="jumlah")
)

hourly_registration.to_csv(
    OUTPUT_DIR / "hourly_registration.csv",
    index=False
)

plt.figure(figsize=(12, 5))

plt.bar(
    hourly_registration["jam"],
    hourly_registration["jumlah"],
    color=BLUE
)

plt.title("Distribusi Jam Pendaftaran")
plt.xlabel("Jam")
plt.ylabel("Jumlah Pendaftar")
plt.xticks(range(24))

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "hourly_registration.png",
    dpi=300
)

plt.close()


# %% 14. REGISTRATION HEATMAP

day_order = [
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu"
]

heatmap_data = pd.crosstab(
    pendaftar["hari"],
    pendaftar["jam"]
)

heatmap_data = heatmap_data.reindex(
    index=day_order,
    columns=range(24),
    fill_value=0
)

heatmap_data.to_csv(
    OUTPUT_DIR / "registration_heatmap.csv"
)

plt.figure(figsize=(16, 6))

sns.heatmap(
    heatmap_data,
    annot=True,
    fmt="d",
    cmap="YlGnBu",
    linewidths=0.5
)

plt.title("Heatmap Hari dan Jam Pendaftaran")
plt.xlabel("Jam")
plt.ylabel("Hari")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "registration_heatmap.png",
    dpi=300
)

plt.close()


# %% 15. UNIVERSITY COMPARISON

university_comparison = pd.concat(
    [
        pendaftar["universitas"].value_counts(),
        peserta["universitas"].value_counts()
    ],
    axis=1,
    keys=["pendaftar", "peserta"]
).fillna(0).astype(int)

university_comparison["persen_pendaftar"] = (
    university_comparison["pendaftar"]
    / len(pendaftar) * 100
).round(2)

university_comparison["persen_peserta"] = (
    university_comparison["peserta"]
    / len(peserta) * 100
).round(2)

university_comparison["selisih_poin_persentase"] = (
    university_comparison["persen_peserta"]
    - university_comparison["persen_pendaftar"]
).round(2)

university_comparison.to_csv(
    OUTPUT_DIR / "university_comparison.csv",
    index_label="universitas"
)

print("\nUNIVERSITY COMPARISON")
print(university_comparison.to_string())


# %% 16. PEAK REGISTRATION

peak_date = daily_registration.loc[
    daily_registration["jumlah"].idxmax()
]

peak_hour = hourly_registration.loc[
    hourly_registration["jumlah"].idxmax()
]

print("\nPEAK REGISTRATION")

print(
    "Tanggal teramai:",
    peak_date["timestamp"].date()
)

print(
    "Jumlah pendaftar:",
    peak_date["jumlah"]
)

print(
    "Jam teramai:",
    int(peak_hour["jam"])
)

print(
    "Jumlah pendaftar pada jam tersebut:",
    int(peak_hour["jumlah"])
)


# %% 17. EXPORT ANALYTICAL DATA

pendaftar.to_csv(
    DATA_DIR / "pendaftar_eda.csv",
    index=False,
    encoding="utf-8-sig"
)

peserta.to_csv(
    DATA_DIR / "peserta_eda.csv",
    index=False,
    encoding="utf-8-sig"
)


print("\n" + "=" * 70)
print("EXPLORATORY DATA ANALYSIS COMPLETED")
print(f"Output: {OUTPUT_DIR}")
print("=" * 70)