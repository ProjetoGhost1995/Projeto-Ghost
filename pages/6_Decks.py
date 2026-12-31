import streamlit as st
import pandas as pd
from database import query_df, execute
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Decks", "Monte, organize e visualize seus decks com as artes oficiais do catálogo.")

# Busca franquias e decks existentes
franquias_df = query_df("SELECT id, nome FROM franquias ORDER BY nome")
mapa_franquias = dict(zip(franquias_df["nome"], franquias_df["id"])) if not franquias_df.empty else {}

decks_df = query_df("""
    SELECT
        d.id,
        d.nome,
        COALESCE(f.nome, 'Sem franquia') AS franquia,
        d.franquia_id,
        COALESCE(d.formato, 'Standard') AS formato,
        COALESCE(SUM(dc.quantidade), 0) AS total_cartas
    FROM decks d
    LEFT JOIN franquias f ON f.id = d.franquia_id
    LEFT JOIN deck_cartas dc ON dc.deck_id = d.id
    GROUP BY d.id, d.nome, f.nome, d.franquia_id, d.formato
    ORDER BY d.nome ASC
""")

# KPIs superiores
total_decks = len(decks_df)
total_cartas_decks = int(decks_df["total_cartas"].sum()) if not decks_df.empty else 0
total_franquias_uso = int(decks_df["franquia"].nunique()) if not decks_df.empty else 0

c1, c2, c3 = st.columns(3)
with c1:
    kpi_card("Decks Cadastrados", f"{total_decks}", "Listas ativas", "blue")
with c2:
    kpi_card("Cartas em Decks", f"{total_cartas_decks}", "Soma de Main / Extra / Side", "green")
with c3:
    kpi_card("Franquias em Uso", f"{total_franquias_uso}", "Card games com decks", "orange")

# Criar novo deck
with st.expander("➕ Criar Novo Deck", expanded=decks_df.empty):
    with st.form("form_novo_deck", clear_on_submit=True):
        n1, n2, n3 = st.columns([2, 1.2, 1.2])
        novo_nome = n1.text_input("Nome do Deck *", placeholder="Ex.: Toon Fiendsmith, Elemental HERO...")
        nova_franquia = n2.selectbox("Card Game", list(mapa_franquias.keys()) if mapa_franquias else ["Yu-Gi-Oh!"])
        novo_formato = n3.text_input("Formato", value="TCG / Casual", placeholder="Ex.: TCG, OCG, Commander...")
        if st.form_submit_button("Criar Deck", type="primary", width="stretch"):
            if not novo_nome.strip():
                st.error("Informe um nome para o deck.")
            else:
                fid = mapa_franquias.get(nova_franquia)
                execute(
                    "INSERT INTO decks (nome, franquia_id, formato) VALUES (%s, %s, %s)",
                    (novo_nome.strip(), fid, novo_formato.strip()),
                )
                st.success(f"Deck **{novo_nome.strip()}** criado com sucesso!")
                st.rerun()

if decks_df.empty:
    st.info("Você ainda não possui nenhum deck cadastrado. Use o botão acima para criar o primeiro!")
    st.stop()

st.markdown("---")

# Seletor de Deck
opcoes_deck = {
    f"{r['nome']} ({r['franquia']} • {int(r['total_cartas'])} cartas)": r
    for _, r in decks_df.iterrows()
}
deck_label = st.selectbox("Selecione o Deck para visualizar ou editar:", list(opcoes_deck.keys()))
deck_atual = opcoes_deck[deck_label]
deck_id = int(deck_atual["id"])

col_hdr1, col_hdr2 = st.columns([3.5, 1])
with col_hdr1:
    st.markdown(f"### 🃏 {deck_atual['nome']}")
    st.caption(f"**Franquia:** {deck_atual['franquia']}  |  **Formato:** {deck_atual['formato']}  |  **Total:** {int(deck_atual['total_cartas'])} carta(s)")
with col_hdr2:
    if st.button("🗑️ Excluir Deck", key=f"del_deck_{deck_id}", width="stretch"):
        execute("DELETE FROM deck_cartas WHERE deck_id = %s", (deck_id,))
        execute("DELETE FROM decks WHERE id = %s", (deck_id,))
        st.success("Deck excluído!")
        st.rerun()

# Adicionar carta ao deck
with st.expander("➕ Adicionar carta a este deck"):
    busca_cat = st.text_input("Buscar carta no catálogo:", placeholder="Digite o nome (ex.: Dark Magician, Ash Blossom)...")
    if busca_cat.strip():
        like_term = f"%{busca_cat.strip()}%"
        res_cat = query_df("""
            SELECT id, nome, COALESCE(codigo_set, '') AS codigo_set, COALESCE(raridade, '') AS raridade,
                   COALESCE(imagem_url, '') AS imagem_url
            FROM cartas_catalogo
            WHERE nome ILIKE %s
            ORDER BY nome ASC
            LIMIT 25
        """, (like_term,))
        if res_cat.empty:
            st.warning("Nenhuma carta encontrada no catálogo com esse nome.")
        else:
            with st.form(f"form_add_carta_deck_{deck_id}"):
                ac1, ac2, ac3 = st.columns([2.5, 1, 1])
                op_cartas = {
                    f"{r['nome']} ({r['codigo_set'] or 'S/N'} • {r['raridade'] or '—'})": int(r["id"])
                    for _, r in res_cat.iterrows()
                }
                sel_carta_lbl = ac1.selectbox("Escolha a carta:", list(op_cartas.keys()))
                sel_qtd = ac2.number_input("Qtd", min_value=1, max_value=60, value=1, step=1)
                sel_secao = ac3.selectbox("Seção", ["Main", "Extra", "Side"])
                if st.form_submit_button("Adicionar ao Deck", type="primary", width="stretch"):
                    cid = op_cartas[sel_carta_lbl]
                    existe = query_df(
                        "SELECT id, quantidade FROM deck_cartas WHERE deck_id = %s AND carta_id = %s AND COALESCE(secao, 'Main') = %s LIMIT 1",
                        (deck_id, cid, sel_secao),
                    )
                    if not existe.empty:
                        nova_qtd = int(existe["quantidade"][0]) + int(sel_qtd)
                        execute("UPDATE deck_cartas SET quantidade = %s WHERE id = %s", (nova_qtd, int(existe["id"][0])))
                    else:
                        execute(
                            "INSERT INTO deck_cartas (deck_id, carta_id, quantidade, secao) VALUES (%s, %s, %s, %s)",
                            (deck_id, cid, int(sel_qtd), sel_secao),
                        )
                    st.success("Carta adicionada ao deck!")
                    st.rerun()

# Busca cartas do deck selecionado
cartas_deck_df = query_df("""
    SELECT
        dc.id AS dc_id,
        dc.carta_id,
        COALESCE(dc.secao, 'Main') AS secao,
        COALESCE(dc.quantidade, 1) AS quantidade,
        c.nome,
        COALESCE(c.codigo_set, '') AS codigo_set,
        COALESCE(c.raridade, '') AS raridade,
        COALESCE(c.tipo, '') AS tipo,
        COALESCE(NULLIF(c.imagem_url, ''), '') AS imagem_url
    FROM deck_cartas dc
    JOIN cartas_catalogo c ON c.id = dc.carta_id
    WHERE dc.deck_id = %s
    ORDER BY dc.secao ASC, c.nome ASC
""", (deck_id,))

if cartas_deck_df.empty:
    st.info("Este deck ainda está vazio. Use **➕ Adicionar carta a este deck** acima para começar.")
    st.stop()

modo_deck = st.radio("Visualização do Deck", ["Galeria com Artes", "Tabela Compacta"], horizontal=True)

if modo_deck == "Galeria com Artes":
    for secao in ["Main", "Extra", "Side"]:
        sub = cartas_deck_df[cartas_deck_df["secao"] == secao]
        if sub.empty:
            continue
        qtd_secao = int(sub["quantidade"].sum())
        st.markdown(f"#### {secao} Deck ({qtd_secao})")
        cols = st.columns(5)
        for idx, (_, row) in enumerate(sub.iterrows()):
            with cols[idx % 5]:
                st.markdown('<div class="tcg-card">', unsafe_allow_html=True)
                if row["imagem_url"]:
                    st.image(row["imagem_url"], width="stretch")
                else:
                    st.markdown(
                        '<div style="height:210px;background:#1A1E2E;border-radius:10px;display:flex;align-items:center;justify-content:center;color:#94A3B8;font-size:12px;">Sem imagem</div>',
                        unsafe_allow_html=True,
                    )
                st.markdown(f"""
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;gap:6px;">
                        <div class="tcg-title" style="margin-top:0;font-size:13px;" title="{row['nome']}">{row['nome']}</div>
                        <span class="kpi-badge-blue" style="margin-top:0;padding:2px 7px;font-size:11px;">x{int(row['quantidade'])}</span>
                    </div>
                    <div class="tcg-meta">{row['codigo_set'] or 'S/N'} • {row['raridade'] or '—'}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Remover", key=f"rem_dc_{int(row['dc_id'])}", width="stretch"):
                    execute("DELETE FROM deck_cartas WHERE id = %s", (int(row["dc_id"]),))
                    st.rerun()
else:
    st.dataframe(
        cartas_deck_df[["secao", "quantidade", "nome", "codigo_set", "raridade", "tipo"]].rename(
            columns={
                "secao": "Seção",
                "quantidade": "Qtd",
                "nome": "Carta",
                "codigo_set": "Código",
                "raridade": "Raridade",
                "tipo": "Tipo",
            }
        ),
        width="stretch",
        hide_index=True,
    )
