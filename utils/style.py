import streamlit as st
from html import escape


# ============================================================
# COLOR PALETTE
# ============================================================

PRIMARY = "#059669"
SECONDARY = "#065F46"
ACCENT = "#10B981"
MINT = "#D1FAE5"

BACKGROUND = "#F8FAFC"
WHITE = "#FFFFFF"

TEXT = "#0F172A"
MUTED = "#64748B"
BORDER = "#E2E8F0"

CHART_COLORS = [
    "#065F46",
    "#059669",
    "#10B981",
    "#34D399",
    "#6EE7B7",
    "#A7F3D0",
    "#0F766E",
    "#14B8A6"
]


# ============================================================
# GLOBAL CSS
# ============================================================

def load_css():

    st.markdown("""
<style>

.stApp {
    background-color: #F8FAFC;
}

.block-container {
    padding-top: 3.5rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}


.nav-label {font-size:13px;font-weight:700;letter-spacing:1.4px;color:#065F46;}
.st-key-dashboard_nav [data-testid="stPageLink"] a {
    background:white; border:1px solid #DCE7E5; color:#334155;
    border-radius:12px; padding:12px 14px; justify-content:center;
}
.st-key-dashboard_nav [data-testid="stPageLink"] a:hover {background:#ECFDF5;}
.st-key-dashboard_nav .st-key-nav_active [data-testid="stPageLink"] a {
    background:#D1FAE5; border-color:#6EE7B7; color:#065F46;
}
.st-key-nav_active p {font-weight:700;}
.st-key-dashboard_nav [class*="st-key-nav_"] {min-width:145px;}
@media(max-width:680px){
    .st-key-dashboard_nav [class*="st-key-nav_"] {flex:1 1 43%;min-width:120px;}
    .st-key-dashboard_nav [data-testid="stPageLink"] a {padding:10px 3px;}
}

h1, h2, h3, h4 {
    color: #0F172A;
    letter-spacing: -0.5px;
}

.page-title {
    font-size: 32px;
    font-weight: 750;
    color: #0F172A;
    letter-spacing: -1px;
    line-height: 1.3;
    margin-bottom: 5px;
}

.page-subtitle {
    color: #64748B;
    font-size: 15px;
    margin-bottom: 0;
}

.section-title {
    font-size: 18px;
    font-weight: 650;
    color: #0F172A;
    margin-bottom: 5px;
}

/* KPI CARDS */

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 22px;
    min-height: 155px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(15,23,42,0.035);
    transition: all 0.25s ease;
}

.kpi-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(
        90deg,
        #059669,
        #6EE7B7
    );
}

.kpi-card:hover {
    transform: translateY(-3px);
    border-color: #A7F3D0;
    box-shadow: 0 8px 24px rgba(5,150,105,0.10);
}

.kpi-label {
    color: #64748B;
    font-size: 14px;
    font-weight: 500;
    margin-bottom: 12px;
}

.kpi-value {
    font-size: 34px;
    font-weight: 750;
    color: #0F172A;
    line-height: 1.2;
    letter-spacing: -1px;
    margin-bottom: 12px;
}

.kpi-caption {
    font-size: 12px;
    color: #047857;
    font-weight: 500;
    line-height: 1.5;
}

/* INSIGHT CARDS */

.insight-card {
    background: #ECFDF5;
    border: 1px solid #A7F3D0;
    border-left: 4px solid #059669;
    border-radius: 14px;
    padding: 20px;
    min-height: 165px;
    transition: all 0.25s ease;
}

.insight-card:hover {
    background: #D1FAE5;
    transform: translateY(-2px);
}

.insight-title {
    font-size: 15px;
    font-weight: 700;
    color: #065F46;
    margin-bottom: 8px;
}

.insight-text {
    font-size: 14px;
    color: #334155;
    line-height: 1.7;
    overflow-wrap: anywhere;
}

/* SIDEBAR BRAND */

.brand-container {
    background: #ECFDF5;
    border: 1px solid #D1FAE5;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 10px;
}

.brand-title {
    font-size: 22px;
    font-weight: 800;
    color: #065F46;
    letter-spacing: -0.8px;
}

.brand-subtitle {
    font-size: 11px;
    color: #047857;
    font-weight: 600;
    letter-spacing: 1.5px;
    margin-top: 4px;
}

/* CHART CONTAINERS */

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-radius: 16px;
}

/* BUTTONS */

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #ECFDF5;
    color: #065F46;
    border-color: #059669;
}

/* FOOTER */

.custom-footer {
    text-align: center;
    font-size: 12px;
    color: #64748B;
    border-top: 1px solid #E2E8F0;
    padding-top: 20px;
    margin-top: 35px;
    line-height: 1.8;
}

/* RESPONSIVE */

@media (max-width: 768px) {

    .page-title {
        font-size: 25px;
    }

    .kpi-value {
        font-size: 28px;
    }

    .kpi-card {
        padding: 16px;
        min-height: 130px;
    }

    .insight-card {
        min-height: auto;
    }

}

@media print {
[data-testid="stSidebar"], header, [data-testid="stToolbar"] {display:none!important}
.block-container {max-width:100%!important;padding:0!important}
[data-testid="stHorizontalBlock"], [data-testid="stPlotlyChart"], .kpi-card, .insight-card {break-inside:avoid;}
@page {size:A4 landscape;margin:10mm;}
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# PAGE HEADER
# ============================================================

def page_header(title, subtitle):

    st.html(
        f'<div class="page-title">'
        f'{escape(str(title))}'
        f'</div>'
        f'<div class="page-subtitle">'
        f'{escape(str(subtitle))}'
        f'</div>'
    )


# ============================================================
# KPI CARD
# ============================================================

def kpi_card(label, value, caption=""):

    st.html(
        f'<div class="kpi-card">'
        f'<div class="kpi-label">'
        f'{escape(str(label))}'
        f'</div>'
        f'<div class="kpi-value">'
        f'{escape(str(value))}'
        f'</div>'
        f'<div class="kpi-caption">'
        f'{escape(str(caption))}'
        f'</div>'
        f'</div>'
    )


# ============================================================
# SECTION TITLE
# ============================================================

def section_title(title):

    st.html(
        f'<div class="section-title">'
        f'{escape(str(title))}'
        f'</div>'
    )


# ============================================================
# INSIGHT CARD
# ============================================================

def insight_card(title, description):

    st.html(
        f'<div class="insight-card">'
        f'<div class="insight-title">'
        f'{escape(str(title))}'
        f'</div>'
        f'<div class="insight-text">'
        f'{escape(str(description))}'
        f'</div>'
        f'</div>'
    )


# ============================================================
# SIDEBAR BRAND
# ============================================================

def sidebar_brand():

    with st.sidebar:

        st.html(
            '<div class="brand-container">'
            '<div class="brand-title">'
            'GIKnowledge'
            '</div>'
            '<div class="brand-subtitle">'
            'ANALISIS PROGRAM'
            '</div>'
            '</div>'
        )


# ============================================================
# PLOTLY THEME
# ============================================================

def style_chart(fig, height=350):

    fig.update_layout(

        template="plotly_white",

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Arial, sans-serif",
            size=12,
            color="#475569"
        ),

        margin=dict(
            l=15,
            r=25,
            t=25,
            b=25
        ),

        height=height,

        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_size=13,
            font_color="#0F172A"
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.28,
            xanchor="center",
            x=0.5
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        automargin=True
    )

    fig.update_yaxes(
        gridcolor="#F1F5F9",
        zeroline=False,
        automargin=True
    )

    return fig


# ============================================================
# FOOTER
# ============================================================

def footer():

    st.html(
        '<div class="custom-footer">'
        'GIKnowledge Building 2025 · Dashboard Analisis Data'
        '<br>'
        'Studi Kasus Independen'
        '</div>'
    )