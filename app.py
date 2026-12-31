import os
import math
import streamlit as st
from database import query_df, execute
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Dashboard", "Visão geral e gestão rápida da sua coleção TCG")

# Estado para paginação e edição
if "pagina_atual" not in st.session_state:
    st.session_state["pagina_atual"] = 1
if "editando_id" not in st.session_state:
    st.session_state["editando_id"] = None

# Seletor global de Franquia na barra lateral
franquias_df = query_df("SELECT id, nome FROM franquias ORDER BY nome")
lista_franquias = ["Todas"] + (franquias_df["nome"].tolist() if not franquias_df.empty else [])

locais_df = query_df("SELECT nome FROM locais ORDER BY nome")
lista_locais = locais_df["nome"].tolist() if not locais_df.empty else ["Pasta Principal"]

with st.sidebar:
    st.markdown("### 🎮 Franquia Ativa")
    franquia_sel = st.selectbox(
        "Filtrar sistema por:",
        lista_franquias,
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("#### ⚡ Acesso Rápido")
    if st.button("➕ Adicionar Carta", type="primary", width="stretch"):
        st.switch_page("pages/3_Adicionar_Carta.py")
    if st.button("🖼️ Minha Coleção", width="stretch"):
        st.switch_page("pages/2_Minha_Colecao.py")
    if st.button("💰 Financeiro", width="stretch"):
        st.switch_page("pages/5_Financeiro.py")
    if st.button("🃏 Decks", width="stretch"):
        st.switch_page("pages/6_Decks.py")

# Filtros globais
filtro_sql = ""
params = []
if franquia_sel != "Todas":
    filtro_sql = " AND f.nome = %s"
    params.append(franquia_sel)

# KPIs reais do Supabase
tot_est = int(query_df(f"""
    SELECT COUNT(*) AS n
    FROM estoque_itens e
    JOIN cartas_catalogo c ON c.id = e.carta_id
    JOIN franquias f ON f.id = c.franquia_id
    WHERE e.status != 'Vendido' {filtro_sql}
""", params if params else None)["n"][0])

tot_unicas = int(query_df(f"""
    SELECT COUNT(DISTINCT e.carta_id) AS n
    FROM estoque_itens e
    JOIN cartas_catalogo c ON c.id = e.carta_id
    JOIN franquias f ON f.id = c.franquia_id
    WHERE e.status != 'Vendido' {filtro_sql}
""", params if params else None)["n"][0])

tot_cat = int(query_df(f"""
    SELECT COUNT(*) AS n
    FROM cartas_catalogo c
    JOIN franquias f ON f.id = c.franquia_id
    WHERE 1=1 {filtro_sql}
""", params if params else None)["n"][0])

tot_gasto = float(query_df(f"""
    SELECT COALESCE(SUM(m.valor_total), 0) AS n
    FROM movimentacoes m
    JOIN cartas_catalogo c ON c.id = m.carta_id
    JOIN franquias f ON f.id = c.franquia_id
    WHERE m.tipo = 'COMPRA' {filtro_sql}
""", params if params else None)["n"][0])

tot_venda = float(query_df(f"""
    SELECT COALESCE(SUM(m.valor_total), 0) AS n
    FROM movimentacoes m
    JOIN cartas_catalogo c ON c.id = m.carta_id
    JOIN franquias f ON f.id = c.franquia_id
    WHERE m.tipo = 'VENDA' {filtro_sql}
""", params if params else None)["n"][0])

def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

# Linha de KPIs principais
c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Ativos no Estoque", f"{tot_est}", f"{tot_unicas} cartas únicas", "blue")
with c2:
    kpi_card("Modelos no Catálogo", f"{tot_cat:,}".replace(",", "."), franquia_sel, "blue")
with c3:
    kpi_card("Total Investido (Compras)", brl(tot_gasto), "Histórico registrado", "orange")
with c4:
    saldo = tot_venda - tot_gasto
    tipo_badge = "green" if saldo >= 0 else "red"
    kpi_card("Total em Vendas", brl(tot_venda), f"Saldo: {brl(saldo)}", tipo_badge)

# Bloco de Progresso + Últimas Movimentações
col_prog, col_mov = st.columns([1.2, 1.8], gap="medium")

with col_prog:
    pct = (tot_unicas / tot_cat) if tot_cat > 0 else 0.0
    st.markdown(f"""
    <div class="ghost-card" style="margin-bottom:8px;">
        <div class="kpi-label">Progresso do Catálogo ({franquia_sel})</div>
        <div class="kpi-value">{pct*100:.2f}%</div>
        <div class="tcg-meta" style="margin-top:6px;">
            Você possui <b>{tot_unicas}</b> de <b>{tot_cat:,}</b> cartas diferentes cadastradas.
        </div>
    </div>
    """.replace(",", "."), unsafe_allow_html=True)
    st.progress(min(max(pct, 0.0), 1.0))

with col_mov:
    df_mov = query_df(f"""
        SELECT DATE(m.data_movimento) AS Data,
               m.tipo AS Tipo,
               c.nome AS Carta,
               m.quantidade AS Qtd,
               m.valor_total AS Total
        FROM movimentacoes m
        JOIN cartas_catalogo c ON c.id = m.carta_id
        JOIN franquias f ON f.id = c.franquia_id
        WHERE 1=1 {filtro_sql}
        ORDER BY m.data_movimento DESC
        LIMIT 5
    """, params if params else None)

    st.markdown("#### 🕒 Últimas Movimentações")
    if df_mov.empty:
        st.info("Nenhuma movimentação registrada ainda.")
    else:
        st.dataframe(df_mov, width="stretch", hide_index=True)

st.markdown("---")
st.markdown("### 📦 Gestão Rápida do Estoque")

# Barra de busca, filtros e seletor de visualização
col_b1, col_b2, col_b3 = st.columns([3, 1.5, 1.5])
busca = col_b1.text_input(
    "🔎 Buscar carta, código ou local:",
    placeholder="Ex: Dark Magician, LOB-005, Pasta 1...",
)
status_filtro = col_b2.selectbox(
    "Status",
    ["Ativos (Exceto Vendido)", "Todos", "Colecao", "Em Deck", "Para Troca", "A Venda", "Vendido"],
)
modo_vis = col_b3.selectbox("Visualização", ["Tabela (Editável)", "Cards com Fotos"])

TODAS_COLUNAS = {
    "id": "ID",
    "codigo_set": "Código",
    "nome": "Carta",
    "franquia": "Franquia",
    "raridade": "Raridade",
    "condicao": "Condição",
    "idioma": "Idioma",
    "localizacao": "Local Alocado",
    "status": "Status",
    "valor_compra": "Custo (R$)",
}
colunas_escolhidas = st.multiselect(
    "⚙️ Colunas visíveis na tabela:",
    options=list(TODAS_COLUNAS.values()),
    default=["ID", "Código", "Carta", "Franquia", "Raridade", "Condição", "Idioma", "Local Alocado", "Status", "Custo (R$)"],
)

# Monta WHERE
where_clauses = ["1=1"]
q_params = []

if franquia_sel != "Todas":
    where_clauses.append("f.nome = %s")
    q_params.append(franquia_sel)

if status_filtro == "Ativos (Exceto Vendido)":
    where_clauses.append("e.status != 'Vendido'")
elif status_filtro != "Todos":
    where_clauses.append("e.status = %s")
    q_params.append(status_filtro)

if busca.strip():
    like_val = f"%{busca.strip()}%"
    where_clauses.append("(c.nome ILIKE %s OR c.codigo_set ILIKE %s OR e.localizacao ILIKE %s)")
    q_params.extend([like_val, like_val, like_val])

# Total de registros para paginação
sql_count = f"""
    SELECT COUNT(*) AS n
    FROM estoque_itens e
    JOIN cartas_catalogo c ON c.id = e.carta_id
    JOIN franquias f ON f.id = c.franquia_id
    WHERE {" AND ".join(where_clauses)}
"""
total_registros = int(query_df(sql_count, q_params if q_params else None)["n"][0])

# Barra de paginação
p_col1, p_col2, p_col3, p_col4, p_col5 = st.columns([2, 1.3, 1.7, 1, 1])
linhas_por_pag = p_col2.selectbox(
    "Linhas por página",
    [10, 20, 50, 100],
    index=1,
    label_visibility="collapsed",
)
total_paginas = max(1, math.ceil(total_registros / linhas_por_pag))

if st.session_state["pagina_atual"] > total_paginas:
    st.session_state["pagina_atual"] = total_paginas

offset = (st.session_state["pagina_atual"] - 1) * linhas_por_pag
inicio_exib = 0 if total_registros == 0 else offset + 1
fim_exib = min(offset + linhas_por_pag, total_registros)

p_col1.markdown(f"**Mostrando {inicio_exib} a {fim_exib} de {total_registros} registros**")
p_col3.markdown(f"Página **{st.session_state['pagina_atual']}** de **{total_paginas}**")

if p_col4.button("⬅️ Anterior", disabled=(st.session_state["pagina_atual"] <= 1)):
    st.session_state["pagina_atual"] -= 1
    st.rerun()

if p_col5.button("Próxima ➡️", disabled=(st.session_state["pagina_atual"] >= total_paginas)):
    st.session_state["pagina_atual"] += 1
    st.rerun()

# Busca os dados da página atual (agora trazendo também imagem_url oficial)
sql_ativos = f"""
    SELECT e.id, c.codigo_set, c.nome, f.nome AS franquia, c.raridade,
           e.condicao, e.idioma, e.localizacao, e.status, e.valor_compra,
           e.foto_real, COALESCE(NULLIF(c.imagem_url, ''), '') AS imagem_url
    FROM estoque_itens e
    JOIN cartas_catalogo c ON c.id = e.carta_id
    JOIN franquias f ON f.id = c.franquia_id
    WHERE {" AND ".join(where_clauses)}
    ORDER BY e.id DESC
    LIMIT %s OFFSET %s
"""
df = query_df(sql_ativos, (q_params + [linhas_por_pag, offset]))

if df.empty:
    st.info("Nenhum ativo encontrado com esses filtros. Use **Catálogo** e **Estoque & Fotos** no menu lateral para cadastrar.")
else:
    if modo_vis == "Tabela (Editável)":
        df_tabela = df.drop(columns=["foto_real", "imagem_url"]).rename(columns=TODAS_COLUNAS)
        if not colunas_escolhidas:
            colunas_escolhidas = ["ID", "Carta"]
        cols_final = [c for c in colunas_escolhidas if c in df_tabela.columns]
        st.dataframe(df_tabela[cols_final], width="stretch", hide_index=True)

        st.markdown("---")
        with st.expander("✏️ Editar ou Excluir um item desta página"):
            mapa_itens = {
                f"#{r['id']} — {r['nome']} ({r['codigo_set'] or 'S/N'}) | {r['status']}": r
                for _, r in df.iterrows()
            }
            item_sel_key = st.selectbox("Escolha o ativo:", list(mapa_itens.keys()))
            row = mapa_itens[item_sel_key]
            item_id = int(row["id"])

            with st.form(f"form_tab_edit_{item_id}"):
                ec1, ec2, ec3, ec4, ec5 = st.columns(5)
                cond_opcoes = ["NM", "LP", "MP", "HP", "D"]
                idx_cond = cond_opcoes.index(row["condicao"]) if row["condicao"] in cond_opcoes else 0
                nova_cond = ec1.selectbox("Condição", cond_opcoes, index=idx_cond)
                novo_idioma = ec2.text_input("Idioma", value=row["idioma"] or "PT")
                status_opcoes = ["Colecao", "Em Deck", "Para Troca", "A Venda", "Vendido"]
                idx_status = status_opcoes.index(row["status"]) if row["status"] in status_opcoes else 0
                novo_status = ec3.selectbox("Status", status_opcoes, index=idx_status)

                opcoes_loc = lista_locais.copy()
                if row["localizacao"] and row["localizacao"] not in opcoes_loc:
                    opcoes_loc.append(row["localizacao"])
                idx_loc = opcoes_loc.index(row["localizacao"]) if row["localizacao"] in opcoes_loc else 0
                novo_local = ec4.selectbox("Local Alocado", opcoes_loc, index=idx_loc)
                novo_valor = ec5.number_input("Custo (R$)", min_value=0.0, value=float(row["valor_compra"] or 0.0), format="%.2f")

                b1, b2 = st.columns([1, 1])
                salvar = b1.form_submit_button("💾 Salvar Alterações", type="primary")
                excluir = b2.form_submit_button("🗑️ Excluir Item")

                if salvar:
                    execute(
                        """UPDATE estoque_itens
                           SET condicao=%s, idioma=%s, status=%s, localizacao=%s, valor_compra=%s
                           WHERE id=%s""",
                        (nova_cond, novo_idioma, novo_status, novo_local, novo_valor, item_id),
                    )
                    st.success(f"Ativo #{item_id} atualizado!")
                    st.rerun()
                if excluir:
                    execute("DELETE FROM estoque_itens WHERE id = %s", (item_id,))
                    st.success(f"Ativo #{item_id} excluído!")
                    st.rerun()
    else:
        for _, row in df.iterrows():
            item_id = int(row["id"])
            with st.container(border=True):
                col_img, col_info, col_loc, col_val, col_act = st.columns([0.9, 3.6, 1.8, 1.3, 1.1])
                with col_img:
                    foto_local = row["foto_real"] or ""
                    img_oficial = row["imagem_url"] or ""
                    if foto_local and (foto_local.startswith("http") or os.path.exists(foto_local)):
                        st.image(foto_local, width=70)
                    elif img_oficial:
                        st.image(img_oficial, width=70)
                    else:
                        st.caption("Sem foto")
                with col_info:
                    st.markdown(f"**#{item_id} — {row['nome']}** (`{row['codigo_set'] or 'S/N'}`)")
                    st.caption(f"{row['franquia']}  |  {row['raridade'] or 'Comum'}  |  {row['condicao']} / {row['idioma']}")
                with col_loc:
                    st.write(f"📍 {row['localizacao'] or 'Não alocado'}")
                    st.write(f"🏷️ **{row['status']}**")
                with col_val:
                    st.metric("Custo", f"R$ {float(row['valor_compra'] or 0):.2f}")
                with col_act:
                    if st.button("✏️ Editar", key=f"edit_{item_id}"):
                        st.session_state["editando_id"] = None if st.session_state["editando_id"] == item_id else item_id
                        st.rerun()
                    if st.button("🗑️ Excluir", key=f"del_{item_id}"):
                        execute("DELETE FROM estoque_itens WHERE id = %s", (item_id,))
                        if st.session_state["editando_id"] == item_id:
                            st.session_state["editando_id"] = None
                        st.success(f"Item #{item_id} excluído!")
                        st.rerun()

                if st.session_state["editando_id"] == item_id:
                    with st.form(key=f"form_edit_{item_id}"):
                        ec1, ec2, ec3, ec4, ec5 = st.columns(5)
                        cond_opcoes = ["NM", "LP", "MP", "HP", "D"]
                        idx_cond = cond_opcoes.index(row["condicao"]) if row["condicao"] in cond_opcoes else 0
                        nova_cond = ec1.selectbox("Condição", cond_opcoes, index=idx_cond)
                        novo_idioma = ec2.text_input("Idioma", value=row["idioma"] or "PT")
                        status_opcoes = ["Colecao", "Em Deck", "Para Troca", "A Venda", "Vendido"]
                        idx_status = status_opcoes.index(row["status"]) if row["status"] in status_opcoes else 0
                        novo_status = ec3.selectbox("Status", status_opcoes, index=idx_status)

                        opcoes_loc = lista_locais.copy()
                        if row["localizacao"] and row["localizacao"] not in opcoes_loc:
                            opcoes_loc.append(row["localizacao"])
                        idx_loc = opcoes_loc.index(row["localizacao"]) if row["localizacao"] in opcoes_loc else 0
                        novo_local = ec4.selectbox("Local Alocado", opcoes_loc, index=idx_loc)
                        novo_valor = ec5.number_input("Custo (R$)", min_value=0.0, value=float(row["valor_compra"] or 0.0), format="%.2f")

                        b_save, b_cancel = st.columns([1, 4])
                        if b_save.form_submit_button("💾 Salvar Alterações", type="primary"):
                            execute(
                                """UPDATE estoque_itens
                                   SET condicao=%s, idioma=%s, status=%s, localizacao=%s, valor_compra=%s
                                   WHERE id=%s""",
                                (nova_cond, novo_idioma, novo_status, novo_local, novo_valor, item_id),
                            )
                            st.session_state["editando_id"] = None
                            st.success(f"Ativo #{item_id} atualizado!")
                            st.rerun()
                        if b_cancel.form_submit_button("Cancelar"):
                            st.session_state["editando_id"] = None
                            st.rerun()
