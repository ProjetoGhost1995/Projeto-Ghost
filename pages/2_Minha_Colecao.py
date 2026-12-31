import os
import streamlit as st
import pandas as pd
from database import query_df
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Minha Coleção", "Visualize, filtre e gerencie todas as suas cartas em um só lugar.")

# Busca estoque real trazendo imagem_url oficial do catálogo (e foto_real como alternativa)
sql = """
SELECT
    e.id,
    e.carta_id,
    c.nome,
    COALESCE(f.nome, 'Sem franquia') AS card_game,
    COALESCE(c.codigo_set, '') AS codigo,
    COALESCE(c.raridade, 'Common') AS raridade,
    COALESCE(c.tipo, '') AS tipo,
    COALESCE(c.atributo, '') AS atributo,
    c.ataque,
    c.defesa,
    COALESCE(c.descricao, '') AS descricao,
    COALESCE(e.idioma, 'PT') AS idioma,
    COALESCE(e.condicao, 'NM') AS condicao,
    COALESCE(e.localizacao, '—') AS localizacao,
    COALESCE(e.status, 'Colecao') AS status,
    COALESCE(e.valor_compra, 0) AS preco_aquisicao,
    COALESCE(NULLIF(c.imagem_url, ''), '') AS imagem_oficial,
    COALESCE(NULLIF(e.foto_real, ''), '') AS foto_real
FROM estoque_itens e
JOIN cartas_catalogo c ON c.id = e.carta_id
LEFT JOIN franquias f ON f.id = c.franquia_id
WHERE e.status != 'Vendido'
ORDER BY c.nome ASC, e.id DESC
"""
df = query_df(sql)

if df.empty:
    st.info("Nenhuma carta ativa cadastrada ainda. Use **Adicionar Carta** ou **Estoque & Fotos** no menu lateral para começar.")
    st.stop()


def resolver_imagem(imagem_oficial: str, foto_real: str) -> str:
    """Usa foto_real se existir localmente/for URL; caso contrário usa a arte oficial do catálogo."""
    if foto_real and (foto_real.startswith("http") or os.path.exists(foto_real)):
        return foto_real
    if imagem_oficial:
        return imagem_oficial
    return ""


def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df["img_exibir"] = df.apply(lambda r: resolver_imagem(r["imagem_oficial"], r["foto_real"]), axis=1)

# KPIs superiores
c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Total de Cópias", f"{len(df)}", "Unidades ativas no estoque", "blue")
with c2:
    kpi_card("Cartas Diferentes", f"{df['carta_id'].nunique()}", "Modelos únicos", "blue")
with c3:
    inv_total = float(df["preco_aquisicao"].sum())
    kpi_card("Total Investido", brl(inv_total), "Soma do custo pago", "green")
with c4:
    com_arte = int((df["img_exibir"] != "").sum())
    kpi_card("Com Arte Oficial", f"{com_arte}", "Prontas na galeria", "orange")

# Barra de busca e filtros
f1, f2, f3, f4, f5 = st.columns([2.2, 1.2, 1.2, 1.1, 1.2])
with f1:
    busca = st.text_input("Buscar por nome ou código", placeholder="Ex.: Dark Magician, LOB-005...")
with f2:
    games = ["Todos"] + sorted(df["card_game"].dropna().unique().tolist())
    sel_game = st.selectbox("Card Game", games)
with f3:
    rars = ["Todas"] + sorted(df["raridade"].dropna().unique().tolist())
    sel_rar = st.selectbox("Raridade", rars)
with f4:
    conds = ["Todas"] + sorted(df["condicao"].dropna().unique().tolist())
    sel_cond = st.selectbox("Condição", conds)
with f5:
    modo = st.radio("Visualização", ["Galeria", "Tabela"], horizontal=True)

# Aplicação dos filtros
filt = df.copy()
if busca.strip():
    termo = busca.strip()
    m = filt["nome"].str.contains(termo, case=False, na=False) | filt["codigo"].str.contains(termo, case=False, na=False)
    filt = filt[m]
if sel_game != "Todos":
    filt = filt[filt["card_game"] == sel_game]
if sel_rar != "Todas":
    filt = filt[filt["raridade"] == sel_rar]
if sel_cond != "Todas":
    filt = filt[filt["condicao"] == sel_cond]

if filt.empty:
    st.warning("Nenhuma carta encontrada com os filtros atuais.")
    st.stop()

# Agrupamento por carta para a Galeria (evita repetir cards iguais e mostra badge x2, x3...)
agrupado = (
    filt.groupby("carta_id", as_index=False)
    .agg(
        nome=("nome", "first"),
        card_game=("card_game", "first"),
        codigo=("codigo", "first"),
        raridade=("raridade", "first"),
        tipo=("tipo", "first"),
        atributo=("atributo", "first"),
        ataque=("ataque", "first"),
        defesa=("defesa", "first"),
        descricao=("descricao", "first"),
        img_exibir=("img_exibir", "first"),
        qtd=("id", "count"),
        valor_total=("preco_aquisicao", "sum"),
        valor_medio=("preco_aquisicao", "mean"),
    )
    .sort_values(by="nome", ascending=True)
)

st.caption(f"Mostrando **{len(filt)}** unidade(s) (**{len(agrupado)}** carta(s) única(s)).")


@st.dialog("Detalhes da Carta", width="large")
def ver_detalhes(row_grp):
    copias = filt[filt["carta_id"] == row_grp["carta_id"]].copy()
    col_img, col_info = st.columns([1, 1.5], gap="large")
    with col_img:
        if row_grp["img_exibir"]:
            st.image(row_grp["img_exibir"], width="stretch")
        else:
            st.markdown(
                '<div class="ghost-card" style="text-align:center;padding:80px 10px;color:#94A3B8;">Sem imagem</div>',
                unsafe_allow_html=True,
            )
    with col_info:
        st.subheader(row_grp["nome"])
        st.markdown(f"<span class='badge-neutral'>{row_grp['card_game']}</span> &nbsp; <span class='kpi-badge-blue'>x{int(row_grp['qtd'])} no estoque</span>", unsafe_allow_html=True)
        st.write("")
        st.write(f"**Código Set:** `{row_grp['codigo'] or '—'}`  |  **Raridade:** {row_grp['raridade']}")
        if row_grp["tipo"] or row_grp["atributo"]:
            st.write(f"**Tipo:** {row_grp['tipo'] or '—'}  |  **Atributo:** {row_grp['atributo'] or '—'}")
        if pd.notna(row_grp["ataque"]) or pd.notna(row_grp["defesa"]):
            atk = int(row_grp["ataque"]) if pd.notna(row_grp["ataque"]) else "—"
            df_ = int(row_grp["defesa"]) if pd.notna(row_grp["defesa"]) else "—"
            st.write(f"**ATK:** {atk}  /  **DEF:** {df_}")
        if row_grp["descricao"]:
            with st.expander("📖 Efeito / Descrição", expanded=False):
                st.write(row_grp["descricao"])

        st.markdown("---")
        st.markdown("##### 📦 Suas cópias no estoque")
        tabela_copias = copias[["id", "condicao", "idioma", "localizacao", "status", "preco_aquisicao"]].rename(
            columns={
                "id": "ID",
                "condicao": "Condição",
                "idioma": "Idioma",
                "localizacao": "Local",
                "status": "Status",
                "preco_aquisicao": "Custo (R$)",
            }
        )
        st.dataframe(tabela_copias, width="stretch", hide_index=True)


if modo == "Galeria":
    cols = st.columns(4)
    for idx, (_, row) in enumerate(agrupado.iterrows()):
        with cols[idx % 4]:
            st.markdown('<div class="tcg-card">', unsafe_allow_html=True)
            if row["img_exibir"]:
                st.image(row["img_exibir"], width="stretch")
            else:
                st.markdown(
                    '<div style="height:260px;background:#1A1E2E;border-radius:10px;display:flex;align-items:center;justify-content:center;color:#94A3B8;font-size:13px;">Sem imagem</div>',
                    unsafe_allow_html=True,
                )
            st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;gap:6px;">
                    <div class="tcg-title" style="margin-top:0;" title="{row['nome']}">{row['nome']}</div>
                    <span class="kpi-badge-blue" style="margin-top:0;padding:2px 8px;font-size:11px;">x{int(row['qtd'])}</span>
                </div>
                <div class="tcg-meta">{row['card_game']} • {row['raridade']}</div>
                <div class="tcg-price">{brl(float(row['valor_total']))}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Detalhes", key=f"det_{row['carta_id']}", width="stretch"):
                ver_detalhes(row)
else:
    st.dataframe(
        filt[[
            "id", "nome", "card_game", "codigo", "raridade",
            "idioma", "condicao", "localizacao", "status", "preco_aquisicao"
        ]].rename(columns={
            "id": "ID",
            "nome": "Carta",
            "card_game": "Card Game",
            "codigo": "Código",
            "raridade": "Raridade",
            "idioma": "Idioma",
            "condicao": "Condição",
            "localizacao": "Local",
            "status": "Status",
            "preco_aquisicao": "Custo (R$)",
        }),
        width="stretch",
        hide_index=True,
    )
