import streamlit as st
import pandas as pd
from database import query_df
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Financeiro", "Acompanhe investimentos, vendas, fluxo de caixa e histórico de movimentações.")


def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


sql = """
SELECT
    m.id,
    m.data_movimento,
    UPPER(COALESCE(m.tipo, 'COMPRA')) AS tipo,
    COALESCE(c.nome, 'Carta não identificada') AS carta,
    COALESCE(f.nome, 'Sem franquia') AS card_game,
    COALESCE(m.quantidade, 1) AS quantidade,
    COALESCE(m.valor_unitario, 0) AS valor_unitario,
    COALESCE(m.valor_total, 0) AS valor_total,
    COALESCE(m.contraparte, '—') AS contraparte
FROM movimentacoes m
LEFT JOIN cartas_catalogo c ON c.id = m.carta_id
LEFT JOIN franquias f ON f.id = c.franquia_id
ORDER BY m.data_movimento DESC NULLS LAST, m.id DESC
"""
df = query_df(sql)

if df.empty:
    st.info("Nenhuma movimentação financeira registrada ainda. Ao adicionar cartas em **Adicionar Carta**, as compras aparecem aqui automaticamente.")
    st.stop()

df["data_movimento"] = pd.to_datetime(df["data_movimento"], errors="coerce")
df["valor_total"] = pd.to_numeric(df["valor_total"], errors="coerce").fillna(0.0)
df["valor_unitario"] = pd.to_numeric(df["valor_unitario"], errors="coerce").fillna(0.0)

# Filtros
f1, f2, f3 = st.columns([1.2, 1.2, 2.0])
with f1:
    tipos = ["Todos"] + sorted(df["tipo"].dropna().unique().tolist())
    sel_tipo = st.selectbox("Tipo de Operação", tipos)
with f2:
    games = ["Todos"] + sorted(df["card_game"].dropna().unique().tolist())
    sel_game = st.selectbox("Card Game", games)
with f3:
    busca = st.text_input("Buscar carta ou loja/vendedor", placeholder="Ex.: Dark Magician, LigaYugioh...")

filt = df.copy()
if sel_tipo != "Todos":
    filt = filt[filt["tipo"] == sel_tipo]
if sel_game != "Todos":
    filt = filt[filt["card_game"] == sel_game]
if busca.strip():
    t = busca.strip()
    m = filt["carta"].str.contains(t, case=False, na=False) | filt["contraparte"].str.contains(t, case=False, na=False)
    filt = filt[m]

if filt.empty:
    st.warning("Nenhuma movimentação encontrada para os filtros selecionados.")
    st.stop()

# Cálculo de KPIs
total_compras = float(filt.loc[filt["tipo"] == "COMPRA", "valor_total"].sum())
total_vendas = float(filt.loc[filt["tipo"] == "VENDA", "valor_total"].sum())
saldo_liquido = total_vendas - total_compras
total_ops = len(filt)

c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("Total em Compras", brl(total_compras), "Capital investido", "orange")
with c2:
    kpi_card("Total em Vendas", brl(total_vendas), "Receita realizada", "green")
with c3:
    cor_saldo = "green" if saldo_liquido >= 0 else "blue"
    kpi_card("Saldo Líquido", brl(saldo_liquido), "Vendas - Compras", cor_saldo)
with c4:
    kpi_card("Movimentações", f"{total_ops}", "Registros filtrados", "blue")

# Gráfico mensal (Compras vs Vendas)
st.markdown("#### 📊 Fluxo Mensal (Compras vs Vendas)")
df_graf = filt.dropna(subset=["data_movimento"]).copy()
if not df_graf.empty:
    df_graf["mes"] = df_graf["data_movimento"].dt.to_period("M").astype(str)
    pivot = (
        df_graf[df_graf["tipo"].isin(["COMPRA", "VENDA"])]
        .pivot_table(index="mes", columns="tipo", values="valor_total", aggfunc="sum", fill_value=0)
        .sort_index()
    )
    if not pivot.empty:
        st.bar_chart(pivot, height=280)
    else:
        st.caption("Sem compras ou vendas no período filtrado para exibir no gráfico.")
else:
    st.caption("As movimentações filtradas ainda não possuem data válida para o gráfico.")

# Tabela de Histórico
st.markdown("#### 🧾 Histórico de Movimentações")
tabela = filt.copy()
tabela["data_fmt"] = tabela["data_movimento"].dt.strftime("%d/%m/%Y").fillna("—")
tabela["unit_fmt"] = tabela["valor_unitario"].apply(brl)
tabela["total_fmt"] = tabela["valor_total"].apply(brl)

st.dataframe(
    tabela[["id", "data_fmt", "tipo", "carta", "card_game", "quantidade", "unit_fmt", "total_fmt", "contraparte"]].rename(
        columns={
            "id": "ID",
            "data_fmt": "Data",
            "tipo": "Tipo",
            "carta": "Carta",
            "card_game": "Card Game",
            "quantidade": "Qtd",
            "unit_fmt": "Unitário",
            "total_fmt": "Total",
            "contraparte": "Loja / Contraparte",
        }
    ),
    width="stretch",
    hide_index=True,
)
