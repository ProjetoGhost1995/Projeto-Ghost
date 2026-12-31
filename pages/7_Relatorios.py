import streamlit as st
import pandas as pd
from database import query_df
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Relatórios", "Análises consolidadas da coleção e exportação de dados em CSV.")


def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# Carrega Estoque
df_est = query_df("""
    SELECT
        e.id,
        c.nome AS carta,
        COALESCE(f.nome, 'Sem franquia') AS franquia,
        COALESCE(c.codigo_set, '') AS codigo_set,
        COALESCE(c.raridade, '') AS raridade,
        COALESCE(e.condicao, 'NM') AS condicao,
        COALESCE(e.idioma, 'PT') AS idioma,
        COALESCE(e.localizacao, '—') AS localizacao,
        COALESCE(e.status, 'Colecao') AS status,
        COALESCE(e.valor_compra, 0) AS valor_compra
    FROM estoque_itens e
    JOIN cartas_catalogo c ON c.id = e.carta_id
    LEFT JOIN franquias f ON f.id = c.franquia_id
    ORDER BY e.id DESC
""")

# Carrega Movimentações
df_mov = query_df("""
    SELECT
        m.id,
        m.data_movimento,
        UPPER(COALESCE(m.tipo, 'COMPRA')) AS tipo,
        COALESCE(c.nome, 'Carta não identificada') AS carta,
        COALESCE(f.nome, 'Sem franquia') AS franquia,
        COALESCE(m.quantidade, 1) AS quantidade,
        COALESCE(m.valor_unitario, 0) AS valor_unitario,
        COALESCE(m.valor_total, 0) AS valor_total,
        COALESCE(m.contraparte, '—') AS contraparte
    FROM movimentacoes m
    LEFT JOIN cartas_catalogo c ON c.id = m.carta_id
    LEFT JOIN franquias f ON f.id = c.franquia_id
    ORDER BY m.data_movimento DESC NULLS LAST, m.id DESC
""")

# KPIs Consolidados
ativos = df_est[df_est["status"] != "Vendido"] if not df_est.empty else pd.DataFrame()
tot_ativos = len(ativos)
val_estoque = float(ativos["valor_compra"].sum()) if not ativos.empty else 0.0
tot_compras = float(df_mov.loc[df_mov["tipo"] == "COMPRA", "valor_total"].sum()) if not df_mov.empty else 0.0
tot_vendas = float(df_mov.loc[df_mov["tipo"] == "VENDA", "valor_total"].sum()) if not df_mov.empty else 0.0

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Itens Ativos", f"{tot_ativos}", "Exceto vendidos", "blue")
with c2:
    kpi_card("Valor do Estoque", brl(val_estoque), "Custo acumulado ativo", "green")
with c3:
    kpi_card("Total em Compras", brl(tot_compras), "Histórico financeiro", "orange")
with c4:
    kpi_card("Total em Vendas", brl(tot_vendas), "Receita realizada", "green")

st.markdown("---")

if ativos.empty:
    st.info("Nenhum item ativo no estoque para gerar gráficos.")
else:
    g1, g2 = st.columns(2, gap="large")
    with g1:
        st.markdown("#### 📊 Distribuição por Status")
        st.bar_chart(ativos["status"].value_counts(), height=260)
    with g2:
        st.markdown("#### 🎮 Distribuição por Franquia")
        st.bar_chart(ativos["franquia"].value_counts(), height=260)

    g3, g4 = st.columns(2, gap="large")
    with g3:
        st.markdown("#### ✨ Distribuição por Condição")
        st.bar_chart(ativos["condicao"].value_counts(), height=260)
    with g4:
        st.markdown("#### 📍 Valor Alocado por Local (R$)")
        val_local = ativos.groupby("localizacao")["valor_compra"].sum().sort_values(ascending=False)
        st.bar_chart(val_local, height=260)

st.markdown("---")
st.markdown("#### 📥 Exportar Dados (CSV)")

d1, d2 = st.columns(2)
with d1:
    st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
    st.markdown("**Estoque Completo**")
    st.caption(f"{len(df_est)} registro(s) disponível(is) para download.")
    csv_est = df_est.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="⬇️ Baixar Estoque (CSV)",
        data=csv_est,
        file_name="ghost_erp_estoque.csv",
        mime="text/csv",
        type="primary",
        width="stretch",
        disabled=df_est.empty,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with d2:
    st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
    st.markdown("**Histórico Financeiro**")
    st.caption(f"{len(df_mov)} movimentação(ões) disponível(is) para download.")
    csv_mov = df_mov.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="⬇️ Baixar Financeiro (CSV)",
        data=csv_mov,
        file_name="ghost_erp_financeiro.csv",
        mime="text/csv",
        type="primary",
        width="stretch",
        disabled=df_mov.empty,
    )
    st.markdown("</div>", unsafe_allow_html=True)
