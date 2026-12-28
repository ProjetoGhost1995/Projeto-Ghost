import streamlit as st
from database import query_df, execute
from ui_theme import aplicar_tema

aplicar_tema("Cadastros Base", "Configurações › Franquias & Locais")

st.markdown("<h1 style='margin:0 0 4px 0;font-size:1.9rem;letter-spacing:-0.03em;'>Cadastros Base</h1>", unsafe_allow_html=True)
st.markdown("<p style='margin:0 0 20px 0;color:#94a3b8;font-size:0.95rem;'>Organize as franquias de jogos e os locais físicos onde suas cartas ficam guardadas.</p>", unsafe_allow_html=True)

aba1, aba2 = st.tabs(["Franquias", "Locais Alocados"])

with aba1:
    with st.container(border=True):
        with st.form("nova_franquia", clear_on_submit=True):
            nome_f = st.text_input("Nome da Nova Franquia (ex: Digimon, Flesh and Blood, Dragon Ball)")
            if st.form_submit_button("Cadastrar Franquia"):
                if nome_f.strip():
                    try:
                        execute("INSERT INTO franquias (nome) VALUES (%s)", (nome_f.strip(),))
                        st.success(f"Franquia '{nome_f}' cadastrada!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erro (talvez já exista): {e}")
    st.dataframe(query_df("SELECT id AS ID, nome AS Franquia FROM franquias ORDER BY nome"), use_container_width=True, hide_index=True)

with aba2:
    with st.container(border=True):
        with st.form("novo_local", clear_on_submit=True):
            c1, c2 = st.columns(2)
            nome_l = c1.text_input("Nome do Local (ex: Pasta Preta - Pág 2, Deck Box Vermelha)")
            tipo_l = c2.selectbox("Tipo", ["Pasta", "Deck Box", "Caixa", "Binder", "Gaveta", "Outro"])
            desc_l = st.text_input("Descrição / Observação")
            if st.form_submit_button("Cadastrar Local"):
                if nome_l.strip():
                    try:
                        execute("INSERT INTO locais (nome, tipo, descricao) VALUES (%s,%s,%s)", (nome_l.strip(), tipo_l, desc_l))
                        st.success(f"Local '{nome_l}' cadastrado!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erro (talvez já exista): {e}")
    st.dataframe(query_df("SELECT id AS ID, nome AS Local, tipo AS Tipo, descricao AS Descrição FROM locais ORDER BY nome"), use_container_width=True, hide_index=True)
