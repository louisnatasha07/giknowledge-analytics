# ============================================================
# GIKNOWLEDGE BUILDING 2025
# EXECUTIVE OVERVIEW DASBOR
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.style import (
    load_css,
    page_header,
    kpi_card,
    section_title,
    insight_card,
    sidebar_brand,
    style_chart,
    footer,
    PRIMARY,
    SECONDARY,
    ACCENT,
    MINT,
    CHART_COLORS
)

from utils.data_loader import (
    load_applicants,
    load_participants,
    load_evaluation
)


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="GIKnowledge Analytics",
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. GLOBAL STYLE
# ============================================================

load_css()

st.markdown("""
<style>

[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    border-radius: 10px;
    background-color: #FFFFFF;
}

[data-testid="stDateInput"] [data-baseweb="input"] {
    border-radius: 10px;
    background-color: #FFFFFF;
}

[data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background-color: #D1FAE5;
    color: #065F46;
}

[data-testid="stWidgetLabel"] p {
    font-size: 13px;
    font-weight: 600;
    color: #334155;
}

.filter-heading {
    font-size: 16px;
    font-weight: 700;
    color: #065F46;
    margin-bottom: 5px;
}

.filter-status {
    font-size: 13px;
    color: #047857;
    background-color: #ECFDF5;
    border: 1px solid #D1FAE5;
    border-radius: 10px;
    padding: 10px 16px;
    margin: 4px 0;
}

[data-testid="stBaseButton-primary"] {
    background-color: #059669;
    border-color: #059669;
    border-radius: 10px;
    color: white;
    font-weight: 600;
}

[data-testid="stBaseButton-primary"]:hover {
    background-color: #047857;
    border-color: #047857;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. RESET FILTER FUNCTION
# ============================================================

def reset_overview_filters():

    keys = [
        "overview_date",
        "overview_university",
        "overview_gender",
        "overview_cohort",
        "overview_satisfaction",
        "overview_trend_mode"
    ]

    for key in keys:

        st.session_state.pop(key, None)


# ============================================================
# 4. INTERACTIVE FILTER FUNCTION
# ============================================================

def overview_filters(
    applicants,
    participants,
    evaluation
):

    applicants = applicants.copy()
    participants = participants.copy()
    evaluation = evaluation.copy()

    # Minimum and maximum registration date

    min_date = applicants["timestamp"].min().date()

    max_date = applicants["timestamp"].max().date()


    # Institusi options

    university_options = sorted(
        pd.concat([
            applicants["universitas"],
            participants["universitas"]
        ])
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )


    # Jenis Kelamin options

    gender_options = sorted(
        pd.concat([
            applicants["jenis_kelamin"],
            participants["jenis_kelamin"]
        ])
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )


    # Estimated cohort options

    cohort_options = sorted(
        pd.concat([
            applicants["estimasi_angkatan"],
            participants["estimasi_angkatan"]
        ])
        .dropna()
        .astype(str)
        .unique()
        .tolist(),
        reverse=True
    )

    cohort_options.append("Tidak diketahui")


    # Satisfaction options

    satisfaction_options = [
        "Tinggi",
        "Sedang",
        "Rendah"
    ]


    # ========================================================
    # FILTER CONTAINER
    # ========================================================

    with st.container(border=True):

        st.html(
            '<div class="filter-heading">'
            'Filter Dasbor'
            '</div>'
        )

        col1, col2, col3 = st.columns(
            [1.3, 1.5, 1]
        )

        with col1:

            date_range = st.date_input(
                "Periode Pendaftaran",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                format="DD/MM/YYYY",
                key="overview_date",
                help="Filter periode pendaftaran."
            )

        with col2:

            selected_university = st.multiselect(
                "Institusi",
                options=university_options,
                placeholder="Semua institusi",
                key="overview_university"
            )

        with col3:

            selected_gender = st.multiselect(
                "Jenis Kelamin",
                options=gender_options,
                placeholder="Semua jenis kelamin",
                key="overview_gender"
            )


        col4, col5, col6 = st.columns(
            [1.3, 1.5, 1]
        )

        with col4:

            selected_cohort = st.multiselect(
                "Estimasi Angkatan",
                options=cohort_options,
                placeholder="Semua angkatan",
                key="overview_cohort",
                help=(
                    "Estimasi tahun masuk berdasarkan "
                    "semester ganjil 2025/2026."
                )
            )

        with col5:

            selected_satisfaction = st.multiselect(
                "Tingkat Kepuasan",
                options=satisfaction_options,
                placeholder="Semua tingkat kepuasan",
                key="overview_satisfaction",
                help=(
                    "Filter ini hanya berlaku untuk "
                    "data survei evaluasi."
                )
            )

        with col6:

            st.html(
                '<div style="height:24px"></div>'
            )

            st.button(
                "Atur Ulang",
                icon=":material/restart_alt:",
                type="primary",
                use_container_width=True,
                on_click=reset_overview_filters,
                key="reset_overview_button"
            )

        st.caption(
            "Periode berlaku untuk pendaftar. "
            "Filter demografi berlaku untuk pendaftar dan peserta. "
            "Tingkat kepuasan berlaku untuk data evaluasi."
        )


    # ========================================================
    # APPLY REGISTRATION DATE FILTER
    # ========================================================

    date_active = False

    start_date = min_date
    end_date = max_date

    if len(date_range) == 2:

        start_date, end_date = date_range

        date_active = (
            start_date != min_date
            or end_date != max_date
        )

        applicants = applicants[
            applicants["timestamp"]
            .dt.date
            .between(start_date, end_date)
        ]

    elif len(date_range) == 1:

        st.info(
            "Silakan pilih tanggal akhir periode."
        )


    # ========================================================
    # APPLY UNIVERSITY FILTER
    # ========================================================

    if selected_university:

        applicants = applicants[
            applicants["universitas"]
            .isin(selected_university)
        ]

        participants = participants[
            participants["universitas"]
            .isin(selected_university)
        ]


    # ========================================================
    # APPLY GENDER FILTER
    # ========================================================

    if selected_gender:

        applicants = applicants[
            applicants["jenis_kelamin"]
            .isin(selected_gender)
        ]

        participants = participants[
            participants["jenis_kelamin"]
            .isin(selected_gender)
        ]


    # ========================================================
    # APPLY COHORT FILTER
    # ========================================================

    if selected_cohort:

        applicants = applicants[
            applicants["estimasi_angkatan"]
            .astype("string")
            .fillna("Tidak diketahui")
            .isin(selected_cohort)
        ]

        participants = participants[
            participants["estimasi_angkatan"]
            .astype("string")
            .fillna("Tidak diketahui")
            .isin(selected_cohort)
        ]


    # ========================================================
    # APPLY SATISFACTION FILTER
    # ========================================================

    if selected_satisfaction:

        evaluation = evaluation[
            evaluation["kategori_kepuasan"]
            .isin(selected_satisfaction)
        ]


    # ========================================================
    # COUNT ACTIVE FILTERS
    # ========================================================

    active_filters = sum([
        date_active,
        bool(selected_university),
        bool(selected_gender),
        bool(selected_cohort),
        bool(selected_satisfaction)
    ])

    return (
        applicants,
        participants,
        evaluation,
        active_filters,
        start_date,
        end_date
    )


# ============================================================
# 5. DYNAMIC SATISFACTION CALCULATION
# ============================================================

def calculate_satisfaction(evaluation):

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

    results = []

    for column, label in satisfaction_mapping.items():

        scores = pd.to_numeric(
            evaluation[column],
            errors="coerce"
        ).dropna()

        csat = (
            (scores >= 4).mean() * 100
            if not scores.empty
            else float("nan")
        )

        results.append({

            "aspek": label,

            "csat_persen": round(csat, 2),

            "rata_rata": round(
                scores.mean(), 2
            ),

            "jumlah_responden": len(scores)
        })

    return pd.DataFrame(results)


# ============================================================
# 6. DYNAMIC PROGRAM IMPACT
# ============================================================

def calculate_impact(evaluation):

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
            "Dampak Program",
            [
                "Berdampak",
                "Sangat berdampak"
            ]
        ),

        "jadwal_durasi": (
            "Jadwal dan Durasi",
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

    results = []

    for column, (label, answers) in impact_mapping.items():

        valid = evaluation[column].dropna()

        positive = valid.isin(answers).sum()

        percentage = (
            positive / len(valid) * 100
            if len(valid) > 0
            else float("nan")
        )

        results.append({

            "indikator": label,

            "jumlah_positif": positive,

            "total_valid": len(valid),

            "persentase_positif": round(
                percentage, 2
            )
        })

    return pd.DataFrame(results)


# ============================================================
# 7. DYNAMIC REGISTRATION TREND
# ============================================================

def calculate_registration(
    applicants,
    start_date,
    end_date
):

    date_index = pd.date_range(
        start=start_date,
        end=end_date,
        freq="D"
    )

    registration = (
        applicants["timestamp"]
        .dt.normalize()
        .value_counts()
        .reindex(date_index, fill_value=0)
        .rename_axis("timestamp")
        .reset_index(name="jumlah")
    )

    registration["kumulatif"] = (
        registration["jumlah"].cumsum()
    )

    return registration


# ============================================================
# 8. EXECUTIVE OVERVIEW
# ============================================================

def overview():

    # ========================================================
    # LOAD DATA
    # ========================================================

    applicants_raw = load_applicants()

    participants_raw = load_participants()

    evaluation_raw = load_evaluation()


    # ========================================================
    # PAGE HEADER
    # ========================================================

    page_header(
        "Ringkasan Program",
        "GIKnowledge Building 2025 · Partisipasi dan evaluasi program"
    )


    # ========================================================
    # INTERACTIVE FILTERS
    # ========================================================

    (
        applicants,
        participants,
        evaluation,
        active_filters,
        start_date,
        end_date
    ) = overview_filters(
        applicants_raw,
        participants_raw,
        evaluation_raw
    )


    # ========================================================
    # ACTIVE FILTER NOTIFICATION
    # ========================================================

    if active_filters > 0:

        st.html(
            f'<div class="filter-status">'
            f'<b>{active_filters} filter aktif</b>'
            f' &nbsp; · &nbsp; '
            f'{len(applicants)} pendaftar'
            f' &nbsp; · &nbsp; '
            f'{len(participants)} peserta'
            f' &nbsp; · &nbsp; '
            f'{len(evaluation)} respons survei'
            f'</div>'
        )

    st.write("")


    # ========================================================
    # CALCULATE DYNAMIC DATA
    # ========================================================

    registration = calculate_registration(
        applicants,
        start_date,
        end_date
    )

    satisfaction = calculate_satisfaction(
        evaluation
    )

    impact = calculate_impact(
        evaluation
    )


    # ========================================================
    # KPI CALCULATION
    # ========================================================

    total_applicants = len(applicants)

    total_participants = len(participants)

    total_responses = len(evaluation)

    total_universities = applicants[
        "universitas"
    ].nunique()

    average_satisfaction = evaluation[
        "rata_rata_kepuasan"
    ].mean()

    satisfaction_value = (
        f"{average_satisfaction:.2f} / 5"
        if pd.notna(average_satisfaction)
        else "N/A"
    )


    # ========================================================
    # KPI CARDS
    # ========================================================

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        kpi_card(
            "Total Pendaftar",
            f"{total_applicants:,}",
            f"Dari {total_universities} institusi"
        )

    with col2:

        kpi_card(
            "Total Peserta",
            f"{total_participants:,}",
            f"Dari {len(participants_raw)} peserta"
        )

    with col3:

        kpi_card(
            "Respons Survei",
            f"{total_responses:,}",
            f"Dari {len(evaluation_raw)} respons"
        )

    with col4:

        kpi_card(
            "Rata-rata Kepuasan",
            satisfaction_value,
            "Lima aspek evaluasi"
        )


    # ========================================================
    # EMPTY DATA NOTIFICATION
    # ========================================================

    if applicants.empty:

        st.warning(
            "Tidak ada pendaftar yang sesuai "
            "dengan kombinasi filter."
        )

    if participants.empty:

        st.warning(
            "Tidak ada peserta yang sesuai "
            "dengan kombinasi filter."
        )

    if evaluation.empty:

        st.warning(
            "Tidak ada respons evaluasi "
            "yang sesuai dengan filter."
        )

    st.write("")


    # ========================================================
    # 9. REGISTRATION TREND
    # ========================================================

    col1, col2 = st.columns([2, 1])

    with col1:

        with st.container(border=True):

            section_title("Tren Pendaftaran")

            st.caption(
                "Perkembangan jumlah pendaftar "
                "selama periode registrasi."
            )

            mode = st.radio(
                "Tampilan pendaftaran",
                ["Harian", "Kumulatif"],
                horizontal=True,
                label_visibility="collapsed",
                key="overview_trend_mode"
            )

            if not applicants.empty:

                y_column = (
                    "jumlah"
                    if mode == "Harian"
                    else "kumulatif"
                )

                fig = go.Figure()

                fig.add_trace(

                    go.Scatter(

                        x=registration["timestamp"],

                        y=registration[y_column],

                        mode="lines+markers",

                        line=dict(
                            color=PRIMARY,
                            width=3
                        ),

                        marker=dict(
                            size=5,
                            color=PRIMARY
                        ),

                        fill="tozeroy",

                        fillcolor="rgba(5,150,105,0.10)",

                        hovertemplate=(
                            "<b>%{x|%d %B %Y}</b><br>"
                            "Pendaftar: %{y}"
                            "<extra></extra>"
                        )
                    )
                )

                fig = style_chart(
                    fig,
                    height=330
                )

                fig.update_layout(
                    showlegend=False,
                    hovermode="x unified"
                )

                fig.update_xaxes(
                    tickformat="%d %b"
                )

                fig.update_yaxes(
                    rangemode="tozero",
                    tickformat=",d"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={
                        "displayModeBar": False
                    }
                )

            else:

                st.info(
                    "Data pendaftaran tidak tersedia."
                )


    # ========================================================
    # 10. GENDER DISTRIBUTION
    # ========================================================

    with col2:

        with st.container(border=True):

            section_title("Jenis Kelamin Pendaftar")

            st.caption(
                "Komposisi jenis kelamin pendaftar."
            )

            if not applicants.empty:

                gender = (
                    applicants["jenis_kelamin"]
                    .fillna("Tidak diketahui")
                    .value_counts()
                    .rename_axis("gender")
                    .reset_index(name="jumlah")
                )

                fig = px.pie(

                    gender,

                    names="gender",

                    values="jumlah",

                    hole=0.72,

                    color="gender",

                    color_discrete_map={
                        "Perempuan": "#059669",
                        "Laki-laki": "#6EE7B7",
                        "Tidak diketahui": "#CBD5E1"
                    }
                )

                fig.update_traces(

                    textposition="inside",

                    textinfo="percent",

                    marker=dict(

                        line=dict(
                            color="white",
                            width=4
                        )
                    ),

                    hovertemplate=(
                        "<b>%{label}</b><br>"
                        "%{value} pendaftar<br>"
                        "%{percent}"
                        "<extra></extra>"
                    )
                )

                fig = style_chart(
                    fig,
                    height=370
                )

                fig.add_annotation(

                    text=(
                        f"<b>{total_applicants}</b>"
                        f"<br>Pendaftar"
                    ),

                    x=0.5,

                    y=0.5,

                    showarrow=False,

                    font=dict(
                        size=19,
                        color="#0F172A"
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={
                        "displayModeBar": False
                    }
                )

            else:

                st.info(
                    "Data demografi tidak tersedia."
                )


    st.write("")


    # ========================================================
    # 11. SATISFACTION BY ASPECT
    # ========================================================

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            section_title("Kepuasan per Aspek")

            st.caption(
                "Persentase responden yang memilih "
                "puas atau sangat puas."
            )

            satisfaction_chart = (
                satisfaction
                .dropna(subset=["csat_persen"])
                .sort_values("csat_persen")
            )

            if not satisfaction_chart.empty:

                fig = go.Figure()

                fig.add_trace(

                    go.Bar(

                        x=satisfaction_chart[
                            "csat_persen"
                        ],

                        y=satisfaction_chart[
                            "aspek"
                        ],

                        orientation="h",

                        text=[
                            f"{value:.1f}%"
                            for value
                            in satisfaction_chart[
                                "csat_persen"
                            ]
                        ],

                        textposition="outside",

                        marker_color=PRIMARY,

                        width=0.55,

                        customdata=satisfaction_chart[
                            [
                                "jumlah_responden",
                                "rata_rata"
                            ]
                        ].to_numpy(),

                        hovertemplate=(
                            "<b>%{y}</b><br>"
                            "CSAT: %{x:.2f}%<br>"
                            "Respons: %{customdata[0]}<br>"
                            "Rata-rata: %{customdata[1]:.2f}"
                            "<extra></extra>"
                        )
                    )
                )

                fig = style_chart(
                    fig,
                    height=330
                )

                fig.update_xaxes(

                    range=[0, 115],

                    tickvals=[0, 25, 50, 75, 100],

                    ticksuffix="%",

                    showgrid=True,

                    gridcolor="#F1F5F9"
                )

                fig.update_yaxes(
                    showgrid=False
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={
                        "displayModeBar": False
                    }
                )

                st.caption(
                    f"Berdasarkan {len(evaluation)} respons survei."
                )

            else:

                st.info(
                    "Data kepuasan tidak tersedia."
                )


    # ========================================================
    # 12. PROGRAM IMPACT
    # ========================================================

    with col2:

        with st.container(border=True):

            section_title("Dampak Program")

            st.caption(
                "Persentase jawaban positif "
                "pada setiap indikator."
            )

            impact_chart = (
                impact
                .dropna(subset=["persentase_positif"])
                .sort_values("persentase_positif")
            )

            if not impact_chart.empty:

                fig = go.Figure()

                fig.add_trace(

                    go.Bar(

                        x=impact_chart[
                            "persentase_positif"
                        ],

                        y=impact_chart[
                            "indikator"
                        ],

                        orientation="h",

                        text=[
                            f"{value:.1f}%"
                            for value
                            in impact_chart[
                                "persentase_positif"
                            ]
                        ],

                        textposition="outside",

                        marker_color=SECONDARY,

                        width=0.55,

                        customdata=impact_chart[
                            [
                                "jumlah_positif",
                                "total_valid"
                            ]
                        ].to_numpy(),

                        hovertemplate=(
                            "<b>%{y}</b><br>"
                            "Positif: %{x:.2f}%<br>"
                            "Respons: %{customdata[0]}"
                            " / %{customdata[1]}"
                            "<extra></extra>"
                        )
                    )
                )

                fig = style_chart(
                    fig,
                    height=330
                )

                fig.update_xaxes(

                    range=[0, 115],

                    tickvals=[0, 25, 50, 75, 100],

                    ticksuffix="%",

                    showgrid=True,

                    gridcolor="#F1F5F9"
                )

                fig.update_yaxes(
                    showgrid=False
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={
                        "displayModeBar": False
                    }
                )

                st.caption(
                    f"Berdasarkan {len(evaluation)} respons survei."
                )

            else:

                st.info(
                    "Data dampak tidak tersedia."
                )


    # ========================================================
    # 13. DYNAMIC KEY INSIGHTS
    # ========================================================

    st.write("")

    section_title("Temuan Utama")
    if not evaluation.empty:
        m = evaluation.kepuasan_mentor_score.dropna().ge(4).mean()
        r = evaluation.rekomendasi.dropna().isin(["Direkomendasikan","Sangat direkomendasikan"]).mean()
        insight_card("Penilaian mentor dan rekomendasi", f"{m:.1%} puas dengan mentor dan {r:.1%} merekomendasikan program. Selisih {abs(m-r)*100:.1f} poin persentase. Tinjau alasan rekomendasi bersama saran perbaikan untuk memahami pengalaman peserta.")

    col1, col2, col3 = st.columns(3)


    # Puncak Pendaftaran

    with col1:

        if not applicants.empty:

            peak = registration.loc[
                registration["jumlah"].idxmax()
            ]

            peak_percentage = (
                peak["jumlah"]
                / len(applicants)
                * 100
            )

            insight_card(

                "Puncak Pendaftaran",

                f"Pendaftaran tertinggi terjadi pada "
                f"{peak['timestamp'].strftime('%d-%m-%Y')} "
                f"dengan {int(peak['jumlah'])} pendaftar, "
                f"mencakup {peak_percentage:.1f}% "
                f"dari total pendaftar terpilih."
            )

        else:

            insight_card(
                "Puncak Pendaftaran",
                "Data tidak tersedia untuk filter ini."
            )


    # Demografi Pendaftar

    with col2:

        university_counts = (
            applicants["universitas"]
            .dropna()
            .value_counts()
        )

        if not university_counts.empty:

            top_university = university_counts.index[0]

            top_percentage = (
                university_counts.iloc[0]
                / len(applicants)
                * 100
            )

            insight_card(

                "Demografi Pendaftar",

                f"{top_university} memiliki proporsi "
                f"pendaftar terbesar dalam data terpilih, "
                f"yaitu {top_percentage:.1f}% dari "
                f"{len(applicants)} pendaftar."
            )

        else:

            insight_card(
                "Demografi Pendaftar",
                "Data tidak tersedia untuk filter ini."
            )


    # Satisfaction Insight

    with col3:

        valid_satisfaction = satisfaction.dropna(
            subset=["csat_persen"]
        )

        if not valid_satisfaction.empty:

            highest_score = (
                valid_satisfaction[
                    "csat_persen"
                ].max()
            )

            highest_aspects = valid_satisfaction.loc[
                valid_satisfaction["csat_persen"]
                == highest_score,
                "aspek"
            ].tolist()

            insight_card(

                "Kepuasan Tertinggi",

                f"Aspek {', '.join(highest_aspects)} "
                f"memperoleh tingkat kepuasan tertinggi "
                f"sebesar {highest_score:.2f}% "
                f"berdasarkan respons evaluasi terpilih."
            )

        else:

            insight_card(
                "Kepuasan Tertinggi",
                "Data evaluasi tidak tersedia."
            )


    # ========================================================
    # 14. METHODOLOGY
    # ========================================================

    st.write("")

    with st.expander(
        "Sumber Data dan Metode",
        icon=":material/info:"
    ):

        st.markdown(
            """
            #### Sumber data

            Master Data GIKnowledge Building 2025.

            - Data Pendaftar
            - Data Peserta
            - Survei Evaluasi Program

            #### Definisi indikator

            **Total Pendaftar**

            Jumlah baris pendaftaran yang memenuhi filter.

            **Total Peserta**

            Jumlah baris peserta yang memenuhi filter.

            **Respons Survei**

            Jumlah respons evaluasi setelah menghapus
            baris yang sepenuhnya kosong.

            **Rata-rata Kepuasan**

            Rata-rata komposit lima aspek kepuasan
            dengan skala 1–5.

            - Mentor
            - Metode pembelajaran
            - Materi
            - Fasilitas
            - Tim GIK

            **Customer Satisfaction Score (CSAT)**

            Persentase jawaban puas dan sangat puas
            dibandingkan seluruh jawaban valid.

            #### Klasifikasi kepuasan

            | Kategori | Skor komposit |
            |---|---|
            | Tinggi | 4,00–5,00 |
            | Sedang | 3,00–<4,00 |
            | Rendah | 1,00–<3,00 |

            Pengelompokan ini merupakan definisi analisis
            yang digunakan dalam dashboard.

            #### Cakupan filter

            - Periode Pendaftaran berlaku untuk pendaftar.
            - Institusi, Jenis Kelamin, dan Estimasi Angkatan
              berlaku untuk pendaftar dan peserta.
            - Tingkat Kepuasan berlaku untuk evaluasi.

            #### Keterbatasan data

            Dataset tidak memiliki ID unik bersama untuk
            menghubungkan individu antardataset.

            Tahun angkatan merupakan estimasi berdasarkan
            semester ganjil tahun akademik 2025/2026
            dengan asumsi progres studi reguler.

            Dampak program diukur berdasarkan persepsi
            responden survei.
            """
        )


    # ========================================================
    # 15. FOOTER
    # ========================================================

    footer()


# ============================================================
# 16. SIDEBAR NAVIGATION
# ============================================================

sidebar_brand()

navigation = st.navigation({

    "DASBOR": [

        st.Page(
            overview,
            title="Ringkasan",
            icon=":material/dashboard:",
            default=True
        ),

        st.Page(
            "page/01_Applicants.py",
            title="Pendaftar",
            icon=":material/group_add:"
        ),

        st.Page(
            "page/02_Participants.py",
            title="Peserta",
            icon=":material/groups:"
        ),

        st.Page(
            "page/03_Evaluation.py",
            title="Evaluasi",
            icon=":material/analytics:"
        )
    ]
})


# ============================================================
# 17. SIDEBAR INFORMATION
# ============================================================

st.sidebar.divider()

st.sidebar.caption("INFORMASI PROGRAM")

st.sidebar.markdown(
    "**GIKnowledge Building 2025**"
)

st.sidebar.caption(
    "Universitas Gadjah Mada"
)

st.sidebar.divider()

st.sidebar.caption(
    "Studi Kasus Analisis Data"
)


# ============================================================
# 18. RUN APPLICATION
# ============================================================

navigation.run()