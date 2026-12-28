import streamlit as st
from database import query_df, execute
from ui_theme import aplicar_tema

aplicar_tema("Decks", "Montador de Decks")

st.markdown("<h1 style='margin:0 0 4px 0;font-size:1.9rem;letter-spacing:-0.03em;'>Montador de Decks</h1>", unsafe_allow_html=True)
st.markdown("<p style='margin:0 0 20px 0;color:#94a3b8;font-size:0.95rem;'>Monte suas listas e confira na hora quantas cópias já estão no seu estoque.</p>", unsafe_allow_html=True)

franquias = query_df("SELECT id, nome FROM franquias ORDER BY nome")
f_map = dict(zip(franquias["nome"], franquias["id"])) if not franquias.empty else {}

with st.expander("Criar novo Deck"):
    with st.form("novo_deck", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        nome_deck = c1.text_input("Nome do Deck")
        franquia = c2.selectbox("Franquia", list(f_map.keys())) if f_map else ""
        formato = c3.text_input("Formato (ex: TCG, Commander)")
        if st.form_submit_button("Criar Deck"):
            if nome_deck.strip() and f_map:
                execute("INSERT INTO decks (franquia_id, nome, formato) VALUES (%s,%s,%s)", (f_map[franquia], nome_deck.strip(), formato))
                st.success(f"Deck '{nome_deck}' criado!")
                st.rerun()

decks = query_df("SELECT id, nome, formato FROM decks ORDER BY id DESC")
if decks.empty:
    st.info("Crie seu primeiro deck acima!")
else:
    d_map = {f"{r['nome']} ({r['formato'] or 'Geral'})": r["id"] for _, r in decks.iterrows()}
    deck_sel = st.selectbox("Deck selecionado:", list(d_map.keys()))
    deck_id = d_map[deck_sel]

    cartas = query_df("SELECT id, nome, codigo_set FROM cartas_catalogo ORDER BY nome")
    if not cartas.empty:
        c_map = {f"{r['nome']} ({r['codigo_set'] or 'S/N'})": r["id"] for _, r in cartas.iterrows()}
        with st.container(border=True):
            with st.form("add_carta_deck", clear_on_submit=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                carta_sel = c1.selectbox("Adicionar Carta", list(c_map.keys()))
                secao = c2.selectbox("Seção", ["Main", "Extra", "Side"])
                qtd = c3.number_input("Qtd", min_value=1, max_value=4, value=1)
                if st.form_submit_button("Adicionar ao Deck"):
                    execute("INSERT INTO deck_cartas (deck_id, carta_id, secao, quantidade) VALUES (%s,%s,%s,%s)",
                            (deck_id, c_map[carta_sel], secao, qtd))
                    st.success("Carta adicionada!")
                    st.rerun()

    st.markdown("---")
    for sec in ["Main", "Extra", "Side"]:
        df_sec = query_df("""
            SELECT c.nome AS Carta, dc.quantidade AS Qtd,
                   (SELECT COUNT(*) FROM estoque_itens e WHERE e.carta_id = c.id AND e.status != 'Vendido') AS Tenho_no_Estoque
            FROM deck_cartas dc JOIN cartas_catalogo c ON c.id = dc.carta_id
            WHERE dc.deck_id = %s AND dc.secao = %s
        """, (deck_id, sec))
        total_sec = int(df_sec["Qtd"].sum()) if not df_sec.empty else 0
        st.markdown(f"<h4 style='margin-bottom:8px;'>{sec} Deck <span class='ghost-badge badge-neutral'>{total_sec} cartas</span></h4>", unsafe_allow_html=True)
        if not df_sec.empty:
            st.dataframe(df_sec, use_container_width=True, hide_index=True)
        else:
            st.caption("Nenhuma carta nesta seção ainda.")
