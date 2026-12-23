# ============================================================
# GIKNOWLEDGE BUILDING 2025
# 05 - MIXED METHODS ANALYSIS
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

OUTPUT_DIR = BASE_DIR / "output" / "mixed_methods"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


# %% 3. LOAD DATA

file_path = DATA_DIR / "evaluasi_qualitative.csv"

if not file_path.exists():

    raise FileNotFoundError(
        "Jalankan 04_qualitative_analysis.py terlebih dahulu."
    )

df = pd.read_csv(file_path)

print("=" * 70)
print("MIXED METHODS ANALYSIS")
print("=" * 70)

print(f"Total responden: {len(df)}")


# %% 4. SATISFACTION CLASSIFICATION

# Kelompok dibuat berdasarkan skor komposit lima aspek.
# Rendah: < 3
# Sedang: 3 hingga < 4
# Tinggi: >= 4

df["kategori_kepuasan"] = pd.cut(
    df["rata_rata_kepuasan"],
    bins=[-np.inf, 3, 4, np.inf],
    labels=["Rendah", "Sedang", "Tinggi"],
    right=False
)

category_order = [
    "Rendah",
    "Sedang",
    "Tinggi"
]


# %% 5. SATISFACTION GROUP SUMMARY

group_summary = (
    df.groupby(
        "kategori_kepuasan",
        observed=False
    )
    .agg(
        jumlah_responden=("response_id", "count"),
        rata_rata=("rata_rata_kepuasan", "mean"),
        median=("rata_rata_kepuasan", "median"),
        minimum=("rata_rata_kepuasan", "min"),
        maksimum=("rata_rata_kepuasan", "max")
    )
    .round(2)
    .reset_index()
)

valid_total = df["kategori_kepuasan"].notna().sum()

group_summary["persentase"] = (
    group_summary["jumlah_responden"]
    / max(valid_total, 1) * 100
).round(2)

print("\nSATISFACTION GROUP SUMMARY")

print(group_summary.to_string(index=False))

group_summary.to_csv(
    OUTPUT_DIR / "satisfaction_groups.csv",
    index=False
)


# %% 6. SATISFACTION GROUP VISUALIZATION

fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(
    group_summary["kategori_kepuasan"].astype(str),
    group_summary["jumlah_responden"],
    color=[
        "#D9534F",
        "#E5B94C",
        "#289672"
    ]
)

ax.bar_label(
    bars,
    padding=4
)

ax.set_title("Distribusi Kelompok Kepuasan")

ax.set_xlabel("Kategori Kepuasan")
ax.set_ylabel("Jumlah Responden")

ax.margins(y=0.15)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "satisfaction_groups.png",
    dpi=300
)

plt.close()


# %% 7. THEME VS SATISFACTION FUNCTION

def theme_satisfaction_analysis(
    data,
    theme_column,
    output_name
):

    valid = data[
        data["kategori_kepuasan"].notna()
        & data[theme_column].notna()
    ].copy()

    valid[theme_column] = (
        valid[theme_column]
        .astype(str)
        .str.split("|", regex=False)
    )

    exploded = valid.explode(theme_column)

    exploded = exploded[
        exploded[theme_column].ne("")
    ]

    if exploded.empty:

        print(f"Tidak terdapat tema untuk {output_name}")

        return pd.DataFrame()

    exploded = exploded.drop_duplicates(
        subset=["response_id", theme_column]
    )

    counts = pd.crosstab(
        exploded[theme_column],
        exploded["kategori_kepuasan"]
    )

    counts = counts.reindex(
        columns=category_order,
        fill_value=0
    )

    denominators = (
        valid.groupby(
            "kategori_kepuasan",
            observed=False
        )["response_id"]
        .nunique()
        .reindex(category_order)
    )

    percentages = (
        counts.div(
            denominators.replace(0, np.nan),
            axis=1
        ) * 100
    ).round(2)

    counts.to_csv(
        OUTPUT_DIR / f"{output_name}_counts.csv"
    )

    percentages.to_csv(
        OUTPUT_DIR / f"{output_name}_percentages.csv"
    )

    denominators.to_csv(
        OUTPUT_DIR / f"{output_name}_sample_size.csv"
    )

    print(f"\nTHEME VS SATISFACTION - {output_name}")

    print(counts.to_string())

    print("\nPERCENTAGES")

    print(percentages.to_string())

    # Heatmap

    plt.figure(figsize=(10, 7))

    sns.heatmap(
        percentages,
        annot=True,
        fmt=".1f",
        cmap="YlGnBu",
        linewidths=0.5,
        vmin=0,
        vmax=100,
        mask=percentages.isna(),
        cbar_kws={"label": "Persentase (%)"}
    )

    plt.title(
        f"Tema {output_name.replace('_', ' ').title()} "
        "berdasarkan Kepuasan"
    )

    plt.xlabel("Kategori Kepuasan")
    plt.ylabel("Tema")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"{output_name}_heatmap.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    return percentages


# %% 8. CRITICISM VS SATISFACTION

criticism_result = theme_satisfaction_analysis(
    df,
    "kritik_saran_tema",
    "kritik_saran"
)


# %% 9. EXPECTATIONS VS SATISFACTION

expectation_result = theme_satisfaction_analysis(
    df,
    "harapan_tema",
    "harapan"
)


# %% 10. BEST EXPERIENCE VS SATISFACTION

best_result = theme_satisfaction_analysis(
    df,
    "hal_terbaik_tema",
    "hal_terbaik"
)


# %% 11. BENEFITS VS SATISFACTION

benefit_result = theme_satisfaction_analysis(
    df,
    "manfaat_program_tema",
    "manfaat_program"
)


# %% 12. LOW SCORE ANALYSIS BY ASPECT

aspect_mapping = {

    "Mentor": {
        "score": "kepuasan_mentor_score",
        "reason": "alasan_tidak_puas_mentor"
    },

    "Metode Pembelajaran": {
        "score": "kepuasan_metode_score",
        "reason": None
    },

    "Materi": {
        "score": "kepuasan_materi_score",
        "reason": "alasan_tidak_puas_materi"
    },

    "Fasilitas": {
        "score": "kepuasan_fasilitas_score",
        "reason": "alasan_tidak_puas_fasilitas"
    },

    "Tim GIK": {
        "score": "kepuasan_tim_gik_score",
        "reason": "alasan_tidak_puas_tim_gik"
    }
}


negative_results = []
negative_comments = []

for aspect, config in aspect_mapping.items():

    score_column = config["score"]
    reason_column = config["reason"]

    valid_scores = df[score_column].dropna()

    negative = df[
        df[score_column].isin([1, 2])
    ].copy()

    negative_count = len(negative)

    negative_percentage = (
        negative_count / len(valid_scores) * 100
        if len(valid_scores)
        else np.nan
    )

    negative_results.append({

        "aspek": aspect,

        "jumlah_tidak_puas": negative_count,

        "total_valid": len(valid_scores),

        "persentase_tidak_puas": round(
            negative_percentage,
            2
        ),

        "rata_rata_skor": round(
            valid_scores.mean(),
            2
        )
    })

    for _, row in negative.iterrows():

        reason = (
            row[reason_column]
            if reason_column is not None
            else pd.NA
        )

        negative_comments.append({

            "response_id": row["response_id"],

            "aspek": aspect,

            "skor": row[score_column],

            "alasan_spesifik": reason,

            "kritik_saran_umum":
                row["kritik_saran_clean"],

            "tema_kritik_umum":
                row["kritik_saran_tema"]
        })


negative_summary = pd.DataFrame(
    negative_results
).sort_values(
    "persentase_tidak_puas",
    ascending=False
)

negative_summary.to_csv(
    OUTPUT_DIR / "negative_summary.csv",
    index=False
)

negative_comments_df = pd.DataFrame(
    negative_comments,
    columns=[
        "response_id",
        "aspek",
        "skor",
        "alasan_spesifik",
        "kritik_saran_umum",
        "tema_kritik_umum"
    ]
)

negative_comments_df.to_csv(
    DATA_DIR / "negative_comments_review.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nNEGATIVE SATISFACTION ANALYSIS")

print(negative_summary.to_string(index=False))


# %% 13. HIGH SATISFACTION ANALYSIS

high_satisfaction = df[
    df["kategori_kepuasan"] == "Tinggi"
].copy()

high_satisfaction[
    [
        "response_id",
        "rata_rata_kepuasan",
        "hal_terbaik_clean",
        "hal_terbaik_tema",
        "manfaat_program_clean",
        "alasan_rekomendasi"
    ]
].to_csv(
    DATA_DIR / "high_satisfaction_review.csv",
    index=False,
    encoding="utf-8-sig"
)


# %% 14. AVERAGE SCORE BY CRITICISM THEME

theme_data = df[
    df["kritik_saran_tema"].notna()
    & df["rata_rata_kepuasan"].notna()
].copy()

theme_data["tema"] = (
    theme_data["kritik_saran_tema"]
    .str.split("|", regex=False)
)

theme_data = theme_data.explode("tema")

theme_data = theme_data.drop_duplicates(
    subset=["response_id", "tema"]
)

theme_score = (
    theme_data.groupby("tema")
    .agg(
        jumlah_responden=("response_id", "nunique"),
        rata_rata_kepuasan=("rata_rata_kepuasan", "mean"),
        median_kepuasan=("rata_rata_kepuasan", "median")
    )
    .round(2)
    .sort_values("rata_rata_kepuasan")
    .reset_index()
)

theme_score.to_csv(
    OUTPUT_DIR / "theme_average_score.csv",
    index=False
)

print("\nAVERAGE SATISFACTION BY THEME")
print(theme_score.to_string(index=False))


# %% 15. SATISFACTION VS RECOMMENDATION

recommendation_table = pd.crosstab(
    df["kategori_kepuasan"],
    df["rekomendasi"]
)

recommendation_percentage = pd.crosstab(
    df["kategori_kepuasan"],
    df["rekomendasi"],
    normalize="index"
).mul(100).round(2)

recommendation_table.to_csv(
    OUTPUT_DIR / "satisfaction_recommendation_counts.csv"
)

recommendation_percentage.to_csv(
    OUTPUT_DIR / "satisfaction_recommendation_percent.csv"
)

print("\nSATISFACTION VS RECOMMENDATION")
print(recommendation_percentage.to_string())


# %% 16. RECOMMENDATION HEATMAP

if not recommendation_percentage.empty:

    plt.figure(figsize=(12, 5))

    sns.heatmap(
        recommendation_percentage,
        annot=True,
        fmt=".1f",
        cmap="Blues",
        linewidths=0.5,
        vmin=0,
        vmax=100
    )

    plt.title("Kepuasan dan Kesediaan Merekomendasikan")

    plt.ylabel("Kategori Kepuasan")
    plt.xlabel("Rekomendasi")

    plt.xticks(rotation=20, ha="right")

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "satisfaction_recommendation.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# %% 17. GENERATE JOINT DISPLAY

joint_display = []

for category in category_order:

    subset = df[
        df["kategori_kepuasan"] == category
    ]

    for column, source in [
        ("kritik_saran_tema", "Kritik dan Saran"),
        ("hal_terbaik_tema", "Hal Terbaik"),
        ("harapan_tema", "Harapan")
    ]:

        valid = subset[column].dropna()

        themes = (
            valid
            .str.split("|", regex=False)
            .explode()
        )

        themes = themes[
            ~themes.isin([
                "",
                "Lainnya / Perlu Review"
            ])
        ]

        top_themes = themes.value_counts().head(3)

        joint_display.append({

            "kategori_kepuasan": category,

            "jumlah_responden": len(subset),

            "rata_rata_skor": round(
                subset["rata_rata_kepuasan"].mean(),
                2
            ),

            "sumber_komentar": source,

            "jumlah_komentar_valid": len(valid),

            "tema_dominan": "; ".join(
                f"{theme} ({count})"
                for theme, count in top_themes.items()
            )
        })


joint_display_df = pd.DataFrame(joint_display)

joint_display_df.to_csv(
    OUTPUT_DIR / "joint_display.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nMIXED METHODS JOINT DISPLAY")
print(joint_display_df.to_string(index=False))


# %% 18. AUTOMATED INSIGHT SUMMARY

insights = []

for _, row in group_summary.iterrows():

    category = row["kategori_kepuasan"]

    total = row["jumlah_responden"]

    percentage = row["persentase"]

    insights.append(
        f"Kelompok kepuasan {category} terdiri dari "
        f"{total} responden ({percentage:.2f}%)."
    )


for _, row in negative_summary.iterrows():

    insights.append(
        f"Pada aspek {row['aspek']}, "
        f"terdapat {row['jumlah_tidak_puas']} "
        f"responden dengan skor 1 atau 2 "
        f"({row['persentase_tidak_puas']:.2f}%)."
    )


for _, row in joint_display_df.iterrows():

    if row["tema_dominan"]:

        insights.append(
            f"Kelompok {row['kategori_kepuasan']} "
            f"pada {row['sumber_komentar']} "
            f"paling sering menyebut "
            f"{row['tema_dominan']}."
        )


with open(
    OUTPUT_DIR / "mixed_methods_insights.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("MIXED METHODS ANALYSIS\n\n")

    for insight in insights:

        file.write(insight + "\n\n")

    file.write(
        "Catatan: hubungan tema dan skor bersifat "
        "deskriptif. Interpretasi penyebab memerlukan "
        "peninjauan komentar secara langsung."
    )


# %% 19. EXPORT FINAL DATA

df.to_csv(
    DATA_DIR / "evaluasi_mixed_methods.csv",
    index=False,
    encoding="utf-8-sig"
)


print("\n" + "=" * 70)
print("MIXED METHODS ANALYSIS COMPLETED")
print(f"Output: {OUTPUT_DIR}")
print("=" * 70)