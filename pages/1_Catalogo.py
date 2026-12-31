import math
import streamlit as st
import pandas as pd
from database import query_df
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Catálogo", "Explore todas as cartas cadastradas no banco com artes oficiais e filtros rápidos.")

if "cat_pagina" not in st.session_state:
    st.session_state["cat_pagina"] = 1

# KPIs rápidos
res_kpi = query_df("""
    SELECT
        COUNT(*) AS total,
        COUNT(CASE WHEN imagem_url IS NOT NULL AND imagem_url != '' THEN 1 END) AS com_img,
        COUNT(DISTINCT franquia_id) AS franquias
    FROM cartas_catalogo
""")
tot_cat = int(res_kpi["total"][0]) if not res_kpi.empty else 0
tot_img = int(res_kpi["com_img"][0]) if not res_kpi.empty else 0
tot_franq = int(res_kpi["franquias"][0]) if not res_kpi.empty else 0

c1, c2, c3 = st.columns(3)
with c1:
    kpi_card("Cartas no Catálogo", f"{tot_cat:,}".replace(",", "."), "Modelos únicos", "blue")
with c2:
    kpi_card("Com Arte Oficial", f"{tot_img:,}".replace(",", "."), "Prontas para visualização", "green")
with c3:
    kpi_card("Franquias", f"{tot_franq}", "Card games ativos", "orange")

# Carrega opções de filtro
franquias_df = query_df("SELECT nome FROM franquias ORDER BY nome")
lista_franquias = ["Todas"] + (franquias_df["nome"].tolist() if not franquias_df.empty else [])

tipos_df = query_df("SELECT DISTINCT tipo FROM cartas_catalogo WHERE tipo IS NOT NULL AND tipo != '' ORDER BY tipo")
lista_tipos = ["Todos"] + (tipos_df["tipo"].tolist() if not tipos_df.empty else [])

# Barra de busca e filtros
f1, f2, f3, f4 = st.columns([2.2, 1.2, 1.3, 1.2])
with f1:
    busca = st.text_input("Buscar por nome, código ou efeito", placeholder="Ex.: Dark Magician, LOB-005, draw 2...")
with f2:
    sel_franq = st.selectbox("Card Game", lista_franquias)
with f3:
    sel_tipo = st.selectbox("Tipo", lista_tipos)
with f4:
    modo = st.radio("Visualização", ["Galeria", "Tabela"], horizontal=True)

# Monta WHERE
where = ["1=1"]
params = []
if busca.strip():
    like = f"%{busca.strip()}%"
    where.append("(c.nome ILIKE %s OR c.codigo_set ILIKE %s OR c.descricao ILIKE %s)")
    params.extend([like, like, like])
if sel_franq != "Todas":
    where.append("f.nome = %s")
    params.append(sel_franq)
if sel_tipo != "Todos":
    where.append("c.tipo = %s")
    params.append(sel_tipo)

where_sql = " AND ".join(where)

# Conta total filtrado
total_filt = int(query_df(f"""
    SELECT COUNT(*) AS n
    FROM cartas_catalogo c
    LEFT JOIN franquias f ON f.id = c.franquia_id
    WHERE {where_sql}
""", params if params else None)["n"][0])

if total_filt == 0:
    st.warning("Nenhuma carta encontrada com os filtros atuais.")
    st.stop()

# Paginação
por_pag = 20 if modo == "Galeria" else 50
total_pags = max(1, math.ceil(total_filt / por_pag))
if st.session_state["cat_pagina"] > total_pags:
    st.session_state["cat_pagina"] = 1

p1, p2, p3, p4 = st.columns([2.5, 1.5, 0.8, 0.8])
p1.markdown(f"**{total_filt:,}** carta(s) encontrada(s)".replace(",", "."))
p2.markdown(f"Página **{st.session_state['cat_pagina']}** de **{total_pags}**")
if p3.button("⬅️ Anterior", disabled=(st.session_state["cat_pagina"] <= 1), key="cat_prev"):
    st.session_state["cat_pagina"] -= 1
    st.rerun()
if p4.button("Próxima ➡️", disabled=(st.session_state["cat_pagina"] >= total_pags), key="cat_next"):
    st.session_state["cat_pagina"] += 1
    st.rerun()

offset = (st.session_state["cat_pagina"] - 1) * por_pag

df = query_df(f"""
    SELECT
        c.id,
        c.nome,
        COALESCE(f.nome, 'Sem franquia') AS card_game,
        COALESCE(c.codigo_set, '') AS codigo_set,
        COALESCE(c.raridade, '') AS raridade,
        COALESCE(c.tipo, '') AS tipo,
        COALESCE(c.atributo, '') AS atributo,
        c.nivel_custo,
        c.ataque,
        c.defesa,
        COALESCE(c.descricao, '') AS descricao,
        COALESCE(NULLIF(c.imagem_url, ''), '') AS imagem_url
    FROM cartas_catalogo c
    LEFT JOIN franquias f ON f.id = c.franquia_id
    WHERE {where_sql}
    ORDER BY c.nome ASC
    LIMIT %s OFFSET %s
""", (params + [por_pag, offset]))


@st.dialog("Detalhes da Carta", width="large")
def ver_detalhes_cat(row):
    col_img, col_info = st.columns([1, 1.5], gap="large")
    with col_img:
        if row["imagem_url"]:
            st.image(row["imagem_url"], width="stretch")
        else:
            st.markdown(
                '<div class="ghost-card" style="text-align:center;padding:80px 10px;color:#94A3B8;">Sem imagem</div>',
                unsafe_allow_html=True,
            )
    with col_info:
        st.subheader(row["nome"])
        st.markdown(f"<span class='badge-neutral'>{row['card_game']}</span>", unsafe_allow_html=True)
        st.write("")
        st.write(f"**Código Set:** `{row['codigo_set'] or '—'}`  |  **Raridade:** {row['raridade'] or '—'}")
        if row["tipo"] or row["atributo"]:
            st.write(f"**Tipo:** {row['tipo'] or '—'}  |  **Atributo:** {row['atributo'] or '—'}")
        if pd.notna(row["nivel_custo"]):
            st.write(f"**Nível / Link:** {int(row['nivel_custo'])}")
        if pd.notna(row["ataque"]) or pd.notna(row["defesa"]):
            atk = int(row["ataque"]) if pd.notna(row["ataque"]) else "—"
            df_ = int(row["defesa"]) if pd.notna(row["defesa"]) else "—"
            st.write(f"**ATK:** {atk}  /  **DEF:** {df_}")
        if row["descricao"]:
            st.markdown("---")
            st.markdown("**Efeito / Descrição:**")
            st.write(row["descricao"])


if modo == "Galeria":
    cols = st.columns(5)
    for idx, (_, row) in enumerate(df.iterrows()):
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
                <div class="tcg-title" style="font-size:13px;" title="{row['nome']}">{row['nome']}</div>
                <div class="tcg-meta">{row['codigo_set'] or 'S/N'} • {row['raridade'] or '—'}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Ver carta", key=f"cat_det_{int(row['id'])}", width="stretch"):
                ver_detalhes_cat(row)
else:
    st.dataframe(
        df[["id", "nome", "card_game", "codigo_set", "raridade", "tipo", "atributo", "ataque", "defesa"]].rename(
            columns={
                "id": "ID",
                "nome": "Carta",
                "card_game": "Card Game",
                "codigo_set": "Código",
                "raridade": "Raridade",
                "tipo": "Tipo",
                "atributo": "Atributo",
                "ataque": "ATK",
                "defesa": "DEF",
            }
        ),
        width="stretch",
        hide_index=True,
    )
