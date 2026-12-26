# ============================================================
# GIKNOWLEDGE BUILDING 2025
# PROGRAM EVALUATION
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from collections import Counter
import io, base64

from utils.style import (
    kpi_card,
    section_title,
    insight_card,
    style_chart,
    footer,
    PRIMARY,
    SECONDARY,
    CHART_COLORS
)

from utils.data_loader import load_evaluation


# ============================================================
# 1. LOAD DATA
# ============================================================

raw = load_evaluation()

df = raw.copy()


# ============================================================
# 2. PAGE HEADER
# ============================================================



# ============================================================
# 3. QUESTION MAPPING
# ============================================================

satisfaction_mapping = {

    "kepuasan_mentor_score":
        "Mentor",

    "kepuasan_metode_score":
        "Metode Pembelajaran",

    "kepuasan_materi_score":
        "Materi",

    "kepuasan_fasilitas_score":
        "Fasilitas",

    "kepuasan_tim_gik_score":
        "Tim GIK"
}


question_mapping = {

    "5.1 Kemampuan Mentor":
        "kepuasan_mentor",

    "5.3 Metode Pembelajaran":
        "metode_pembelajaran",

    "5.4 Kepuasan Metode":
        "kepuasan_metode",

    "5.5 Kepuasan Materi":
        "kepuasan_materi",

    "5.7 Kesesuaian Materi":
        "kesesuaian_materi",

    "5.8 Relevansi Karier":
        "relevansi_karier",

    "5.9 Kepercayaan Diri":
        "kepercayaan_diri",

    "5.10 Dampak Program":
        "dampak_program",

    "5.11 Jadwal dan Durasi":
        "jadwal_durasi",

    "5.12 Kepuasan Fasilitas":
        "kepuasan_fasilitas",

    "5.14 Kepuasan Tim GIK":
        "kepuasan_tim_gik",

    "5.19 Rekomendasi":
        "rekomendasi"
}


impact_mapping = {

    "kesesuaian_materi": (
        "Kesesuaian Materi",
        ["Ya"]
    ),

    "relevansi_karier": (
        "Relevansi Karier",
        ["Ya"]
    ),

    "kepercayaan_diri": (
        "Kepercayaan Diri",
        ["Ya"]
    ),

    "dampak_program": (
        "Merasakan manfaat",
        ["Berdampak", "Sangat berdampak"]
    ),

    "jadwal_durasi": (
        "Durasi ideal",
        ["Cukup/ideal"]
    ),

    "rekomendasi": (
        "Rekomendasi Program",
        [
            "Direkomendasikan",
            "Sangat direkomendasikan"
        ]
    )
}


# ============================================================
# 4. RESET FILTERS
# ============================================================

def reset_filters():

    for key in list(st.session_state.keys()):

        if key.startswith("evaluation_filter_"):

            del st.session_state[key]


# ============================================================
# 5. INTERACTIVE FILTERS
# ============================================================

with st.container(border=True):

    section_title("Filter Evaluasi")

    col1, col2, col3 = st.columns(3)

    with col1:

        satisfaction_filter = st.multiselect(

            "Tingkat Kepuasan",

            ["Tinggi", "Sedang", "Rendah"],

            placeholder="Semua tingkat",

            key="evaluation_filter_satisfaction"
        )

    with col2:

        recommendation_filter = st.multiselect(

            "Rekomendasi",

            sorted(
                raw["rekomendasi"]
                .dropna()
                .unique()
                .tolist()
            ),

            placeholder="Semua jawaban",

            key="evaluation_filter_recommendation"
        )

    with col3:

        impact_filter = st.multiselect(

            "Dampak Program",

            sorted(
                raw["dampak_program"]
                .dropna()
                .unique()
                .tolist()
            ),

            placeholder="Semua jawaban",

            key="evaluation_filter_impact"
        )

    col4, col5, col6 = st.columns(3)

    with col4:

        score_range = st.slider(

            "Skor Kepuasan Rata-rata",

            min_value=1.0,

            max_value=5.0,

            value=(1.0, 5.0),

            step=0.1,

            key="evaluation_filter_score"
        )

    with col5:

        schedule_filter = st.multiselect(

            "Jadwal dan Durasi",

            sorted(
                raw["jadwal_durasi"]
                .dropna()
                .unique()
                .tolist()
            ),

            placeholder="Semua jawaban",

            key="evaluation_filter_schedule"
        )

    with col6:

        st.write("")

        st.button(
            "Atur Ulang",
            icon=":material/restart_alt:",
            type="primary",
            use_container_width=True,
            on_click=reset_filters,
            key="evaluation_reset"
        )


# ============================================================
# 6. APPLY FILTERS
# ============================================================

if satisfaction_filter:

    df = df[
        df["kategori_kepuasan"]
        .isin(satisfaction_filter)
    ]

if recommendation_filter:

    df = df[
        df["rekomendasi"]
        .isin(recommendation_filter)
    ]

if impact_filter:

    df = df[
        df["dampak_program"]
        .isin(impact_filter)
    ]

if schedule_filter:

    df = df[
        df["jadwal_durasi"]
        .isin(schedule_filter)
    ]

if score_range != (1.0, 5.0):

    df = df[
        df["rata_rata_kepuasan"]
        .between(score_range[0], score_range[1])
    ]


active_filters = sum([
    bool(satisfaction_filter),
    bool(recommendation_filter),
    bool(impact_filter),
    bool(schedule_filter),
    score_range != (1.0, 5.0)
])


if active_filters:

    st.caption(
        f"{active_filters} filter aktif · "
        f"Menampilkan {len(df)} dari {len(raw)} respons"
    )


if df.empty:

    st.warning(
        "Tidak ada respons yang sesuai dengan filter."
    )

    st.stop()


# ============================================================
# 7. HELPER FUNCTIONS
# ============================================================

def positive_percentage(series, answers):

    valid = series.dropna()

    if valid.empty:
        return np.nan

    return valid.isin(answers).mean() * 100


def format_percentage(value):

    if pd.isna(value):
        return "N/A"

    return f"{value:.1f}%"


def calculate_satisfaction(data):

    results = []

    for column, aspect in satisfaction_mapping.items():

        scores = pd.to_numeric(
            data[column],
            errors="coerce"
        ).dropna()

        results.append({

            "aspek": aspect,

            "mean": scores.mean(),

            "csat": (
                scores.ge(4).mean() * 100
            ),

            "neutral": (
                scores.eq(3).mean() * 100
            ),

            "negative": (
                scores.le(2).mean() * 100
            ),

            "jumlah_negatif": scores.le(2).sum(),

            "total": len(scores)
        })

    return pd.DataFrame(results).round(2)


def get_theme_summary(data, columns):

    records = []

    valid_ids = set()

    for _, row in data.iterrows():

        themes = set()

        for column in columns:

            value = row[column]

            if pd.notna(value):

                valid_ids.add(
                    row["response_id"]
                )

                themes.update(
                    str(value).split("|")
                )

        themes.discard("")

        themes.discard(
            "Lainnya / Perlu Review"
        )

        for theme in sorted(themes):

            records.append({

                "response_id": row["response_id"],

                "tema": theme
            })

    result = pd.DataFrame(
        records,
        columns=["response_id", "tema"]
    )

    summary = (
        result.groupby("tema")["response_id"]
        .nunique()
        .sort_values(ascending=False)
        .rename("jumlah")
        .reset_index()
    )

    summary["persentase"] = (
        summary["jumlah"]
        / max(len(valid_ids), 1)
        * 100
    ).round(2)

    return summary, len(valid_ids)


def horizontal_chart(
    data,
    x,
    y,
    chart_key,
    color=PRIMARY,
    percentage=False,
    height=380
):

    chart = data.dropna(
        subset=[x, y]
    ).sort_values(x)

    if chart.empty:

        st.info("Data tidak tersedia.")

        return

    if percentage:

        text = [
            f"{value:.1f}%"
            for value in chart[x]
        ]

        maximum = 115

        suffix = "%"

    else:

        text = [
            f"{value:,.0f}"
            for value in chart[x]
        ]

        maximum = max(
            chart[x].max() * 1.2,
            1
        )

        suffix = ""

    fig = go.Figure()

    fig.add_trace(

        go.Bar(

            x=chart[x],

            y=chart[y],

            orientation="h",

            marker_color=color,

            text=text,

            textposition="outside",

            cliponaxis=False,

            hovertemplate=(
                "<b>%{y}</b><br>"
                "%{x:.2f}"
                + suffix
                + "<extra></extra>"
            )
        )
    )

    fig = style_chart(
        fig,
        height=height
    )

    fig.update_xaxes(
        range=[0, maximum],
        ticksuffix=suffix,
        showgrid=True,
        gridcolor="#F1F5F9"
    )

    fig.update_yaxes(
        showgrid=False,
        type="category"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
        key=chart_key
    )


# ============================================================
# 8. KPI CALCULATION
# ============================================================

total_responses = len(df)

average_score = df[
    "rata_rata_kepuasan"
].mean()

high_satisfaction = positive_percentage(
    df["kategori_kepuasan"],
    ["Tinggi"]
)

recommendation_rate = positive_percentage(
    df["rekomendasi"],
    [
        "Direkomendasikan",
        "Sangat direkomendasikan"
    ]
)

satisfaction = calculate_satisfaction(df)


# ============================================================
# 9. KPI CARDS
# ============================================================

st.write("")

col1, col2, col3, col4 = st.columns(4)

with col1:

    kpi_card(
        "Respons Survei",
        f"{total_responses:,}",
        f"Dari {len(raw)} respons"
    )

with col2:

    kpi_card(
        "Rata-rata Kepuasan",
        (
            f"{average_score:.2f} / 5"
            if pd.notna(average_score)
            else "N/A"
        ),
        "Skor gabungan lima aspek"
    )

with col3:

    kpi_card(
        "Kepuasan Tinggi",
        format_percentage(high_satisfaction),
        "Skor gabungan ≥ 4"
    )

with col4:

    kpi_card(
        "Tingkat Rekomendasi",
        format_percentage(recommendation_rate),
        "Rekomendasi positif"
    )


if len(df) < 10:

    st.warning(
        "Jumlah respons terpilih kurang dari 10. "
        "Interpretasikan hasil secara hati-hati."
    )


# ============================================================
# 10. ANALYTICS TABS
# ============================================================

st.write("")

tab1, tab2, tab3 = st.tabs([

    "Analisis Kuantitatif",

    "Analisis Kualitatif",

    "Analisis Bauran"
])


# ============================================================
# TAB 1 — QUANTITATIVE ANALYSIS
# ============================================================

with tab1:

    st.write("")

    col1, col2 = st.columns(2)

    # Satisfaction by aspect

    with col1:

        with st.container(border=True):

            section_title("Kepuasan per Aspek")

            st.caption(
                "Persentase jawaban puas dan sangat puas."
            )

            horizontal_chart(
                satisfaction,
                "csat",
                "aspek",
                "evaluation_csat",
                PRIMARY,
                True,
                350
            )


    # Dampak Program

    with col2:

        with st.container(border=True):

            section_title("Penilaian responden terhadap program")

            st.caption(
                "Durasi ideal mencakup jawaban cukup/ideal. Manfaat mencakup jawaban berdampak atau sangat berdampak."
            )

            impact_results = []

            for column, (
                label, answers
            ) in impact_mapping.items():

                impact_results.append({

                    "indikator": label,

                    "persentase": positive_percentage(
                        df[column],
                        answers
                    )
                })

            impact = pd.DataFrame(impact_results)

            horizontal_chart(
                impact,
                "persentase",
                "indikator",
                "evaluation_impact",
                SECONDARY,
                True,
                350
            )


    # ========================================================
    # LIKERT DISTRIBUTION
    # ========================================================

    with st.container(border=True):

        section_title("Distribusi Skala Likert")

        st.caption(
            "Distribusi seluruh tingkat kepuasan "
            "untuk masing-masing aspek."
        )

        likert_labels = {

            1: "Sangat Tidak Puas",

            2: "Tidak Puas",

            3: "Netral",

            4: "Puas",

            5: "Sangat Puas"
        }

        likert_colors = {

            1: "#B91C1C",

            2: "#F59E0B",

            3: "#CBD5E1",

            4: "#6EE7B7",

            5: "#047857"
        }

        fig = go.Figure()

        for score, label in likert_labels.items():

            percentages = []

            aspects = []

            for column, aspect in satisfaction_mapping.items():

                values = df[column].dropna()

                percent = (
                    values.eq(score).mean() * 100
                    if not values.empty
                    else np.nan
                )

                percentages.append(percent)

                aspects.append(aspect)

            fig.add_trace(

                go.Bar(

                    name=label,

                    x=percentages,

                    y=aspects,

                    orientation="h",

                    marker_color=likert_colors[score],

                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        + label
                        + ": %{x:.2f}%"
                        + "<extra></extra>"
                    )
                )
            )

        fig = style_chart(fig, height=420)

        fig.update_layout(
            barmode="stack"
        )

        fig.update_xaxes(
            range=[0, 100],
            ticksuffix="%"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


    # ========================================================
    # INDIVIDUAL QUESTION EXPLORER
    # ========================================================

    with st.container(border=True):

        section_title("Rincian Pertanyaan Survei")

        st.caption(
            "Pilih pertanyaan untuk melihat distribusi jawaban."
        )

        selected_question = st.selectbox(
            "Pertanyaan Survei",
            list(question_mapping.keys()),
            key="evaluation_filter_question"
        )

        question_column = question_mapping[
            selected_question
        ]

        valid_responses = df[
            question_column
        ].dropna()

        question_data = (
            valid_responses
            .value_counts()
            .rename_axis("jawaban")
            .reset_index(name="jumlah")
        )

        question_data["persentase"] = (
            question_data["jumlah"]
            / max(len(valid_responses), 1)
            * 100
        ).round(2)

        horizontal_chart(
            question_data,
            "persentase",
            "jawaban",
            "evaluation_question",
            PRIMARY,
            True,
            360
        )

        if not question_data.empty:

            dominant = question_data.iloc[0]

            insight_card(

                "Ringkasan Jawaban",

                f"Dari {len(valid_responses)} respons valid, "
                f"sebanyak {dominant['jumlah']} responden "
                f"({dominant['persentase']:.2f}%) "
                f"memilih '{dominant['jawaban']}'."
            )

        with st.expander("Lihat Tabel Jawaban"):

            st.dataframe(
                question_data,
                hide_index=True,
                use_container_width=True
            )


    # ========================================================
    # QUANTITATIVE INSIGHTS
    # ========================================================

    section_title("Temuan Kuantitatif")

    valid_scores = satisfaction.dropna(
        subset=["csat"]
    )

    if not valid_scores.empty:

        highest = valid_scores["csat"].max()

        lowest = valid_scores["csat"].min()

        best = valid_scores.loc[
            valid_scores["csat"] == highest,
            "aspek"
        ].tolist()

        weakest = valid_scores.loc[
            valid_scores["csat"] == lowest,
            "aspek"
        ].tolist()

        col1, col2 = st.columns(2)

        with col1:

            insight_card(

                "Kepuasan Tertinggi",

                f"{', '.join(best)} memperoleh CSAT "
                f"tertinggi sebesar {highest:.2f}%."
            )

        with col2:

            insight_card(

                "Peluang Perbaikan",

                f"{', '.join(weakest)} memperoleh CSAT "
                f"terendah sebesar {lowest:.2f}%. "
                f"Komentar peserta dapat ditinjau "
                f"untuk menentukan perbaikan."
            )


# ============================================================
# TAB 2 — QUALITATIVE ANALYSIS
# ============================================================

with tab2:

    st.write("")

    text_sources = {

        "Kritik & Saran + Harapan": [
            "kritik_saran",
            "harapan"
        ],

        "Kritik & Saran": [
            "kritik_saran"
        ],

        "Harapan": [
            "harapan"
        ],

        "Hal Terbaik": [
            "hal_terbaik"
        ],

        "Manfaat Program": [
            "manfaat_program"
        ]
    }

    selected_source = st.selectbox(

        "Sumber Masukan",

        list(text_sources.keys()),

        key="evaluation_filter_text_source"
    )

    source_columns = text_sources[
        selected_source
    ]

    theme_columns = [
        f"{column}_tema"
        for column in source_columns
    ]

    processed_columns = [
        f"{column}_processed"
        for column in source_columns
    ]

    themes, valid_comments = get_theme_summary(
        df,
        theme_columns
    )


    # ========================================================
    # QUALITATIVE KPI
    # ========================================================

    col1, col2, col3 = st.columns(3)

    with col1:

        kpi_card(
            "Pemberi Masukan",
            f"{valid_comments:,}",
            "Dengan masukan substantif"
        )

    with col2:

        kpi_card(
            "Tema Teridentifikasi",
            f"{len(themes)}",
            "Kategori berbasis kata kunci"
        )

    with col3:

        coverage = (
            valid_comments / len(df) * 100
        )

        kpi_card(
            "Cakupan Masukan",
            f"{coverage:.1f}%",
            "Dari responden terpilih"
        )


    # ========================================================
    # TOP 3 THEMES
    # ========================================================

    st.write("")

    section_title("Tiga Tema Teratas")

    if not themes.empty:

        cols = st.columns(3)

        for i, (_, row) in enumerate(
            themes.head(3).iterrows()
        ):

            with cols[i]:

                insight_card(

                    f"{i + 1}. {row['tema']}",

                    f"Disebutkan oleh {int(row['jumlah'])} "
                    f"responden atau "
                    f"{row['persentase']:.2f}% dari "
                    f"responden dengan feedback substantif."
                )

    else:

        st.info(
            "Belum ada tema yang teridentifikasi."
        )


    # ========================================================
    # WORD FREQUENCY
    # ========================================================

    words = []

    for column in processed_columns:

        text = " ".join(
            df[column]
            .dropna()
            .astype(str)
            .tolist()
        )

        words.extend(text.split())

    frequency = Counter(words)

    word_table = pd.DataFrame(

        frequency.most_common(15),

        columns=["kata", "frekuensi"]
    )


    # ========================================================
    # WORD CLOUD
    # ========================================================

    st.write("")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            section_title("Awan Kata")

            st.caption(
                "Kata yang lebih besar muncul dalam lebih banyak jawaban "
                "dari sumber terpilih."
            )

            if frequency:

                try:
                    from wordcloud import WordCloud
                    cloud = WordCloud(width=960, height=600, background_color="white",
                        colormap="Greens", max_words=60, random_state=42,
                        prefer_horizontal=1.0).generate_from_frequencies(frequency)
                    buf = io.BytesIO()
                    cloud.to_image().save(buf, format="PNG")
                    png = base64.b64encode(buf.getvalue()).decode("ascii")
                    st.html(f'<img alt="Awan kata respons terpilih" style="width:100%" src="data:image/png;base64,{png}">')
                except Exception:
                    import logging
                    logging.exception("Gagal membuat awan kata")
                    st.caption("Awan kata tidak tersedia. Berikut frekuensi istilah teratas.")
                    st.bar_chart(word_table.set_index("kata")["frekuensi"], horizontal=True)

            else:

                st.info(
                    "Tidak ada teks yang tersedia."
                )


    # ========================================================
    # TOP WORDS
    # ========================================================

    with col2:

        with st.container(border=True):

            section_title("Kata yang Sering Muncul")

            st.caption(
                "Jumlah penyebutan kata kunci terpilih. "
                "Setiap kata dihitung maksimal satu kali "
                "per jawaban."
            )

            horizontal_chart(
                word_table,
                "frekuensi",
                "kata",
                "evaluation_word_frequency",
                PRIMARY,
                False,
                410
            )


    # ========================================================
    # THEMATIC DISTRIBUTION
    # ========================================================

    with st.container(border=True):

        section_title("Distribusi Tema")

        st.caption(
            "Jumlah responden yang menyebutkan setiap tema."
        )

        horizontal_chart(
            themes,
            "jumlah",
            "tema",
            "evaluation_themes",
            SECONDARY,
            False,
            420
        )

        st.caption(
            "Satu responden dapat menyebutkan lebih dari "
            "satu tema sehingga total persentase dapat "
            "melebihi 100%."
        )

        with st.expander("Lihat Tabel Tema"):

            st.dataframe(
                themes,
                hide_index=True,
                use_container_width=True
            )


    st.info(
        "Tema diperoleh melalui kategorisasi berbasis "
        "kata kunci. Hasilnya masih memerlukan "
        "validasi manual terhadap konteks komentar."
    )


# ============================================================
# TAB 3 — MIXED METHODS
# ============================================================

with tab3:

    st.write("")

    category_order = [
        "Rendah",
        "Sedang",
        "Tinggi"
    ]


    # ========================================================
    # SATISFACTION GROUPS
    # ========================================================

    group_counts = (
        df["kategori_kepuasan"]
        .value_counts()
        .reindex(category_order, fill_value=0)
    )

    group_total = group_counts.sum()

    col1, col2, col3 = st.columns(3)

    for col, category in zip(

        [col1, col2, col3],

        category_order
    ):

        count = group_counts[category]

        percentage = (
            count / group_total * 100
            if group_total else 0
        )

        with col:

            kpi_card(
                f"Kepuasan {category}",
                f"{count}",
                f"{percentage:.1f}% dari respons terklasifikasi"
            )


    # ========================================================
    # SELECT FEEDBACK SOURCE
    # ========================================================

    st.write("")

    source_mapping = {

        "Kritik & Saran":
            "kritik_saran_tema",

        "Harapan":
            "harapan_tema",

        "Hal Terbaik":
            "hal_terbaik_tema",

        "Manfaat Program":
            "manfaat_program_tema"
    }

    selected_mixed_source = st.selectbox(

        "Kategori Masukan",

        list(source_mapping.keys()),

        key="evaluation_filter_mixed_source"
    )

    theme_column = source_mapping[
        selected_mixed_source
    ]


    # ========================================================
    # BUILD MIXED METHODS DATA
    # ========================================================

    valid = df[
        df["kategori_kepuasan"].notna()
        & df[theme_column].notna()
    ].copy()

    valid["tema"] = (
        valid[theme_column]
        .astype(str)
        .str.split("|", regex=False)
    )

    exploded = valid.explode("tema")

    exploded = exploded[
        ~exploded["tema"].isin([
            "",
            "Lainnya / Perlu Review"
        ])
    ]

    exploded = exploded.drop_duplicates(
        subset=["response_id", "tema"]
    )


    # ========================================================
    # THEME VS SATISFACTION HEATMAP
    # ========================================================

    with st.container(border=True):

        section_title("Tema Menurut Tingkat Kepuasan")

        st.caption(
            "Proporsi responden yang menyebutkan setiap "
            "tema dalam masing-masing kelompok kepuasan."
        )

        if not exploded.empty:

            counts = pd.crosstab(

                exploded["tema"],

                exploded["kategori_kepuasan"]

            ).reindex(

                columns=category_order,

                fill_value=0
            )

            denominators = (

                valid.groupby(
                    "kategori_kepuasan"
                )["response_id"]

                .nunique()

                .reindex(
                    category_order,
                    fill_value=0
                )
            )

            percentages = (

                counts.div(
                    denominators.replace(0, np.nan),
                    axis=1
                ) * 100

            ).round(2)

            x_labels = [

                f"{category} (n={denominators[category]})"

                for category in category_order
            ]

            fig = go.Figure(

                data=go.Heatmap(

                    z=percentages.values,

                    x=x_labels,

                    y=percentages.index,

                    customdata=counts.values,

                    text=percentages.map(
                        lambda x:
                        f"{x:.1f}%"
                        if pd.notna(x)
                        else "N/A"
                    ).values
                    if hasattr(percentages, "map")
                    else np.array([
                        [
                            f"{x:.1f}%"
                            if pd.notna(x)
                            else "N/A"
                            for x in row
                        ]
                        for row in percentages.values
                    ]),

                    texttemplate="%{text}",

                    colorscale=[
                        [0.00, "#F0FDF4"],
                        [0.25, "#A7F3D0"],
                        [0.50, "#34D399"],
                        [0.75, "#059669"],
                        [1.00, "#065F46"]
                    ],

                    zmin=0,

                    zmax=100,

                    xgap=4,

                    ygap=4,

                    colorbar=dict(
                        title="%"
                    ),

                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "%{x}<br>"
                        "Responden: %{customdata}<br>"
                        "Persentase: %{z:.2f}%"
                        "<extra></extra>"
                    )
                )
            )

            fig = style_chart(
                fig,
                height=480
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

            with st.expander("Lihat Tabel Frekuensi"):

                st.dataframe(
                    counts,
                    use_container_width=True
                )

            if any(
                0 < value < 10
                for value in denominators
            ):

                st.warning(
                    "Salah satu kelompok memiliki kurang "
                    "dari 10 respons substantif. "
                    "Persentasenya sensitif terhadap "
                    "perubahan satu respons."
                )

        else:

            st.info(
                "Tidak cukup data untuk menampilkan heatmap."
            )


    # ========================================================
    # MEAN SATISFACTION BY THEME
    # ========================================================

    with st.container(border=True):

        section_title("Rata-rata Kepuasan per Tema")

        st.caption(
            "Rata-rata skor kepuasan responden "
            "yang menyebutkan masing-masing tema."
        )

        if not exploded.empty:

            theme_score = (

                exploded.groupby("tema")

                .agg(
                    mean_score=(
                        "rata_rata_kepuasan",
                        "mean"
                    ),

                    jumlah_responden=(
                        "response_id",
                        "nunique"
                    )
                )

                .round(2)

                .sort_values("mean_score")

                .reset_index()
            )

            fig = go.Figure()

            fig.add_trace(

                go.Bar(

                    x=theme_score["mean_score"],

                    y=theme_score["tema"],

                    orientation="h",

                    marker_color=PRIMARY,

                    text=[
                        f"{score:.2f}"
                        for score
                        in theme_score["mean_score"]
                    ],

                    textposition="outside",

                    customdata=theme_score[
                        ["jumlah_responden"]
                    ].to_numpy(),

                    hovertemplate=(
                        "<b>%{y}</b><br>"
                        "Skor rata-rata: %{x:.2f}<br>"
                        "Responden: %{customdata[0]}"
                        "<extra></extra>"
                    )
                )
            )

            fig = style_chart(
                fig,
                height=420
            )

            fig.update_xaxes(
                range=[0, 5.5],
                tickvals=[0, 1, 2, 3, 4, 5]
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

            st.caption(
                "Perbedaan skor bersifat deskriptif. "
                "Penyebutan suatu tema tidak membuktikan "
                "bahwa tema tersebut menyebabkan skor tertentu."
            )

        else:

            st.info("Data tema tidak tersedia.")


    # ========================================================
    # NEGATIVE RESPONSE ANALYSIS
    # ========================================================

    with st.container(border=True):

        section_title("Ketidakpuasan per Aspek")

        st.caption(
            "Persentase responden yang memberikan "
            "skor 1 atau 2 pada setiap aspek."
        )

        horizontal_chart(
            satisfaction,
            "negative",
            "aspek",
            "evaluation_negative",
            "#B45309",
            True,
            350
        )

        negative_table = satisfaction[
            [
                "aspek",
                "jumlah_negatif",
                "total",
                "negative"
            ]
        ].copy()

        negative_table.columns = [
            "Aspek",
            "Respons Negatif",
            "Total Valid",
            "Persentase Negatif"
        ]

        st.dataframe(
            negative_table,
            hide_index=True,
            use_container_width=True
        )


    # ========================================================
    # MIXED METHODS JOINT DISPLAY
    # ========================================================

    with st.container(border=True):

        section_title("Ringkasan Skor dan Tema")

        st.caption(
            "Integrasi hasil kuantitatif dan tema "
            "komentar dalam kelompok kepuasan yang sama."
        )

        joint_results = []

        for category in category_order:

            subset = df[
                df["kategori_kepuasan"] == category
            ]

            if subset.empty:
                continue

            summary, n_comments = get_theme_summary(
                subset,
                [theme_column]
            )

            top_themes = summary.head(3)

            theme_text = ", ".join(

                f"{row['tema']} ({int(row['jumlah'])})"

                for _, row in top_themes.iterrows()
            )

            joint_results.append({

                "Kelompok": category,

                "Responden": len(subset),

                "Skor rata-rata": round(
                    subset["rata_rata_kepuasan"].mean(),
                    2
                ),

                "Komentar Substantif": n_comments,

                "Tema Dominan": (
                    theme_text
                    if theme_text
                    else "Belum teridentifikasi"
                )
            })

        joint_display = pd.DataFrame(
            joint_results
        )

        st.dataframe(
            joint_display,
            hide_index=True,
            use_container_width=True
        )


    # ========================================================
    # DYNAMIC MIXED METHODS INSIGHTS
    # ========================================================

    section_title("Temuan Analisis Bauran")

    col1, col2 = st.columns(2)

    with col1:

        low_group = df[
            df["kategori_kepuasan"] == "Rendah"
        ]

        low_themes, low_valid = get_theme_summary(
            low_group,
            ["kritik_saran_tema"]
        )

        if not low_themes.empty:

            top_low = low_themes.iloc[0]

            insight_card(

                "Masukan Kelompok Kepuasan Rendah",

                f"Tema {top_low['tema']} muncul pada "
                f"{int(top_low['jumlah'])} dari "
                f"{low_valid} responden dengan "
                f"feedback substantif dalam kelompok "
                f"kepuasan rendah."
            )

        else:

            insight_card(

                "Masukan Kelompok Kepuasan Rendah",

                "Belum tersedia komentar bertema "
                "yang cukup pada kelompok kepuasan rendah."
            )


    with col2:

        high_group = df[
            df["kategori_kepuasan"] == "Tinggi"
        ]

        high_themes, high_valid = get_theme_summary(
            high_group,
            ["hal_terbaik_tema"]
        )

        if not high_themes.empty:

            top_high = high_themes.iloc[0]

            insight_card(

                "Masukan Kelompok Kepuasan Tinggi",

                f"Tema {top_high['tema']} disebutkan oleh "
                f"{int(top_high['jumlah'])} dari "
                f"{high_valid} responden dengan "
                f"feedback substantif sebagai salah satu "
                f"hal terbaik dalam program."
            )

        else:

            insight_card(

                "Masukan Kelompok Kepuasan Tinggi",

                "Belum tersedia komentar bertema "
                "yang cukup pada kelompok kepuasan tinggi."
            )


# ============================================================
    from utils.revisi import actions
    actions(df)

# 11. METHODOLOGY
# ============================================================

st.write("")

with st.expander("Metode Analisis"):

    st.markdown(
        """
        #### Analisis Kuantitatif

        Analisis menggunakan statistik deskriptif,
        distribusi frekuensi, persentase, rata-rata,
        dan Customer Satisfaction Score.

        **CSAT** dihitung dari persentase responden
        yang memberikan skor 4 atau 5.

        #### Kelompok kepuasan

        | Kategori | Skor Komposit |
        |---|---|
        | Tinggi | 4,00–5,00 |
        | Sedang | 3,00–<4,00 |
        | Rendah | 1,00–<3,00 |

        Kategori tersebut merupakan definisi analisis
        berdasarkan rata-rata lima aspek kepuasan.

        #### Analisis Kualitatif

        - Penyeragaman huruf
        - Normalisasi teks
        - Penghapusan kata umum
        - Pengubahan ke kata dasar
        - Frekuensi kata
        - Pengelompokan tema berbasis kata kunci

        Pertanyaan 5.18 digunakan untuk merepresentasikan
        harapan dan usulan kegiatan selanjutnya.

        Pertanyaan 5.22 digunakan untuk merepresentasikan
        kritik dan saran perbaikan.

        #### Analisis Bauran

        Skor kepuasan dan komentar dipasangkan berdasarkan
        baris respons survei yang sama.

        Setiap responden dapat memiliki lebih dari satu
        tema komentar.

        #### Keterbatasan

        Kategorisasi otomatis memerlukan validasi manual.

        Hasil survei menunjukkan persepsi responden.
        Hubungan antartema dan skor kepuasan tidak
        membuktikan hubungan sebab akibat.
        """
    )


footer()