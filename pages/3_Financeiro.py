import streamlit as st
from database import query_df
from ui_theme import aplicar_tema

aplicar_tema("Financeiro", "Financeiro")

st.markdown("<h1 style='margin:0 0 4px 0;font-size:1.9rem;letter-spacing:-0.03em;'>Financeiro</h1>", unsafe_allow_html=True)
st.markdown("<p style='margin:0 0 20px 0;color:#94a3b8;font-size:0.95rem;'>Acompanhe o resumo simples das suas compras, vendas e trocas.</p>", unsafe_allow_html=True)

df = query_df("""
    SELECT m.data_movimento AS Data, m.tipo AS Tipo, c.nome AS Carta,
           m.quantidade AS Qtd, m.valor_total AS Valor, m.contraparte AS Pessoa_Loja
    FROM movimentacoes m
    JOIN cartas_catalogo c ON c.id = m.carta_id
    ORDER BY m.data_movimento DESC
""")

gasto = float(df[df["Tipo"] == "COMPRA"]["Valor"].sum()) if not df.empty else 0.0
venda = float(df[df["Tipo"] == "VENDA"]["Valor"].sum()) if not df.empty else 0.0
saldo = venda - gasto

def brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

c1, c2, c3 = st.columns(3)
c1.metric("Total em Compras", brl(gasto))
c2.metric("Total em Vendas", brl(venda))
c3.metric("Saldo Líquido", brl(saldo))

st.markdown("---")
filtro_tipo = st.selectbox("Filtrar movimentações:", ["Todas", "COMPRA", "VENDA", "TROCA_ENTRADA", "TROCA_SAIDA", "AJUSTE"])
df_exib = df if filtro_tipo == "Todas" else df[df["Tipo"] == filtro_tipo]
st.dataframe(df_exib, use_container_width=True, hide_index=True)
