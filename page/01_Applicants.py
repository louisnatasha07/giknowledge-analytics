# ============================================================
# GIKNOWLEDGE BUILDING 2025
# APPLICANT ANALYTICS
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.style import (
    page_header,
    kpi_card,
    section_title,
    insight_card,
    style_chart,
    footer,
    PRIMARY,
    SECONDARY,
    CHART_COLORS
)

from utils.data_loader import load_applicants


# ============================================================
# 1. LOAD DATA
# ============================================================

from utils.revisi import channels, campus
raw = load_applicants()
kanal = (
    raw["sumber_informasi"]
    .fillna("")
    .str.get_dummies(sep="|")
    .astype(bool)
)

df = raw.copy()


# ============================================================
# 2. PAGE HEADER
# ============================================================

page_header(
    "Profil Pendaftar",
    "Profil pendaftar, waktu pendaftaran, dan jangkauan promosi."
)


# ============================================================
# 3. FILTER FUNCTIONS
# ============================================================

def reset_filters():

    for key in list(st.session_state.keys()):

        if key.startswith("applicant_filter_"):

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

min_date = raw["timestamp"].min().date()
max_date = raw["timestamp"].max().date()

with st.container(border=True):

    section_title("Filter Pendaftar")

    col1, col2, col3 = st.columns(3)

    with col1:

        date_range = st.date_input(
            "Periode Pendaftaran",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            format="DD/MM/YYYY",
            key="applicant_filter_date"
        )

    with col2:

        university = st.multiselect(
            "Institusi",
            get_options("universitas"),
            placeholder="Semua institusi",
            key="applicant_filter_university"
        )

    with col3:

        gender = st.multiselect(
            "Jenis Kelamin",
            get_options("jenis_kelamin"),
            placeholder="Semua jenis kelamin",
            key="applicant_filter_gender"
        )

    col4, col5, col6 = st.columns(3)

    with col4:

        education = st.multiselect(
            "Jenjang Pendidikan",
            get_options("jenjang"),
            placeholder="Semua jenjang",
            key="applicant_filter_education"
        )

    with col5:

        cohort = st.multiselect(
            "Estimasi Angkatan",
            get_options("estimasi_angkatan"),
            placeholder="Semua angkatan",
            key="applicant_filter_cohort"
        )

    with col6:

        faculty = st.multiselect(
            "Fakultas",
            get_options("fakultas"),
            placeholder="Semua fakultas",
            key="applicant_filter_faculty"
        )

    col7, col8, col9 = st.columns(3)

    with col7:

        major = st.multiselect(
            "Program Studi",
            get_options("program_studi"),
            placeholder="Semua program studi",
            key="applicant_filter_major"
        )

    with col8:

        source = st.multiselect(
            "Kanal Informasi",
            kanal.columns.tolist(),
            placeholder="Semua kanal",
            key="applicant_filter_source"
        )

    with col9:

        st.write("")

        st.button(
            "Atur Ulang",
            icon=":material/restart_alt:",
            type="primary",
            use_container_width=True,
            on_click=reset_filters,
            key="applicant_reset"
        )


# ============================================================
# 5. APPLY FILTERS
# ============================================================

start_date = min_date
end_date = max_date

if len(date_range) == 2:

    start_date, end_date = date_range

    df = df[
        df["timestamp"]
        .dt.date
        .between(start_date, end_date)
    ]

elif len(date_range) == 1:

    st.info("Silakan pilih tanggal akhir periode.")


filter_mapping = {

    "universitas": university,

    "jenis_kelamin": gender,

    "jenjang": education,

    "estimasi_angkatan": cohort,

    "fakultas": faculty,

    "program_studi": major,


}


for column, selected in filter_mapping.items():

    if selected:

        df = df[
            df[column]
            .astype("string")
            .fillna("Tidak diketahui")
            .isin(selected)
        ]


if source:
    df = df.loc[kanal.loc[df.index,source].any(axis=1)]
active_filters = int(bool(source)) + sum(
    bool(value)
    for value in filter_mapping.values()
)

active_filters += int(
    start_date != min_date
    or end_date != max_date
)


if active_filters:

    st.caption(
        f"{active_filters} filter aktif · "
        f"Menampilkan {len(df)} dari {len(raw)} pendaftar"
    )


if df.empty:

    st.warning(
        "Tidak ada pendaftar yang sesuai dengan filter."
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

    summary = frequency_table(
        data,
        column
    )

    summary = (
        summary.head(top_n)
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
                "Pendaftar: %{x}<br>"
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
        showgrid=False,
        type="category"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False},
        key=f"app_chart_{column}"
    )


# ============================================================
# 7. KPI CARDS
# ============================================================

total_applicants = len(df)

total_universities = df["universitas"].nunique()

total_faculties = df["fakultas"].nunique()

total_programs = df["program_studi"].nunique()


st.write("")

col1, col2, col3, col4 = st.columns(4)

with col1:

    kpi_card(
        "Total Pendaftar",
        f"{total_applicants:,}",
        f"Dari {len(raw)} pendaftaran"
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
# 8. DEMOGRAPHIC DISTRIBUTION
# ============================================================

st.write("")

section_title("Demografi Pendaftar")

col1, col2 = st.columns([1, 1.5])


# Jenis Kelamin distribution

with col1:

    with st.container(border=True):

        section_title("Distribusi Jenis Kelamin")

        st.caption("Distribusi jenis kelamin pendaftar.")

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

        fig = style_chart(fig, height=360)

        fig.add_annotation(

            text=f"<b>{len(df)}</b><br>Pendaftar",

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
            config={"displayModeBar": False}
        )


# Education distribution

with col2:

    with st.container(border=True):

        section_title("Jenjang Pendidikan")

        st.caption(
            "Distribusi jenjang pendidikan pendaftar."
        )

        horizontal_chart(
            df,
            "jenjang",
            PRIMARY,
            height=360
        )


# ============================================================
# 9. UNIVERSITY & COHORT
# ============================================================

col1, col2 = st.columns([1.5, 1])

with col1:

    with st.container(border=True):

        section_title("Asal institusi")
        campus(df)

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

            color_discrete_sequence=[PRIMARY],

            labels={
                "kategori": "",
                "jumlah": "Pendaftar"
            }
        )

        fig.update_traces(

            textposition="outside",

            cliponaxis=False,

            width=0.6,

            hovertemplate=(
                "Cohort: %{x}<br>"
                "Pendaftar: %{y}"
                "<extra></extra>"
            )
        )

        fig = style_chart(fig, height=400)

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
# 10. FACULTY & STUDY PROGRAM
# ============================================================

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        section_title("Fakultas Terbanyak")

        st.caption(
            "Sepuluh fakultas dengan pendaftar terbanyak."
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
            "Sepuluh program studi dengan pendaftar terbanyak."
        )

        horizontal_chart(
            df,
            "program_studi",
            SECONDARY,
            10,
            420
        )


# ============================================================
# 11. REGISTRATION TREND
# ============================================================

st.write("")

section_title("Pola Pendaftaran")

date_index = pd.date_range(
    start=start_date,
    end=end_date,
    freq="D"
)

daily = (
    df["timestamp"]
    .dt.normalize()
    .value_counts()
    .reindex(date_index, fill_value=0)
    .rename_axis("tanggal")
    .reset_index(name="jumlah")
)

daily["kumulatif"] = daily["jumlah"].cumsum()


with st.container(border=True):

    section_title("Tren Pendaftaran")

    st.caption(
        "Tren pendaftaran berdasarkan periode terpilih."
    )

    mode = st.radio(
        "Jenis tren",
        ["Harian", "Kumulatif"],
        horizontal=True,
        label_visibility="collapsed",
        key="applicant_filter_trend"
    )

    y_column = (
        "jumlah"
        if mode == "Harian"
        else "kumulatif"
    )

    fig = go.Figure()

    fig.add_trace(

        go.Scatter(

            x=daily["tanggal"],

            y=daily[y_column],

            mode="lines+markers",

            line=dict(
                color=PRIMARY,
                width=3
            ),

            marker=dict(
                size=6,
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

    fig = style_chart(fig, height=350)

    fig.update_xaxes(
        tickformat="%d %b"
    )

    fig.update_yaxes(
        rangemode="tozero"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# ============================================================
# 12. REGISTRATION HEATMAP
# ============================================================

day_order = [
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu"
]

heatmap = pd.crosstab(
    df["hari"],
    df["jam"]
).reindex(
    index=day_order,
    columns=range(24),
    fill_value=0
)


with st.container(border=True):

    section_title("Peta Waktu Pendaftaran")

    st.caption(
        "Semakin gelap warna hijau, semakin banyak "
        "pendaftaran pada hari dan jam tersebut."
    )

    fig = go.Figure(

        data=go.Heatmap(

            z=heatmap.values,

            x=[
                f"{hour:02d}:00"
                for hour in range(24)
            ],

            y=day_order,

            colorscale=[
                [0.00, "#F0FDF4"],
                [0.25, "#A7F3D0"],
                [0.50, "#34D399"],
                [0.75, "#059669"],
                [1.00, "#065F46"]
            ],

            zmin=0,

            xgap=3,

            ygap=3,

            colorbar=dict(
                title="Pendaftar"
            ),

            hovertemplate=(
                "<b>%{y}</b><br>"
                "Jam: %{x}<br>"
                "Pendaftar: %{z}"
                "<extra></extra>"
            )
        )
    )

    fig = style_chart(fig, height=390)

    fig.update_yaxes(
        autorange="reversed"
    )

    fig.update_xaxes(
        tickangle=-45
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# ============================================================
# 13. INFORMATION SOURCE
# ============================================================

with st.container(border=True):

    section_title("Kanal informasi")
    st.caption("Satu orang dihitung sekali per kanal. Jika beberapa kanal dipilih, cukup satu yang cocok. Grafik juga menampilkan kanal lain yang mereka sebutkan.")
    counts = kanal.loc[df.index].sum().astype(int)
    counts = counts[counts.gt(0)].sort_values()
    if len(counts):
        fig = px.bar(x=counts.values, y=counts.index, orientation='h', text=counts.values,
                     color_discrete_sequence=[PRIMARY], labels={'x':'Pendaftar','y':''})
        fig.update_traces(hovertemplate='%{y} · %{x} pendaftar<extra></extra>')
        st.plotly_chart(style_chart(fig,max(310,33*len(counts))),use_container_width=True)
        st.caption(f"{counts.idxmax()} disebut oleh {counts.max()} dari {len(df)} pendaftar ({counts.max()/len(df):.1%}).")

# 14. KEY INSIGHTS
# ============================================================

st.write("")

section_title("Temuan Utama")

peak_date = daily.loc[
    daily["jumlah"].idxmax()
]

hourly = df["timestamp"].dt.hour.value_counts()

peak_hour = hourly.idxmax()

university_counts = df["universitas"].value_counts()


col1, col2, col3 = st.columns(3)

with col1:

    insight_card(

        "Tanggal Teramai",

        f"Pendaftaran tertinggi terjadi pada "
        f"{peak_date['tanggal'].strftime('%d-%m-%Y')} "
        f"dengan {int(peak_date['jumlah'])} pendaftar ({peak_date['jumlah']/len(df):.1%}). Uji pengingat sebelum periode puncak."
    )


with col2:

    insight_card(

        "Jam Teramai",

        f"Jam {peak_hour:02d}.00–{peak_hour:02d}.59 "
        f"mencatat jumlah pendaftaran tertinggi, "
        f"yaitu {hourly.max()} pendaftar."
    )


with col3:

    if not university_counts.empty:

        top_uni = university_counts.index[0]

        percentage = (
            university_counts.iloc[0]
            / len(df) * 100
        )

        insight_card(

            "Keterwakilan Institusi",

            f"{top_uni} menyumbang "
            f"{percentage:.1f}% dari seluruh "
            f"pendaftar dalam data terpilih."
        )

    else:

        insight_card(
            "Keterwakilan Institusi",
            "Data institusi tidak tersedia."
        )


# ============================================================
# 15. METHODOLOGY
# ============================================================

st.write("")

with st.expander("Catatan Data dan Metode"):

    st.markdown(
        """
        **Estimasi Angkatan**

        Tahun angkatan diestimasi berdasarkan semester
        ganjil tahun akademik 2025/2026 dengan asumsi
        progres studi reguler.

        **Data kosong**

        Informasi yang tidak tersedia dipertahankan
        sebagai kategori Tidak diketahui.

        **Kanal Informasi**

        Kanal dikenali melalui kata kunci. Total persentase bisa melebihi 100%.

        **Peta Waktu Pendaftaran**

        Heatmap menunjukkan jumlah pendaftaran kumulatif
        menurut hari dan jam pada periode terpilih.
        """
    )


footer()