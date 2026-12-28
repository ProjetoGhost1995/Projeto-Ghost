import os
import streamlit as st

ICON_PATH = r"C:\Ghost\yugi2.png" if os.path.exists(r"C:\Ghost\yugi2.png") else "👻"

MODERN_DARK_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Variáveis do Design System — Obsidian SaaS */
    :root {
        --bg-app: #0b0e14;
        --bg-surface: #121721;
        --bg-elevated: #181f2c;
        --border-subtle: #232c3d;
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --accent-primary: #3b82f6;
        --accent-hover: #2563eb;
        --accent-success: #10b981;
        --accent-warning: #f59e0b;
        --accent-danger: #ef4444;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    /* Fundo principal */
    .stApp {
        background-color: var(--bg-app);
        color: var(--text-primary);
    }

    /* Barra lateral */
    [data-testid="stSidebar"] {
        background-color: #0e121a;
        border-right: 1px solid var(--border-subtle);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label {
        color: var(--text-secondary) !important;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: var(--text-primary) !important;
        letter-spacing: -0.02em;
    }

    /* Topo limpo */
    header[data-testid="stHeader"] {
        background-color: rgba(11, 14, 20, 0.85);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid var(--border-subtle);
    }

    /* Breadcrumb / Navegação superior */
    .ghost-breadcrumb {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 0.82rem;
        color: var(--text-secondary);
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 18px;
    }
    .ghost-breadcrumb b {
        color: var(--text-primary);
        font-weight: 600;
    }

    /* Cards de Métricas (KPIs) */
    div[data-testid="metric-container"] {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
        transition: border-color 0.2s ease, transform 0.15s ease;
    }
    div[data-testid="metric-container"]:hover {
        border-color: #334155;
        transform: translateY(-1px);
    }
    div[data-testid="stMetricLabel"] p {
        font-size: 0.78rem !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text-secondary) !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.55rem !important;
        font-weight: 700 !important;
        color: var(--text-primary) !important;
        letter-spacing: -0.02em;
    }

    /* Badges Semânticos */
    .ghost-badge {
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 0.73rem;
        font-weight: 600;
        letter-spacing: 0.02em;
        margin-right: 4px;
    }
    .badge-colecao { background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }
    .badge-deck { background: rgba(59, 130, 246, 0.15); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.3); }
    .badge-troca { background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .badge-venda { background: rgba(6, 182, 212, 0.15); color: #22d3ee; border: 1px solid rgba(6, 182, 212, 0.3); }
    .badge-vendido { background: rgba(148, 163, 184, 0.15); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.25); }
    .badge-neutral { background: #1e2636; color: #cbd5e1; border: 1px solid #2e3a52; }

    /* Containers de Cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: var(--bg-surface) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 12px !important;
        transition: border-color 0.2s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: #3b82f6 !important;
    }

    /* Botões */
    .stButton > button {
        background-color: var(--accent-primary);
        color: #ffffff !important;
        border: 1px solid transparent;
        border-radius: 8px;
        padding: 0.45rem 1rem;
        font-weight: 500;
        font-size: 0.88rem;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        background-color: var(--accent-hover);
        box-shadow: 0 2px 10px rgba(59, 130, 246, 0.3);
    }
    .stButton > button:disabled {
        background-color: #1e2636 !important;
        color: #475569 !important;
        border-color: var(--border-subtle) !important;
    }

    /* Inputs e Selects */
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"],
    .stMultiSelect div[data-baseweb="select"] {
        background-color: var(--bg-elevated) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 8px !important;
    }

    /* Abas (Tabs) */
    button[data-baseweb="tab"] {
        background-color: transparent;
        color: var(--text-secondary);
        border: none;
        border-bottom: 2px solid transparent;
        padding: 0.6rem 1rem;
        font-weight: 500;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--text-primary);
        border-bottom: 2px solid var(--accent-primary);
    }

    /* Tabela (Dataframe) */
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--border-subtle);
        border-radius: 12px;
        overflow: hidden;
    }

    /* Divisores mais discretos */
    hr {
        border-color: var(--border-subtle) !important;
        margin: 1.25rem 0 !important;
    }

    /* Fotos arredondadas */
    img {
        border-radius: 8px;
    }
</style>
"""

def badge_status(status):
    mapa = {
        "Colecao": "badge-colecao",
        "Em Deck": "badge-deck",
        "Para Troca": "badge-troca",
        "A Venda": "badge-venda",
        "Vendido": "badge-vendido",
    }
    classe = mapa.get(status, "badge-neutral")
    return f'<span class="ghost-badge {classe}">{status}</span>'

def aplicar_tema(titulo_pagina, breadcrumb="Painel"):
    st.set_page_config(
        page_title=f"{titulo_pagina} · Ghost ERP",
        page_icon=ICON_PATH,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(MODERN_DARK_CSS, unsafe_allow_html=True)

    with st.sidebar:
        col_logo, col_txt = st.columns([1, 2.6])
        with col_logo:
            if os.path.exists(r"C:\Ghost\yugi2.png"):
                st.image(r"C:\Ghost\yugi2.png", width=48)
        with col_txt:
            st.markdown("<div style='padding-top:4px;'><b style='font-size:1.1rem;color:#f1f5f9;'>Ghost ERP</b><br><span style='font-size:0.74rem;color:#64748b;'>TCG Inventory</span></div>", unsafe_allow_html=True)
        st.markdown("---")

    st.markdown(f"<div class='ghost-breadcrumb'>Ghost ERP &nbsp;›&nbsp; <b>{breadcrumb}</b></div>", unsafe_allow_html=True)