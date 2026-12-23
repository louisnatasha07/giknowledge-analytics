import streamlit as st
import pandas as pd


def reset_filters():

    keys = [
        "overview_date",
        "overview_university",
        "overview_gender",
        "overview_cohort",
        "overview_satisfaction"
    ]

    for key in keys:
        st.session_state.pop(key, None)


def overview_filters(applicants, participants, evaluation):

    applicants = applicants.copy()
    participants = participants.copy()
    evaluation = evaluation.copy()

    min_date = applicants["timestamp"].min().date()
    max_date = applicants["timestamp"].max().date()

    universities = sorted(
        pd.concat([
            applicants["universitas"],
            participants["universitas"]
        ]).dropna().unique().tolist()
    )

    genders = sorted(
        pd.concat([
            applicants["jenis_kelamin"],
            participants["jenis_kelamin"]
        ]).dropna().unique().tolist()
    )

    cohorts = sorted(
        pd.concat([
            applicants["estimasi_angkatan"],
            participants["estimasi_angkatan"]
        ])
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    cohorts.append("Tidak diketahui")

    with st.container(border=True):

        st.markdown("**Dashboard Filters**")

        col1, col2, col3 = st.columns([1.3, 1.5, 1])

        with col1:

            date_range = st.date_input(
                "Registration Period",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                format="DD/MM/YYYY",
                key="overview_date"
            )

        with col2:

            university = st.multiselect(
                "University",
                universities,
                placeholder="All Universities",
                key="overview_university"
            )

        with col3:

            gender = st.multiselect(
                "Gender",
                genders,
                placeholder="All Genders",
                key="overview_gender"
            )

        col4, col5, col6 = st.columns([1.3, 1.5, 1])

        with col4:

            cohort = st.multiselect(
                "Estimated Cohort",
                cohorts,
                placeholder="All Cohorts",
                key="overview_cohort"
            )

        with col5:

            satisfaction = st.multiselect(
                "Satisfaction Level",
                ["Rendah", "Sedang", "Tinggi"],
                placeholder="All Levels",
                key="overview_satisfaction"
            )

        with col6:

            st.write("")

            st.button(
                "Reset Filters",
                icon=":material/restart_alt:",
                use_container_width=True,
                on_click=reset_filters,
                type="primary"
            )

        st.caption(
            "Periode berlaku untuk pendaftar. "
            "Filter demografi berlaku untuk pendaftar dan peserta. "
            "Tingkat kepuasan berlaku untuk evaluasi."
        )

    # Date filter

    date_active = False

    if len(date_range) == 2:

        start, end = date_range

        date_active = (
            start != min_date or end != max_date
        )

        applicants = applicants[
            applicants["timestamp"].dt.date.between(
                start, end
            )
        ]

    elif len(date_range) == 1:

        st.info("Pilih tanggal akhir periode.")

    # University filter

    if university:

        applicants = applicants[
            applicants["universitas"].isin(university)
        ]

        participants = participants[
            participants["universitas"].isin(university)
        ]

    # Gender filter

    if gender:

        applicants = applicants[
            applicants["jenis_kelamin"].isin(gender)
        ]

        participants = participants[
            participants["jenis_kelamin"].isin(gender)
        ]

    # Cohort filter

    if cohort:

        applicants = applicants[
            applicants["estimasi_angkatan"]
            .astype("string")
            .fillna("Tidak diketahui")
            .isin(cohort)
        ]

        participants = participants[
            participants["estimasi_angkatan"]
            .astype("string")
            .fillna("Tidak diketahui")
            .isin(cohort)
        ]

    # Satisfaction filter

    if satisfaction:

        evaluation = evaluation[
            evaluation["kategori_kepuasan"]
            .isin(satisfaction)
        ]

    active_filters = sum([
        date_active,
        bool(university),
        bool(gender),
        bool(cohort),
        bool(satisfaction)
    ])

    return (
        applicants,
        participants,
        evaluation,
        active_filters
    )