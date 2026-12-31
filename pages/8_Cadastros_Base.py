import streamlit as st
from database import query_df, execute
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Cadastros Base", "Gerencie franquias (Card Games) e locais físicos de armazenamento.")

# Carrega dados
df_franq = query_df("""
    SELECT
        f.id,
        f.nome,
        COUNT(DISTINCT c.id) AS total_cartas,
        COUNT(DISTINCT d.id) AS total_decks
    FROM franquias f
    LEFT JOIN cartas_catalogo c ON c.franquia_id = f.id
    LEFT JOIN decks d ON d.franquia_id = f.id
    GROUP BY f.id, f.nome
    ORDER BY f.nome ASC
""")

df_locais = query_df("""
    SELECT
        l.id,
        l.nome,
        COUNT(e.id) AS total_itens
    FROM locais l
    LEFT JOIN estoque_itens e ON e.localizacao = l.nome
    GROUP BY l.id, l.nome
    ORDER BY l.nome ASC
""")

# KPIs
c1, c2 = st.columns(2)
with c1:
    kpi_card("Franquias Cadastradas", f"{len(df_franq)}", "Card games ativos no sistema", "blue")
with c2:
    kpi_card("Locais Cadastrados", f"{len(df_locais)}", "Pastas, caixas e deck boxes", "green")

st.markdown("---")

aba_franq, aba_locais = st.tabs(["🎮 Franquias (Card Games)", "📍 Locais de Armazenamento"])

# --- ABA FRANQUIAS ---
with aba_franq:
    with st.form("form_nova_franquia", clear_on_submit=True):
        f1, f2 = st.columns([3, 1])
        nova_franq = f1.text_input("Nova Franquia / Card Game", placeholder="Ex.: One Piece TCG, Lorcana, Digimon...")
        st.write("")
        add_f = f2.form_submit_button("➕ Adicionar", type="primary", width="stretch")
        if add_f:
            if not nova_franq.strip():
                st.error("Digite o nome da franquia.")
            else:
                execute(
                    "INSERT INTO franquias (nome) VALUES (%s) ON CONFLICT DO NOTHING;",
                    (nova_franq.strip(),),
                )
                st.success(f"Franquia **{nova_franq.strip()}** adicionada!")
                st.rerun()

    if df_franq.empty:
        st.info("Nenhuma franquia cadastrada.")
    else:
        st.dataframe(
            df_franq.rename(columns={
                "id": "ID",
                "nome": "Franquia",
                "total_cartas": "Cartas no Catálogo",
                "total_decks": "Decks",
            }),
            width="stretch",
            hide_index=True,
        )
        with st.expander("🗑️ Excluir franquia sem uso"):
            sem_uso_f = df_franq[(df_franq["total_cartas"] == 0) & (df_franq["total_decks"] == 0)]
            if sem_uso_f.empty:
                st.caption("Todas as franquias cadastradas possuem cartas ou decks vinculados.")
            else:
                op_f = {f"#{int(r['id'])} — {r['nome']}": int(r["id"]) for _, r in sem_uso_f.iterrows()}
                sel_f = st.selectbox("Escolha a franquia para remover:", list(op_f.keys()))
                if st.button("Confirmar exclusão da franquia", key="del_franq_btn"):
                    execute("DELETE FROM franquias WHERE id = %s", (op_f[sel_f],))
                    st.success("Franquia removida!")
                    st.rerun()

# --- ABA LOCAIS ---
with aba_locais:
    with st.form("form_novo_local", clear_on_submit=True):
        l1, l2 = st.columns([3, 1])
        novo_local = l1.text_input("Novo Local Físico", placeholder="Ex.: Pasta Principal, Fichário Trocas, Deck Box Preta...")
        st.write("")
        add_l = l2.form_submit_button("➕ Adicionar", type="primary", width="stretch")
        if add_l:
            if not novo_local.strip():
                st.error("Digite o nome do local.")
            else:
                execute(
                    "INSERT INTO locais (nome) VALUES (%s) ON CONFLICT DO NOTHING;",
                    (novo_local.strip(),),
                )
                st.success(f"Local **{novo_local.strip()}** adicionado!")
                st.rerun()

    if df_locais.empty:
        st.info("Nenhum local cadastrado.")
    else:
        st.dataframe(
            df_locais.rename(columns={
                "id": "ID",
                "nome": "Local",
                "total_itens": "Itens Alocados",
            }),
            width="stretch",
            hide_index=True,
        )
        with st.expander("🗑️ Excluir local sem uso"):
            sem_uso_l = df_locais[df_locais["total_itens"] == 0]
            if sem_uso_l.empty:
                st.caption("Todos os locais cadastrados possuem itens alocados no estoque.")
            else:
                op_l = {f"#{int(r['id'])} — {r['nome']}": int(r["id"]) for _, r in sem_uso_l.iterrows()}
                sel_l = st.selectbox("Escolha o local para remover:", list(op_l.keys()))
                if st.button("Confirmar exclusão do local", key="del_local_btn"):
                    execute("DELETE FROM locais WHERE id = %s", (op_l[sel_l],))
                    st.success("Local removido!")
                    st.rerun()
