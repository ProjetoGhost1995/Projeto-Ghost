import streamlit as st
import pandas as pd
from database import query_df
from ui_theme import aplicar_tema, kpi_card

aplicar_tema(
    "Catálogo",
    "Explore todas as cartas cadastradas com filtros dinâmicos estilo Snipe-IT e status da sua coleção.",
)

# Carrega o catálogo já cruzando com a quantidade real que você possui no estoque
df = query_df("""
    SELECT
        c.id,
        c.nome,
        COALESCE(f.nome, 'Sem franquia') AS franquia,
        COALESCE(c.tipo, '—') AS tipo,
        COALESCE(c.atributo, '—') AS atributo,
        COALESCE(c.efeito, '') AS efeito,
        COALESCE(c.imagem_url, '') AS imagem_url,
        c.nivel_custo,
        c.ataque,
        c.defesa,
        COUNT(CASE WHEN e.status != 'Vendido' THEN e.id END) AS qtd_estoque
    FROM cartas_catalogo c
    LEFT JOIN franquias f ON f.id = c.franquia_id
    LEFT JOIN estoque_itens e ON e.carta_id = c.id
    GROUP BY
        c.id, c.nome, f.nome, c.tipo, c.atributo, c.efeito,
        c.imagem_url, c.nivel_custo, c.ataque, c.defesa
    ORDER BY c.nome ASC
""")

if df.empty:
    st.info("O catálogo ainda está vazio.")
    st.stop()

df["possuo"] = df["qtd_estoque"].apply(lambda q: "Já possuo" if q > 0 else "Não possuo")

# ── Barra de busca rápida + seletor de visualização ──
col_b, col_v = st.columns([3.2, 1.2])
with col_b:
    busca = st.text_input(
        "Buscar carta por nome ou efeito",
        placeholder="Ex.: Ash Blossom, Blue-Eyes, Toon, negate...",
    )
with col_v:
    modo_view = st.radio("Visualização", ["Galeria", "Tabela"], horizontal=True)

# ── Filtros dinâmicos estilo Snipe-IT (liga / desliga) ──
filtros_ligados = st.multiselect(
    "➕ Adicionar / remover filtros (estilo Snipe-IT)",
    options=["Posse (Já possuo / Não possuo)", "Quantidade no estoque", "Card Game", "Tipo", "Atributo"],
    default=["Posse (Já possuo / Não possuo)"],
    placeholder="Clique para ativar filtros...",
)

df_filt = df.copy()

if busca.strip():
    termo = busca.strip()
    df_filt = df_filt[
        df_filt["nome"].str.contains(termo, case=False, na=False)
        | df_filt["efeito"].str.contains(termo, case=False, na=False)
    ]

if filtros_ligados:
    cols_f = st.columns(min(len(filtros_ligados), 3))
    for i, f_nome in enumerate(filtros_ligados):
        with cols_f[i % len(cols_f)]:
            if f_nome == "Posse (Já possuo / Não possuo)":
                posse_sel = st.selectbox("Posse", ["Todas", "Já possuo", "Não possuo"], key="cat_posse")
                if posse_sel != "Todas":
                    df_filt = df_filt[df_filt["possuo"] == posse_sel]

            elif f_nome == "Quantidade no estoque":
                qtd_op = st.selectbox(
                    "Quantidade",
                    ["Qualquer", "0 (Não tenho)", "1 ou mais", "Exatamente 1", "2", "3 ou mais (Playset)"],
                    key="cat_qtd",
                )
                if qtd_op == "0 (Não tenho)":
                    df_filt = df_filt[df_filt["qtd_estoque"] == 0]
                elif qtd_op == "1 ou mais":
                    df_filt = df_filt[df_filt["qtd_estoque"] >= 1]
                elif qtd_op == "Exatamente 1":
                    df_filt = df_filt[df_filt["qtd_estoque"] == 1]
                elif qtd_op == "2":
                    df_filt = df_filt[df_filt["qtd_estoque"] == 2]
                elif qtd_op == "3 ou mais (Playset)":
                    df_filt = df_filt[df_filt["qtd_estoque"] >= 3]

            elif f_nome == "Card Game":
                opcoes = sorted(df_filt["franquia"].unique().tolist())
                sel = st.multiselect("Card Game", opcoes, key="cat_franq")
                if sel:
                    df_filt = df_filt[df_filt["franquia"].isin(sel)]

            elif f_nome == "Tipo":
                opcoes = sorted(df_filt["tipo"].unique().tolist())
                sel = st.multiselect("Tipo", opcoes, key="cat_tipo")
                if sel:
                    df_filt = df_filt[df_filt["tipo"].isin(sel)]

            elif f_nome == "Atributo":
                opcoes = sorted(df_filt["atributo"].unique().tolist())
                sel = st.multiselect("Atributo", opcoes, key="cat_atrib")
                if sel:
                    df_filt = df_filt[df_filt["atributo"].isin(sel)]

# ── KPIs rápidos do filtro atual ──
k1, k2, k3 = st.columns(3)
with k1:
    kpi_card("Cartas exibidas", f"{len(df_filt):,}".replace(",", "."), f"De {len(df):,} no catálogo".replace(",", "."), "blue")
with k2:
    possuo_qtd = int((df_filt["qtd_estoque"] > 0).sum())
    kpi_card("Você já possui", f"{possuo_qtd:,}".replace(",", "."), "Cartas únicas nesta visão", "green")
with k3:
    copias_total = int(df_filt["qtd_estoque"].sum())
    kpi_card("Cópias no estoque", f"{copias_total:,}".replace(",", "."), "Unidades físicas somadas", "purple")

st.markdown("---")

if df_filt.empty:
    st.warning("Nenhuma carta corresponde aos filtros atuais.")
    st.stop()

# ── Visualização ──
if modo_view == "Tabela":
    df_tab = df_filt[["nome", "franquia", "tipo", "atributo", "possuo", "qtd_estoque"]].rename(
        columns={
            "nome": "Carta",
            "franquia": "Card Game",
            "tipo": "Tipo",
            "atributo": "Atributo",
            "possuo": "Status",
            "qtd_estoque": "Qtd",
        }
    )
    st.dataframe(df_tab, width="stretch", hide_index=True)
else:
    # Paginação leve na galeria
    por_pagina = 20
    total_paginas = max(1, (len(df_filt) - 1) // por_pagina + 1)
    pagina = st.number_input("Página", min_value=1, max_value=total_paginas, value=1, step=1)
    inicio = (pagina - 1) * por_pagina
    fatia = df_filt.iloc[inicio : inicio + por_pagina]

    cols = st.columns(5)
    for idx, row in enumerate(fatia.itertuples()):
        with cols[idx % 5]:
            if row.imagem_url:
                st.image(row.imagem_url, use_container_width=True)
            badge = f"✅ **{row.qtd_estoque}x** no estoque" if row.qtd_estoque > 0 else "⚪ Não possuo"
            st.markdown(f"**{row.nome}**  \n{badge}")
