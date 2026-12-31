import streamlit as st
from auth import exigir_login

PALETTE = {
    "bg": "#0B0D14",
    "surface": "#131622",
    "surface_hover": "#1A1E2E",
    "border": "#23283B",
    "primary": "#7C5CFF",
    "primary_hover": "#6B4CE6",
    "text": "#F1F5F9",
    "text_muted": "#94A3B8",
    "green": "#10B981",
    "green_bg": "rgba(16, 185, 129, 0.14)",
    "red": "#EF4444",
    "red_bg": "rgba(239, 68, 68, 0.14)",
    "orange": "#F59E0B",
    "orange_bg": "rgba(245, 158, 11, 0.14)",
    "blue": "#3B82F6",
    "blue_bg": "rgba(59, 130, 246, 0.14)",
}


def aplicar_tema(titulo_pagina: str, subtitulo: str = ""):
    st.set_page_config(
        page_title=f"{titulo_pagina} • Ghost ERP",
        page_icon="yugi2.png",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    /* Fundo principal e header */
    .stApp, [data-testid="stHeader"] {{
        background-color: {PALETTE["bg"]} !important;
        color: {PALETTE["text"]} !important;
    }}

    /* Sidebar moderna */
    section[data-testid="stSidebar"] {{
        background-color: {PALETTE["surface"]} !important;
        border-right: 1px solid {PALETTE["border"]};
    }}
    section[data-testid="stSidebar"] * {{
        color: {PALETTE["text"]} !important;
    }}
    section[data-testid="stSidebar"] a {{
        border-radius: 8px;
        transition: background 0.15s ease;
    }}
    section[data-testid="stSidebar"] a:hover {{
        background-color: {PALETTE["surface_hover"]} !important;
    }}

    /* Inputs e Selectboxes */
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] > div,
    .stMultiSelect div[data-baseweb="select"] > div {{
        background-color: {PALETTE["surface"]} !important;
        color: {PALETTE["text"]} !important;
        border: 1px solid {PALETTE["border"]} !important;
        border-radius: 10px !important;
    }}

    /* Métricas nativas em formato de card Dark */
    div[data-testid="stMetric"] {{
        background-color: {PALETTE["surface"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 14px;
        padding: 16px 20px;
    }}
    div[data-testid="stMetricLabel"] p {{
        color: {PALETTE["text_muted"]} !important;
        font-size: 13px !important;
        font-weight: 500 !important;
    }}
    div[data-testid="stMetricValue"] {{
        color: {PALETTE["text"]} !important;
        font-weight: 700 !important;
    }}

    /* Cards genéricos SaaS */
    .ghost-card {{
        background: {PALETTE["surface"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
    }}

    /* KPI Card customizado */
    .kpi-label {{
        font-size: 13px;
        font-weight: 500;
        color: {PALETTE["text_muted"]};
        margin-bottom: 6px;
    }}
    .kpi-value {{
        font-size: 26px;
        font-weight: 700;
        color: {PALETTE["text"]};
        line-height: 1.2;
    }}
    .kpi-badge-blue, .kpi-badge-green, .kpi-badge-orange, .kpi-badge-red, .badge-neutral {{
        display: inline-block;
        margin-top: 10px;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }}
    .kpi-badge-blue {{ background: {PALETTE["blue_bg"]}; color: {PALETTE["blue"]}; }}
    .kpi-badge-green {{ background: {PALETTE["green_bg"]}; color: {PALETTE["green"]}; }}
    .kpi-badge-orange {{ background: {PALETTE["orange_bg"]}; color: {PALETTE["orange"]}; }}
    .kpi-badge-red {{ background: {PALETTE["red_bg"]}; color: {PALETTE["red"]}; }}
    .badge-neutral {{ background: {PALETTE["surface_hover"]}; color: {PALETTE["text_muted"]}; }}

    /* Cards da Galeria TCG */
    .tcg-card {{
        background: {PALETTE["surface"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 14px;
        padding: 12px;
        margin-bottom: 14px;
        transition: border-color 0.15s ease, transform 0.15s ease;
    }}
    .tcg-card:hover {{
        border-color: {PALETTE["primary"]};
        transform: translateY(-2px);
    }}
    .tcg-title {{
        font-size: 14px;
        font-weight: 600;
        color: {PALETTE["text"]};
        margin-top: 8px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .tcg-meta {{
        font-size: 12px;
        color: {PALETTE["text_muted"]};
    }}
    .tcg-price {{
        font-size: 15px;
        font-weight: 700;
        color: {PALETTE["green"]};
        margin-top: 6px;
    }}

    /* Botões */
    .stButton > button {{
        border-radius: 10px !important;
        border: 1px solid {PALETTE["border"]} !important;
        background-color: {PALETTE["surface"]} !important;
        color: {PALETTE["text"]} !important;
        font-weight: 500 !important;
    }}
    .stButton > button:hover {{
        border-color: {PALETTE["primary"]} !important;
        background-color: {PALETTE["surface_hover"]} !important;
    }}
    .stButton > button[kind="primary"] {{
        background-color: {PALETTE["primary"]} !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: {PALETTE["primary_hover"]} !important;
    }}

    /* Cabeçalho da página */
    .page-title {{
        font-size: 28px;
        font-weight: 700;
        color: {PALETTE["text"]};
        letter-spacing: -0.02em;
        margin-bottom: 2px;
    }}
    .page-subtitle {{
        font-size: 14px;
        color: {PALETTE["text_muted"]};
        margin-bottom: 20px;
    }}

    /* Barra de progresso */
    .stProgress > div > div > div > div {{
        background-color: {PALETTE["primary"]} !important;
    }}
    </style>
    """, unsafe_allow_html=True)

    # Tranca todas as páginas atrás da senha antes de mostrar qualquer dado
    exigir_login()

    st.markdown(f'<div class="page-title">{titulo_pagina}</div>', unsafe_allow_html=True)
    if subtitulo:
        st.markdown(f'<div class="page-subtitle">{subtitulo}</div>', unsafe_allow_html=True)


def kpi_card(label: str, valor: str, badge_text: str = "", badge_type: str = "blue"):
    badge_html = f'<div class="kpi-badge-{badge_type}">{badge_text}</div>' if badge_text else ""
    st.markdown(f"""
    <div class="ghost-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{valor}</div>
        {badge_html}
    </div>
    """, unsafe_allow_html=True)
