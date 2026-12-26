# ============================================================
# GIKNOWLEDGE BUILDING 2025
# PARTICIPANT ANALYTICS
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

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

from utils.data_loader import (
    load_participants,
    load_applicants
)


# ============================================================
# 1. LOAD DATA
# ============================================================

from utils.revisi import campus, education
raw = load_participants()
raw["jenjang"] = education(raw)

applicants_raw = load_applicants()

df = raw.copy()

applicants = applicants_raw.copy()


# ============================================================
# 2. PAGE HEADER
# ============================================================



# ============================================================
# 3. FILTER FUNCTIONS
# ============================================================

def reset_filters():

    for key in list(st.session_state.keys()):

        if key.startswith("participant_filter_"):

            del st.session_state[key]


def get_options(column):

    return sorted(
        raw[column]
        .astype("string")
        .fillna("Tidak diketahui")
        .unique()
        .tolist()
    )


# ============================================================
# 4. INTERACTIVE FILTERS
# ============================================================

with st.container(border=True):

    section_title("Filter Peserta")

    col1, col2, col3 = st.columns(3)

    with col1:

        university = st.multiselect(
            "Institusi",
            get_options("universitas"),
            placeholder="Semua institusi",
            key="participant_filter_university"
        )

    with col2:

        gender = st.multiselect(
            "Jenis Kelamin",
            get_options("jenis_kelamin"),
            placeholder="Semua jenis kelamin",
            key="participant_filter_gender"
        )

    with col3:

        cohort = st.multiselect(
            "Estimasi Angkatan",
            get_options("estimasi_angkatan"),
            placeholder="Semua angkatan",
            key="participant_filter_cohort"
        )

    col4, col5, col6 = st.columns(3)

    with col4:

        faculty = st.multiselect(
            "Fakultas",
            get_options("fakultas"),
            placeholder="Semua fakultas",
            key="participant_filter_faculty"
        )

    with col5:

        major = st.multiselect(
            "Program Studi",
            get_options("program_studi"),
            placeholder="Semua program studi",
            key="participant_filter_major"
        )

    with col6:

        status = st.multiselect(
            "Status Akademik",
            get_options("status"),
            placeholder="Semua status",
            key="participant_filter_status"
        )

    level = st.multiselect("Estimasi jenjang / alumni",get_options("jenjang"),placeholder="Semua jenjang",key="participant_filter_level")
    col7, col8 = st.columns([3, 1])

    with col7:

        st.caption(
            "Filter diterapkan pada data peserta dan "
            "data pembanding pendaftar."
        )

    with col8:

        st.button(
            "Atur Ulang",
            icon=":material/restart_alt:",
            type="primary",
            use_container_width=True,
            on_click=reset_filters,
            key="participant_reset"
        )


# ============================================================
# 5. APPLY FILTERS
# ============================================================

filter_mapping = {

    "universitas": university,

    "jenis_kelamin": gender,

    "estimasi_angkatan": cohort,

    "fakultas": faculty,

    "program_studi": major,

    "status": status, "jenjang": level
}


for column, selected in filter_mapping.items():

    if selected:

        df = df[
            df[column]
            .astype("string")
            .fillna("Tidak diketahui")
            .isin(selected)
        ]

        applicants = applicants[
            applicants[column]
            .astype("string")
            .fillna("Tidak diketahui")
            .isin(selected)
        ]


active_filters = sum(
    bool(value)
    for value in filter_mapping.values()
)


if active_filters:

    st.caption(
        f"{active_filters} filter aktif · "
        f"Menampilkan {len(df)} dari {len(raw)} peserta"
    )


if df.empty:

    st.warning(
        "Tidak ada peserta yang sesuai dengan filter."
    )

    st.stop()


# ============================================================
# 6. HELPER FUNCTIONS
# ============================================================

def frequency_table(data, column):

    result = (
        data[column]
        .astype("string")
        .fillna("Tidak diketahui")
        .value_counts()
        .rename_axis("kategori")
        .reset_index(name="jumlah")
    )

    result["persentase"] = (
        result["jumlah"] / len(data) * 100
    ).round(2)

    return result


def horizontal_chart(
    data,
    column,
    color=PRIMARY,
    top_n=10,
    height=380
):

    summary = (
        frequency_table(data, column)
        .head(top_n)
        .sort_values("jumlah")
    )

    fig = go.Figure()

    fig.add_trace(

        go.Bar(

            x=summary["jumlah"],

            y=summary["kategori"],

            orientation="h",

            marker_color=color,

            text=summary["jumlah"],

            textposition="outside",

            cliponaxis=False,

            customdata=summary[
                ["persentase"]
            ].to_numpy(),

            hovertemplate=(
                "<b>%{y}</b><br>"
                "Peserta: %{x}<br>"
                "Persentase: %{customdata[0]:.2f}%"
                "<extra></extra>"
            )
        )
    )

    fig = style_chart(
        fig,
        height=height
    )

    fig.update_xaxes(

        range=[
            0,
            max(summary["jumlah"].max() * 1.2, 1)
        ],

        showgrid=True,

        gridcolor="#F1F5F9"
    )

    fig.update_yaxes(
        type="category",
        showgrid=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
        key=f"participant_chart_{column}"
    )


# ============================================================
# 7. KPI CARDS
# ============================================================

st.write("")

total_participants = len(df)

total_universities = df["universitas"].nunique()

total_faculties = df["fakultas"].nunique()

total_programs = df["program_studi"].nunique()


col1, col2, col3, col4 = st.columns(4)

with col1:

    kpi_card(
        "Total Peserta",
        f"{total_participants:,}",
        f"Dari {len(raw)} peserta"
    )

with col2:

    kpi_card(
        "Institusi",
        f"{total_universities:,}",
        "Institusi terwakili"
    )

with col3:

    kpi_card(
        "Fakultas",
        f"{total_faculties:,}",
        "Nama fakultas unik"
    )

with col4:

    kpi_card(
        "Program Studi",
        f"{total_programs:,}",
        "Nama prodi unik"
    )


# ============================================================
# 8. PARTICIPANT DEMOGRAPHICS
# ============================================================

st.write("")

section_title("Demografi Peserta")

col1, col2 = st.columns([1, 1.5])

with col1:

    with st.container(border=True):

        section_title("Distribusi Jenis Kelamin")

        st.caption(
            "Komposisi jenis kelamin peserta."
        )

        gender_data = frequency_table(
            df,
            "jenis_kelamin"
        )

        fig = px.pie(

            gender_data,

            names="kategori",

            values="jumlah",

            hole=0.72,

            color="kategori",

            color_discrete_map={
                "Perempuan": "#059669",
                "Laki-laki": "#6EE7B7",
                "Tidak diketahui": "#CBD5E1"
            }
        )

        fig.update_traces(

            textinfo="percent",

            textposition="inside",

            marker=dict(
                line=dict(
                    color="white",
                    width=4
                )
            ),

            hovertemplate=(
                "<b>%{label}</b><br>"
                "%{value} peserta<br>"
                "%{percent}"
                "<extra></extra>"
            )
        )

        fig = style_chart(fig, height=370)

        fig.add_annotation(

            text=f"<b>{len(df)}</b><br>Peserta",

            x=0.5,

            y=0.5,

            showarrow=False,

            font=dict(
                size=18,
                color="#0F172A"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


with col2:

    with st.container(border=True):

        section_title("Asal institusi")
        campus(df)

# 9. SEMESTER & COHORT
# ============================================================

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        section_title("Distribusi Semester")

        st.caption(
            "Distribusi semester peserta berdasarkan data tersedia."
        )

        semester_data = frequency_table(
            df,
            "semester_original"
        )

        fig = px.bar(

            semester_data,

            x="kategori",

            y="jumlah",

            text="jumlah",

            color_discrete_sequence=[PRIMARY],

            labels={
                "kategori": "",
                "jumlah": "Peserta"
            }
        )

        fig.update_traces(

            textposition="outside",

            cliponaxis=False,

            width=0.6,

            hovertemplate=(
                "%{x}<br>"
                "Peserta: %{y}"
                "<extra></extra>"
            )
        )

        fig = style_chart(fig, height=350)

        fig.update_xaxes(
            type="category"
        )

        fig.update_yaxes(
            range=[
                0,
                semester_data["jumlah"].max() * 1.2
            ]
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


with col2:

    with st.container(border=True):

        section_title("Estimasi Angkatan")

        st.caption(
            "Estimasi tahun masuk berdasarkan semester."
        )

        cohort_data = frequency_table(
            df,
            "estimasi_angkatan"
        ).sort_values("kategori")

        fig = px.bar(

            cohort_data,

            x="kategori",

            y="jumlah",

            text="jumlah",

            color_discrete_sequence=[SECONDARY],

            labels={
                "kategori": "",
                "jumlah": "Peserta"
            }
        )

        fig.update_traces(

            textposition="outside",

            cliponaxis=False,

            width=0.6,

            hovertemplate=(
                "Cohort: %{x}<br>"
                "Peserta: %{y}"
                "<extra></extra>"
            )
        )

        fig = style_chart(fig, height=350)

        fig.update_xaxes(type="category")

        fig.update_yaxes(
            range=[
                0,
                cohort_data["jumlah"].max() * 1.2
            ]
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )


# ============================================================
# 10. EDUCATION LEVEL AVAILABILITY
# ============================================================

with st.container(border=True):

    section_title("Estimasi jenjang pendidikan dan alumni")
    st.caption("Jenjang diturunkan dari awalan D1–D4, S1, S2, Magister atau Master pada nama prodi. Alumni dihitung terpisah. Nama prodi tanpa petunjuk tetap belum teridentifikasi.")
    horizontal_chart(df,"jenjang",PRIMARY,10,300)
    st.caption("Data pembanding memakai jenjang yang diisi pendaftar. Perbedaan metode pencatatan perlu dipertimbangkan.")

# 11. FACULTY & MAJOR
# ============================================================

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        section_title("Fakultas Terbanyak")

        st.caption(
            "Sepuluh fakultas dengan peserta terbanyak."
        )

        horizontal_chart(
            df,
            "fakultas",
            PRIMARY,
            10,
            420
        )


with col2:

    with st.container(border=True):

        section_title("Program Studi Terbanyak")

        st.caption(
            "Sepuluh program studi dengan peserta terbanyak."
        )

        horizontal_chart(
            df,
            "program_studi",
            SECONDARY,
            10,
            420
        )


# ============================================================
# 12. APPLICANT VS PARTICIPANT COMPARISON
# ============================================================

st.write("")

section_title("Perbandingan pendaftar dan peserta")
st.info("Angka berasal dari dua daftar tanpa ID penghubung. Dalam satu kategori, peserta bisa lebih banyak daripada pendaftar. Penyebabnya belum dapat dipastikan dari data ini. Gunakan grafik untuk membandingkan komposisi.")

if not applicants.empty:
    x = applicants.universitas.eq("Universitas Gadjah Mada").mean()
    y = df.universitas.eq("Universitas Gadjah Mada").mean()
    insight_card("Proporsi UGM", f"Pendaftar {x:.1%} · Peserta {y:.1%} · Selisih {(y-x)*100:+.2f} poin persentase. Perbandingan ini tidak menunjukkan peluang lolos seleksi.")

with st.container(border=True):

    comparison_options = {

        "Institusi": "universitas",

        "Jenis Kelamin": "jenis_kelamin",

        "Estimasi Angkatan": "estimasi_angkatan",

        "Fakultas": "fakultas",

        "Program Studi": "program_studi"
    }

    col1, col2 = st.columns(2)

    with col1:

        comparison_dimension = st.selectbox(
            "Bandingkan berdasarkan",
            list(comparison_options.keys()),
            key="participant_filter_comparison"
        )

    with col2:

        comparison_mode = st.radio(
            "Ukuran",
            ["Persentase",  "Jumlah"],
            horizontal=True,
            key="participant_filter_measurement"
        )

    column = comparison_options[
        comparison_dimension
    ]

    if not applicants.empty:

        applicant_counts = (
            applicants[column]
            .astype("string")
            .fillna("Tidak diketahui")
            .value_counts()
        )

        participant_counts = (
            df[column]
            .astype("string")
            .fillna("Tidak diketahui")
            .value_counts()
        )

        comparison = pd.concat(
            [
                applicant_counts,
                participant_counts
            ],

            axis=1,

            keys=[
                "Pendaftar",
                "Peserta"
            ]
        ).fillna(0)

        comparison["Pendaftar (%)"] = (
            comparison["Pendaftar"]
            / len(applicants) * 100
        )

        comparison["Peserta (%)"] = (
            comparison["Peserta"]
            / len(df) * 100
        )

        comparison["Selisih (poin persentase)"] = (
            comparison["Peserta (%)"]
            - comparison["Pendaftar (%)"]
        )

        comparison["total"] = (
            comparison["Pendaftar"]
            + comparison["Peserta"]
        )

        lengkap = comparison.sort_values("total", ascending=False)
        st.caption(f"Grafik menampilkan {min(10,len(lengkap))} dari {len(lengkap)} kategori berdasarkan jumlah gabungan pendaftar dan peserta. Buka tabel untuk melihat semua kategori.")
        comparison = (
            comparison
            .sort_values(
                "total",
                ascending=False
            )
            .head(10)
            .sort_values("total")
        )

        fig = go.Figure()

        if comparison_mode == "Persentase":

            x_applicant = comparison["Pendaftar (%)"]

            x_participant = comparison["Peserta (%)"]

            suffix = "%"

        else:

            x_applicant = comparison["Pendaftar"]

            x_participant = comparison["Peserta"]

            suffix = ""


        fig.add_trace(

            go.Bar(

                name="Pendaftar",

                y=comparison.index,

                x=x_applicant,

                orientation="h",

                marker_color="#6EE7B7",

                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Pendaftar: %{x:.2f}"
                    + suffix
                    + "<extra></extra>"
                )
            )
        )

        fig.add_trace(

            go.Bar(

                name="Peserta",

                y=comparison.index,

                x=x_participant,

                orientation="h",

                marker_color=SECONDARY,

                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Peserta: %{x:.2f}"
                    + suffix
                    + "<extra></extra>"
                )
            )
        )

        fig = style_chart(fig, height=480)

        fig.update_layout(
            barmode="group"
        )

        fig.update_xaxes(
            ticksuffix=suffix,
            rangemode="tozero"
        )

        fig.update_yaxes(
            type="category"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            f"Pendaftar: {len(applicants)} · "
            f"Peserta: {len(df)}. "
            "Persentase dihitung terhadap total "
            "masing-masing kelompok."
        )

        with st.expander("Lihat Semua Kategori"):

            st.dataframe(

                lengkap[
                    [
                        "Pendaftar",
                        "Peserta",
                        "Pendaftar (%)",
                        "Peserta (%)",
                        "Selisih (poin persentase)"
                    ]
                ].round(2),

                use_container_width=True
            )

    else:

        st.info(
            "Tidak ada data pendaftar yang sesuai "
            "untuk perbandingan."
        )


# ============================================================
# 13. KEY INSIGHTS
# ============================================================

st.write("")

section_title("Temuan Utama")

university_counts = df["universitas"].value_counts()

known_cohort = df["estimasi_angkatan"].dropna()



col1, col2, col3 = st.columns(3)


with col1:

    if not university_counts.empty:

        dominant_uni = university_counts.index[0]

        percentage = (
            university_counts.iloc[0]
            / len(df) * 100
        )

        insight_card(

            "Keterwakilan Institusi",

            f"{dominant_uni} memiliki proporsi terbesar "
            f"dengan {percentage:.1f}% dari peserta yang sesuai dengan filter."
        )

    else:

        insight_card(
            "Keterwakilan Institusi",
            "Data institusi tidak tersedia."
        )


with col2:

    if not known_cohort.empty:

        counts = known_cohort.value_counts()
        terbesar = ", ".join(str(int(v)) for v in counts[counts == counts.max()].index)
        insight_card("Estimasi angkatan terbanyak", f"Angkatan {terbesar} paling banyak terwakili ({counts.max()} peserta).")
    else:
        st.info("Belum ada estimasi angkatan untuk pilihan ini.")

with col3:
    luar = df["universitas"].dropna()
    if len(luar):
        n = luar.ne("Universitas Gadjah Mada").sum()
        insight_card("Jangkauan luar UGM", f"{n} dari {len(luar)} peserta berasal dari luar UGM.")

st.caption(f"Angkatan dapat diperkirakan untuk {len(known_cohort)} dari {len(df)} peserta berdasarkan semester. Data tanpa estimasi tidak masuk peringkat angkatan.")

# 14. METHODOLOGY
# ============================================================

st.write("")

with st.expander("Catatan Data dan Metode"):

    st.markdown(
        """
        **Jumlah peserta**

        Seluruh baris peserta dipertahankan karena
        tidak tersedia ID individu yang unik.

        **Perbandingan pendaftar**

        Perbandingan menggunakan distribusi agregat
        masing-masing dataset. Hasil ini tidak dapat
        diinterpretasikan sebagai tingkat kelulusan seleksi.

        **Estimasi Angkatan**

        Estimasi menggunakan asumsi progres studi reguler
        pada tahun akademik 2025/2026.

        **Jenjang Pendidikan**

        Jenjang pendidikan peserta tidak tersedia
        secara langsung dalam data sumber.
        """
    )


footer()