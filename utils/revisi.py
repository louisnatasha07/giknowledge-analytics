import pandas as pd
import streamlit as st
import plotly.express as px
from utils.style import section_title, style_chart, insight_card, PRIMARY

UGM = 'Universitas Gadjah Mada'

def channels(s):
    s = s.astype('string').fillna('').str.lower()
    patterns = {
        'Instagram GIK UGM': 'instagram gik ugm',
        'Instagram lainnya': 'instagram karakter|instagram grow|ig alumni',
        'Teman': 'teman',
        'Prodi / fakultas': 'prodi|fakultas|dosen',
        'Situs GIK UGM': 'website gik',
        'WhatsApp': r'whatsapp|\bwa\b',
        'Surel': 'e-?mail|surat elektronik',
        'Simaster': 'simaster',
        'Ditmawa': 'ditmawa',
        'Sosialisasi / acara': 'sosialisasi|info session|career',
        'X / Twitter': r'twitter|^x$',
        'Beasiswa': 'beasiswa|scholarship',
        'Orang tua': 'orang tua'
    }
    out = pd.DataFrame({name:s.str.contains(pattern,na=False).astype(bool)
                        for name,pattern in patterns.items()})
    out['Lainnya'] = ~out.any(axis=1) & s.ne('')
    return out

def education(df):
    s = df.program_studi.str.strip().str.upper()
    level = pd.Series('Belum teridentifikasi', index=df.index)
    for pattern, label in [(r'^D[1-4]\b','Vokasi'), (r'^S1\b','S1'),
                           (r'^(?:S2|MAGISTER|MASTER)\b','S2')]:
        level.loc[s.str.contains(pattern,na=False)] = label
    level.loc[df.status.eq('Alumni')] = 'Alumni'
    return level

def campus(df):
    uni = df.universitas.fillna('Tidak diketahui')
    group = uni.where(uni.eq(UGM), 'Di luar UGM').mask(uni.eq('Tidak diketahui'),'Tidak diketahui').replace({UGM:'UGM'})
    n = group.value_counts()
    fig = px.pie(names=n.index,values=n.values,hole=.65,color=n.index,
                 color_discrete_map={'UGM':'#065F46','Di luar UGM':'#6EE7B7','Tidak diketahui':'#CBD5E1'})
    fig.update_traces(textinfo='percent',hovertemplate='%{label} · %{value}<extra></extra>')
    st.plotly_chart(style_chart(fig,235),use_container_width=True)
    ext = uni[~uni.isin([UGM,'Tidak diketahui'])].value_counts()
    if len(ext):
        st.caption('Institusi di luar UGM · jumlah orang')
        st.dataframe(ext.rename_axis('Institusi').reset_index(name='Jumlah'),hide_index=True,height=180)
    else:
        st.caption('Tidak ada institusi lain dalam pilihan ini.')

def actions(df):
    section_title('Usulan tindak lanjut')
    st.caption('Berdasarkan respons terpilih. Periksa alasan tertulis sebelum menentukan penyebab.')
    durations = df.jadwal_durasi.dropna()
    for label, count, base, action in [
        ('Durasi terlalu singkat',durations.eq('Terlalu singkat').sum(),len(durations),
         'Uji tambahan waktu praktik pada satu sesi. Bandingkan penilaian durasi setelah uji coba.'),
        ('Durasi terlalu panjang',durations.eq('Terlalu panjang').sum(),len(durations),
         'Uji pembagian sesi panjang menjadi beberapa blok pendek.'),
        ('Materi dinilai 1–2',df.kepuasan_materi_score.le(2).sum(),df.kepuasan_materi_score.count(),
         'Tinjau alasan pada pertanyaan 5.6 dan cocokkan dengan tujuan belajar.'),
        ('Mentor dinilai 4–5',df.kepuasan_mentor_score.ge(4).sum(),df.kepuasan_mentor_score.count(),
         'Identifikasi cara mengajar yang dipuji pada pertanyaan 5.17 untuk dibagikan kepada mentor lain.')]:
        if count:
            insight_card(label, f'{count} dari {base} respons valid. {action}')
