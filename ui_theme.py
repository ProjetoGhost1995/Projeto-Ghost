import streamlit as st

PALETTE = {
    "navy": "#14243A",
    "navy_sec": "#203651",
    "bg": "#F5F7FA",
    "white": "#FFFFFF",
    "green": "#16A36A",
    "blue": "#3984D6",
    "orange": "#F59E0B",
    "text": "#263449",
    "text_muted": "#7A8798",
    "border": "#E5EAF0",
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
        color: {PALETTE["text"]};
    }}

    /* Fundo principal claro */
    .stApp {{
        background-color: {PALETTE["bg"]};
    }}

    /* Sidebar fixa escura e elegante */
    section[data-testid="stSidebar"] {{
        background-color: {PALETTE["navy"]};
        border-right: 1px solid {PALETTE["navy_sec"]};
    }}
    section[data-testid="stSidebar"] * {{
        color: #E2E8F0 !important;
    }}
    section[data-testid="stSidebar"] a:hover {{
        background-color: {PALETTE["navy_sec"]};
        border-radius: 8px;
    }}

    /* Cards brancos estilo SaaS */
    .ghost-card {{
        background: {PALETTE["white"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 6px rgba(20, 36, 58, 0.04);
        margin-bottom: 16px;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    .ghost-card:hover {{
        box-shadow: 0 6px 14px rgba(20, 36, 58, 0.07);
    }}

    /* Cards de KPI */
    .kpi-label {{
        font-size: 13px;
        font-weight: 500;
        color: {PALETTE["text_muted"]};
        margin-bottom: 6px;
    }}
    .kpi-value {{
        font-size: 28px;
        font-weight: 700;
        color: {PALETTE["navy"]};
        line-height: 1.2;
    }}
    .kpi-badge-green {{
        display: inline-block;
        font-size: 12px;
        font-weight: 600;
        color: {PALETTE["green"]};
        background: rgba(22, 163, 106, 0.10);
        padding: 2px 8px;
        border-radius: 999px;
        margin-top: 8px;
    }}
    .kpi-badge-orange {{
        display: inline-block;
        font-size: 12px;
        font-weight: 600;
        color: {PALETTE["orange"]};
        background: rgba(245, 158, 11, 0.12);
        padding: 2px 8px;
        border-radius: 999px;
        margin-top: 8px;
    }}
    .kpi-badge-blue {{
        display: inline-block;
        font-size: 12px;
        font-weight: 600;
        color: {PALETTE["blue"]};
        background: rgba(57, 132, 214, 0.12);
        padding: 2px 8px;
        border-radius: 999px;
        margin-top: 8px;
    }}

    /* Card da Galeria TCG */
    .tcg-card {{
        background: {PALETTE["white"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 12px;
        padding: 12px;
        box-shadow: 0 2px 6px rgba(20, 36, 58, 0.04);
        margin-bottom: 16px;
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

    /* Botão primário */
    .stButton > button[kind="primary"] {{
        background-color: {PALETTE["green"]};
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: #128758;
    }}

    /* Cabeçalho da página */
    .page-title {{
        font-size: 28px;
        font-weight: 700;
        color: {PALETTE["navy"]};
        margin-bottom: 2px;
    }}
    .page-subtitle {{
        font-size: 14px;
        color: {PALETTE["text_muted"]};
        margin-bottom: 20px;
    }}
    </style>
    """, unsafe_allow_html=True)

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
