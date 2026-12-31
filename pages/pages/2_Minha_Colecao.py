import streamlit as st
import pandas as pd
from database import query_df
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Minha Coleção", "Visualize, filtre e gerencie todas as suas cartas em um só lugar.")

# Consulta preservando a estrutura atual do PostgreSQL
sql = """
SELECT 
    e.id,
    c.nome,
    f.nome AS card_game,
    COALESCE(e.edicao, '') AS colecao,
    COALESCE(c.codigo_carta, '') AS codigo,
    COALESCE(e.raridade, 'Common') AS raridade,
    COALESCE(e.idioma, 'PT') AS idioma,
    COALESCE(e.condicao, 'NM') AS condicao,
    COALESCE(e.quantidade, 1) AS quantidade,
    COALESCE(e.preco_aquisicao, 0) AS preco_aquisicao,
    COALESCE(e.valor_mercado, 0) AS valor_mercado,
    COALESCE(c.imagem_url, '') AS imagem_url
FROM estoque_itens e
JOIN cartas_catalogo c ON c.id = e.carta_id
LEFT JOIN franquias f ON f.id = c.franquia_id
ORDER BY e.id DESC
"""
df = query_df(sql)

if df.empty:
    st.info("Nenhuma carta cadastrada ainda. Use **Adicionar Carta** no menu lateral para começar.")
    st.stop()

# Resumo superior
c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Total de Cartas", f"{int(df['quantidade'].sum())}", "Unidades em estoque", "blue")
with c2:
    kpi_card("Cartas Diferentes", f"{len(df)}", "Registros únicos", "blue")
with c3:
    val_total = (df["valor_mercado"] * df["quantidade"]).sum()
    kpi_card("Valor Estimado", f"R$ {val_total:,.2f}", "Cotação atual", "green")
with c4:
    inv_total = (df["preco_aquisicao"] * df["quantidade"]).sum()
    kpi_card("Total Investido", f"R$ {inv_total:,.2f}", "Custo de aquisição", "orange")

# Barra de busca, filtros e modo de visualização
f1, f2, f3, f4, f5 = st.columns([2.2, 1.2, 1.2, 1.2, 1.0])
with f1:
    busca = st.text_input("Buscar por nome ou código", placeholder="Ex.: Blue-Eyes, Charizard...")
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
if busca:
    m = filt["nome"].str.contains(busca, case=False, na=False) | filt["codigo"].str.contains(busca, case=False, na=False)
    filt = filt[m]
if sel_game != "Todos":
    filt = filt[filt["card_game"] == sel_game]
if sel_rar != "Todas":
    filt = filt[filt["raridade"] == sel_rar]
if sel_cond != "Todas":
    filt = filt[filt["condicao"] == sel_cond]

st.caption(f"Mostrando **{len(filt)}** carta(s).")

@st.dialog("Detalhes da Carta", width="large")
def ver_detalhes(row):
    col_img, col_info = st.columns([1, 1.5])
    with col_img:
        if row["imagem_url"]:
            st.image(row["imagem_url"], use_container_width=True)
        else:
            st.markdown('<div class="ghost-card" style="text-align:center;padding:60px 10px;">Sem imagem</div>', unsafe_allow_html=True)
    with col_info:
        st.subheader(row["nome"])
        st.write(f"**Card Game:** {row['card_game']}")
        st.write(f"**Coleção / Edição:** {row['colecao'] or '—'}")
        st.write(f"**Código:** {row['codigo'] or '—'}")
        st.write(f"**Raridade:** {row['raridade']} | **Idioma:** {row['idioma']} | **Condição:** {row['condicao']}")
        st.write(f"**Quantidade:** {int(row['quantidade'])}")
        st.write(f"**Preço de aquisição:** R$ {float(row['preco_aquisicao']):,.2f}")
        st.write(f"**Valor estimado atual:** R$ {float(row['valor_mercado']):,.2f}")

if modo == "Galeria":
    cols = st.columns(4)
    for idx, (_, row) in enumerate(filt.iterrows()):
        with cols[idx % 4]:
            st.markdown('<div class="tcg-card">', unsafe_allow_html=True)
            if row["imagem_url"]:
                st.image(row["imagem_url"], use_container_width=True)
            else:
                st.markdown('<div style="height:220px;background:#F5F7FA;border-radius:8px;display:flex;align-items:center;justify-content:center;color:#7A8798;">Sem imagem</div>', unsafe_allow_html=True)
            st.markdown(f"""
                <div class="tcg-title" title="{row['nome']}">{row['nome']}</div>
                <div class="tcg-meta">{row['card_game']} • {row['raridade']}</div>
                <div class="tcg-meta">Cond: {row['condicao']} • Qtd: {int(row['quantidade'])}</div>
                <div class="tcg-price">R$ {float(row['valor_mercado']):,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Detalhes", key=f"det_{row['id']}", use_container_width=True):
                ver_detalhes(row)
else:
    st.dataframe(
        filt[[
            "nome", "card_game", "colecao", "codigo", "raridade",
            "idioma", "condicao", "quantidade", "preco_aquisicao", "valor_mercado"
        ]],
        use_container_width=True,
        hide_index=True,
    )
