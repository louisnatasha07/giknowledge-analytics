# ============================================================
# GIKNOWLEDGE BUILDING 2025
# STREAMLIT DATA LOADER
# ============================================================

import streamlit as st
import pandas as pd
from utils.institusi import normalisasi_institusi

import base64
import gzip
import io


# ============================================================
# 1. READ DEPLOYMENT DATA
# ============================================================

def read_deployment_data(key):

    try:

        encoded_data = st.secrets["gik"][key]

    except (KeyError, FileNotFoundError):

        st.error(
            "Konfigurasi data dashboard belum tersedia."
        )

        st.stop()

    compressed_data = base64.b64decode(
        encoded_data
    )

    raw_data = gzip.decompress(
        compressed_data
    )

    df = pd.read_csv(
        io.BytesIO(raw_data)
    )

    if "estimasi_angkatan" in df.columns:

        df["estimasi_angkatan"] = (

            pd.to_numeric(

                df["estimasi_angkatan"],

                errors="coerce"
            )

            .astype("Int64")
        )

    if key in ("a", "p"):
        df["universitas"] = normalisasi_institusi(df["universitas"])
    return df


# ============================================================
# 2. LOAD APPLICANTS
# ============================================================

def load_applicants():

    df = read_deployment_data("a")

    df["timestamp"] = pd.to_datetime(

        df["timestamp"],

        errors="coerce"
    )

    return df


# ============================================================
# 3. LOAD PARTICIPANTS
# ============================================================

def load_participants():

    df = read_deployment_data("p")

    return df


# ============================================================
# 4. LOAD EVALUATION
# ============================================================

def load_evaluation():

    df = read_deployment_data("e")

    df["response_id"] = df.index + 1

    return df