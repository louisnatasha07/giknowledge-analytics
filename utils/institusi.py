"""Penyetaraan nama kampus untuk data GIKnowledge 2025."""
def normalisasi_institusi(series):
    names = {
        "amikom": "Universitas AMIKOM Yogyakarta",
        "amikom yogyakarta": "Universitas AMIKOM Yogyakarta",
        "universitas amikom": "Universitas AMIKOM Yogyakarta",
        "universitas amikom yogyakarta": "Universitas AMIKOM Yogyakarta",
        "universitas nadhlatul ulama": "Universitas Nahdlatul Ulama",
    }
    key = series.astype("string").str.split().str.join(" ").str.casefold()
    return key.map(names).fillna(series)
