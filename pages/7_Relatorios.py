import streamlit as st
import pandas as pd
from database import query_df
from ui_theme import aplicar_tema, kpi_card

aplicar_tema(
    "Relatórios",
    "Construtor estilo Snipe-IT: escolha a base, marque as colunas, combine filtros e exporte exatamente o que precisa.",
)

# 1. Escolha da fonte de dados
st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
st.markdown("#### 1. Fonte de Dados do Relatório")
fonte = st.radio(
    "O que você quer puxar?",
    ["Estoque Físico", "Financeiro (Movimentações)", "Catálogo + Minha Coleção", "Decks"],
    horizontal=True,
)
st.markdown("</div>", unsafe_allow_html=True)

# 2. Carrega a base correspondente
if fonte == "Estoque Físico":
    df_base = query_df("""
        SELECT
            e.id AS "ID",
            c.nome AS "Carta",
            COALESCE(f.nome, 'Sem franquia') AS "Franquia",
            COALESCE(c.codigo_set, '') AS "Código Set",
            COALESCE(c.raridade, '') AS "Raridade",
            COALESCE(c.tipo, '') AS "Tipo",
            COALESCE(c.atributo, '') AS "Atributo",
            COALESCE(e.condicao, 'NM') AS "Condição",
            COALESCE(e.idioma, 'PT') AS "Idioma",
            COALESCE(e.localizacao, '—') AS "Local Alocado",
            COALESCE(e.status, 'Colecao') AS "Status",
            COALESCE(e.valor_compra, 0) AS "Valor Compra (R$)"
        FROM estoque_itens e
        JOIN cartas_catalogo c ON c.id = e.carta_id
        LEFT JOIN franquias f ON f.id = c.franquia_id
        ORDER BY e.id DESC
    """)
    colunas_padrao = ["ID", "Carta", "Franquia", "Condição", "Idioma", "Local Alocado", "Status", "Valor Compra (R$)"]
    nome_arquivo = "relatorio_estoque.csv"

elif fonte == "Financeiro (Movimentações)":
    df_base = query_df("""
        SELECT
            m.id AS "ID",
            DATE(m.data_movimento) AS "Data",
            UPPER(COALESCE(m.tipo, 'COMPRA')) AS "Operação",
            COALESCE(c.nome, '—') AS "Carta",
            COALESCE(f.nome, 'Sem franquia') AS "Franquia",
            COALESCE(m.quantidade, 1) AS "Quantidade",
            COALESCE(m.valor_unitario, 0) AS "Valor Unitário (R$)",
            COALESCE(m.valor_total, 0) AS "Valor Total (R$)",
            COALESCE(m.contraparte, '—') AS "Loja / Contraparte"
        FROM movimentacoes m
        LEFT JOIN cartas_catalogo c ON c.id = m.carta_id
        LEFT JOIN franquias f ON f.id = c.franquia_id
        ORDER BY m.data_movimento DESC NULLS LAST, m.id DESC
    """)
    colunas_padrao = ["Data", "Operação", "Carta", "Franquia", "Quantidade", "Valor Total (R$)", "Loja / Contraparte"]
    nome_arquivo = "relatorio_financeiro.csv"

elif fonte == "Catálogo + Minha Coleção":
    df_base = query_df("""
        SELECT
            c.id AS "ID",
            c.nome AS "Carta",
            COALESCE(f.nome, 'Sem franquia') AS "Franquia",
            COALESCE(c.tipo, '') AS "Tipo",
            COALESCE(c.atributo, '') AS "Atributo",
            c.nivel_custo AS "Nível/Link",
            c.ataque AS "ATK",
            c.defesa AS "DEF",
            COUNT(CASE WHEN e.status != 'Vendido' THEN e.id END) AS "Qtd no Estoque",
            CASE
                WHEN COUNT(CASE WHEN e.status != 'Vendido' THEN e.id END) > 0 THEN 'Sim'
                ELSE 'Não'
            END AS "Possuo?"
        FROM cartas_catalogo c
        LEFT JOIN franquias f ON f.id = c.franquia_id
        LEFT JOIN estoque_itens e ON e.carta_id = c.id
        GROUP BY c.id, c.nome, f.nome, c.tipo, c.atributo, c.nivel_custo, c.ataque, c.defesa
        ORDER BY c.nome ASC
    """)
    colunas_padrao = ["Carta", "Franquia", "Tipo", "Atributo", "Qtd no Estoque", "Possuo?"]
    nome_arquivo = "relatorio_catalogo.csv"

else:  # Decks
    df_base = query_df("""
        SELECT
            d.nome AS "Deck",
            COALESCE(f.nome, 'Sem franquia') AS "Franquia",
            COALESCE(d.formato, '—') AS "Formato",
            COALESCE(dc.secao, 'Main') AS "Seção",
            COALESCE(dc.quantidade, 1) AS "Quantidade",
            c.nome AS "Carta",
            COALESCE(c.tipo, '') AS "Tipo"
        FROM deck_cartas dc
        JOIN decks d ON d.id = dc.deck_id
        JOIN cartas_catalogo c ON c.id = dc.carta_id
        LEFT JOIN franquias f ON f.id = d.franquia_id
        ORDER BY d.nome ASC, dc.secao ASC, c.nome ASC
    """)
    colunas_padrao = ["Deck", "Franquia", "Seção", "Quantidade", "Carta"]
    nome_arquivo = "relatorio_decks.csv"

if df_base.empty:
    st.info("Não há dados cadastrados nessa fonte ainda.")
    st.stop()

# 3. Seletor amplo de colunas (estilo Snipe-IT)
st.markdown("#### 2. Escolha as colunas que deseja exibir e exportar")
todas_colunas = list(df_base.columns)
colunas_sel = st.multiselect(
    "Colunas do relatório:",
    options=todas_colunas,
    default=[c for c in colunas_padrao if c in todas_colunas],
)

if not colunas_sel:
    st.warning("Selecione pelo menos uma coluna.")
    st.stop()

# 4. Filtros combináveis dinâmicos
st.markdown("#### 3. Filtros (ligue apenas os que precisar)")
filtros_ativos = st.multiselect(
    "Adicionar filtros:",
    options=[c for c in todas_colunas if c != "ID"],
    placeholder="Ex.: Franquia, Status, Condição, Local Alocado, Possuo?...",
)

df_filt = df_base.copy()
if filtros_ativos:
    cols_f = st.columns(min(len(filtros_ativos), 3))
    for i, col_nome in enumerate(filtros_ativos):
        with cols_f[i % len(cols_f)]:
            valores_unicos = sorted(df_filt[col_nome].dropna().astype(str).unique().tolist())
            if len(valores_unicos) <= 40:
                escolhidos = st.multiselect(f"Filtrar {col_nome}", valores_unicos, key=f"rel_f_{col_nome}")
                if escolhidos:
                    df_filt = df_filt[df_filt[col_nome].astype(str).isin(escolhidos)]
            else:
                termo = st.text_input(f"Buscar em {col_nome}", key=f"rel_t_{col_nome}")
                if termo.strip():
                    df_filt = df_filt[df_filt[col_nome].astype(str).str.contains(termo.strip(), case=False, na=False)]

# 5. KPIs + Prévia + Exportação
k1, k2 = st.columns(2)
with k1:
    kpi_card("Registros no Relatório", f"{len(df_filt):,}".replace(",", "."), f"De {len(df_base):,} totais".replace(",", "."), "blue")
with k2:
    kpi_card("Colunas Selecionadas", f"{len(colunas_sel)}", f"De {len(todas_colunas)} disponíveis", "green")

df_final = df_filt[colunas_sel]
st.dataframe(df_final, width="stretch", hide_index=True)

csv_bytes = df_final.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    label=f"⬇️ Baixar CSV ({len(df_final)} linhas • {len(colunas_sel)} colunas)",
    data=csv_bytes,
    file_name=nome_arquivo,
    mime="text/csv",
    type="primary",
    width="stretch",
)
