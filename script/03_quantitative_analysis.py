# ============================================================
# GIKNOWLEDGE BUILDING 2025
# 03 - QUANTITATIVE ANALYSIS
# ============================================================

# %% 1. IMPORT LIBRARIES

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path


# %% 2. DIRECTORY SETUP

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "output" / "quantitative"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# %% 3. LOAD DATA

df = pd.read_csv(
    DATA_DIR / "evaluasi_clean.csv"
)

sns.set_theme(style="whitegrid")

print("=" * 70)
print("QUANTITATIVE ANALYSIS")
print("=" * 70)

print(f"Total responden: {len(df)}")


# %% 4. QUESTION CLASSIFICATION

questions = {
    "kepuasan_mentor": "5.1 Kemampuan Mentor",
    "metode_pembelajaran": "5.3 Metode Pembelajaran",
    "kepuasan_metode": "5.4 Kepuasan Metode",
    "kepuasan_materi": "5.5 Kepuasan Materi",
    "kesesuaian_materi": "5.7 Kesesuaian Materi",
    "relevansi_karier": "5.8 Relevansi Karier",
    "kepercayaan_diri": "5.9 Kepercayaan Diri",
    "dampak_program": "5.10 Dampak Program",
    "jadwal_durasi": "5.11 Jadwal dan Durasi",
    "kepuasan_fasilitas": "5.12 Kepuasan Fasilitas",
    "kepuasan_tim_gik": "5.14 Kepuasan Tim GIK",
    "rekomendasi": "5.19 Rekomendasi Program"
}


# %% 5. FREQUENCY DISTRIBUTION

all_results = []
narratives = []

for column, label in questions.items():

    series = df[column].dropna()

    frequency = (
        series
        .value_counts()
        .rename_axis("jawaban")
        .reset_index(name="jumlah")
    )

    frequency["persentase"] = (
        frequency["jumlah"] / len(series) * 100
    ).round(2)

    frequency["pertanyaan"] = label
    frequency["variabel"] = column
    frequency["valid_responses"] = len(series)
    frequency["missing"] = len(df) - len(series)

    all_results.append(frequency)

    print("\n" + "-" * 60)
    print(label)
    print("-" * 60)

    print(
        frequency[
            ["jawaban", "jumlah", "persentase"]
        ].to_string(index=False)
    )

    if frequency.empty:
        continue

    dominant = frequency.iloc[0]

    narrative = (
        f"{label}. "
        f"Dari {len(series)} jawaban valid, "
        f"sebanyak {dominant['jumlah']} responden "
        f"({dominant['persentase']:.2f}%) "
        f"memilih '{dominant['jawaban']}'."
    )

    narratives.append(narrative)


distribution = pd.concat(
    all_results,
    ignore_index=True
)

distribution.to_csv(
    OUTPUT_DIR / "response_distribution.csv",
    index=False,
    encoding="utf-8-sig"
)


# %% 6. SATISFACTION ANALYSIS

satisfaction_columns = {
    "kepuasan_mentor_score": "Mentor",
    "kepuasan_metode_score": "Metode Pembelajaran",
    "kepuasan_materi_score": "Materi",
    "kepuasan_fasilitas_score": "Fasilitas",
    "kepuasan_tim_gik_score": "Tim GIK"
}


satisfaction_results = []

for column, label in satisfaction_columns.items():

    scores = pd.to_numeric(
        df[column],
        errors="coerce"
    ).dropna()

    if scores.empty:
        continue

    result = {
        "aspek": label,

        "jumlah_responden": len(scores),

        "mean": round(scores.mean(), 2),

        "median": scores.median(),

        "standar_deviasi": round(scores.std(), 2),

        "minimum": scores.min(),

        "maksimum": scores.max(),

        "sangat_tidak_puas": (scores == 1).sum(),

        "tidak_puas": (scores == 2).sum(),

        "netral": (scores == 3).sum(),

        "puas": (scores == 4).sum(),

        "sangat_puas": (scores == 5).sum(),

        "csat_persen": round(
            (scores >= 4).mean() * 100,
            2
        ),

        "netral_persen": round(
            (scores == 3).mean() * 100,
            2
        ),

        "ketidakpuasan_persen": round(
            (scores <= 2).mean() * 100,
            2
        )
    }

    satisfaction_results.append(result)


satisfaction = pd.DataFrame(
    satisfaction_results
).sort_values(
    "csat_persen",
    ascending=False
)

print("\nSATISFACTION SUMMARY")
print(satisfaction.to_string(index=False))

satisfaction.to_csv(
    OUTPUT_DIR / "satisfaction_summary.csv",
    index=False,
    encoding="utf-8-sig"
)


# %% 7. CSAT VISUALIZATION

chart_data = satisfaction.sort_values(
    "csat_persen"
)

fig, ax = plt.subplots(figsize=(11, 6))

bars = ax.barh(
    chart_data["aspek"],
    chart_data["csat_persen"],
    color="#16325B"
)

ax.bar_label(
    bars,
    fmt="%.2f%%",
    padding=5
)

ax.set_xlim(0, 105)

ax.set_title(
    "Persentase Responden Puas dan Sangat Puas"
)

ax.set_xlabel("CSAT (%)")

sns.despine()

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "csat_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# %% 8. LIKERT DISTRIBUTION

likert_data = pd.DataFrame()

for column, label in satisfaction_columns.items():

    distribution_score = (
        df[column]
        .value_counts(normalize=True)
        .reindex([1, 2, 3, 4, 5], fill_value=0)
        * 100
    )

    likert_data[label] = distribution_score


likert_data = likert_data.T

likert_data.columns = [
    "Sangat Tidak Puas",
    "Tidak Puas",
    "Netral",
    "Puas",
    "Sangat Puas"
]

likert_data.to_csv(
    OUTPUT_DIR / "likert_distribution.csv",
    index_label="aspek"
)

colors = [
    "#B91C1C",
    "#F97316",
    "#CBD5E1",
    "#38BDF8",
    "#16325B"
]

ax = likert_data.plot(
    kind="barh",
    stacked=True,
    figsize=(12, 6),
    color=colors,
    width=0.65
)

ax.set_title("Distribusi Tingkat Kepuasan")
ax.set_xlabel("Persentase (%)")
ax.set_ylabel("")
ax.set_xlim(0, 100)

ax.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.15),
    ncol=3
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "likert_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# %% 9. PROGRAM IMPACT

impact_mapping = {
    "kesesuaian_materi": ["Ya"],
    "relevansi_karier": ["Ya"],
    "kepercayaan_diri": ["Ya"],
    "dampak_program": [
        "Berdampak",
        "Sangat berdampak"
    ],
    "jadwal_durasi": ["Cukup/ideal"],
    "rekomendasi": [
        "Direkomendasikan",
        "Sangat direkomendasikan"
    ]
}


impact_results = []

for column, positive_answers in impact_mapping.items():

    series = df[column].dropna()

    positive = series.isin(
        positive_answers
    ).sum()

    percentage = (
        positive / len(series) * 100
        if len(series) > 0
        else np.nan
    )

    impact_results.append({
        "indikator": questions[column],
        "jumlah_positif": positive,
        "total_valid": len(series),
        "persentase_positif": round(percentage, 2)
    })


impact = pd.DataFrame(impact_results)

impact.to_csv(
    OUTPUT_DIR / "program_impact.csv",
    index=False
)

print("\nPROGRAM IMPACT")
print(impact.to_string(index=False))


# %% 10. PROGRAM IMPACT VISUALIZATION

impact_chart = impact.sort_values(
    "persentase_positif"
)

fig, ax = plt.subplots(figsize=(12, 6))

bars = ax.barh(
    impact_chart["indikator"],
    impact_chart["persentase_positif"],
    color="#227B94"
)

ax.bar_label(
    bars,
    fmt="%.2f%%",
    padding=4
)

ax.set_xlim(0, 105)

ax.set_title("Indikator Persepsi Positif Program")
ax.set_xlabel("Persentase (%)")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "program_impact.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# %% 11. OVERALL SATISFACTION

overall = df["rata_rata_kepuasan"].dropna()

overall_summary = pd.DataFrame({
    "indikator": [
        "Jumlah Respons Lengkap",
        "Rata-rata Komposit",
        "Median Komposit",
        "Standar Deviasi",
        "Minimum",
        "Maksimum"
    ],

    "nilai": [
        len(overall),
        round(overall.mean(), 2),
        overall.median(),
        round(overall.std(), 2),
        overall.min(),
        overall.max()
    ]
})

overall_summary.to_csv(
    OUTPUT_DIR / "overall_satisfaction.csv",
    index=False
)

print("\nOVERALL SATISFACTION")
print(overall_summary.to_string(index=False))


# %% 12. AUTOMATED NARRATIVE

for _, row in satisfaction.iterrows():

    narrative = (
        f"Pada aspek {row['aspek']}, "
        f"{row['csat_persen']:.2f}% responden "
        f"menyatakan puas atau sangat puas. "
        f"Sebanyak {row['netral_persen']:.2f}% "
        f"memberikan penilaian netral dan "
        f"{row['ketidakpuasan_persen']:.2f}% "
        f"memberikan penilaian negatif."
    )

    narratives.append(narrative)


with open(
    OUTPUT_DIR / "quantitative_insights.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("HASIL ANALISIS KUANTITATIF\n\n")

    for narrative in narratives:

        file.write(narrative + "\n\n")


# %% 13. FINAL SUMMARY

print("\n" + "=" * 70)

print("QUANTITATIVE ANALYSIS COMPLETED")

print("\nAspek CSAT tertinggi:")

print(
    satisfaction.loc[
        satisfaction["csat_persen"].eq(
            satisfaction["csat_persen"].max()
        ),
        ["aspek", "csat_persen"]
    ].to_string(index=False)
)

print("\nAspek CSAT terendah:")

print(
    satisfaction.loc[
        satisfaction["csat_persen"].eq(
            satisfaction["csat_persen"].min()
        ),
        ["aspek", "csat_persen"]
    ].to_string(index=False)
)

print(f"\nOutput: {OUTPUT_DIR}")
print("=" * 70)