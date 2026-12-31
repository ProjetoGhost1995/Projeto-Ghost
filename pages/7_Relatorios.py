from datetime import date, timedelta
import pandas as pd
import streamlit as st
from database import query_df
from ui_theme import aplicar_tema

aplicar_tema("Relatório Customizável", "Relatórios › Relatório Customizável")

st.markdown("<h1 style='margin:0 0 4px 0;font-size:1.9rem;letter-spacing:-0.03em;'>Relatório Customizável</h1>", unsafe_allow_html=True)
st.markdown("<p style='margin:0 0 20px 0;color:#94a3b8;font-size:0.95rem;'>Marque exatamente os campos que você quer no relatório, aplique os filtros à direita e clique em <b>Gerar Relatório</b>.</p>", unsafe_allow_html=True)

# 1. Fonte de dados do relatório
fonte = st.selectbox(
    "Base de dados do relatório:",
    ["Ativos & Estoque", "Metas de Coleção", "Movimentações (Financeiro)", "Decks vs. Estoque"],
)

# Carrega listas para filtros
franquias_df = query_df("SELECT nome FROM franquias ORDER BY nome")
lista_franquias = franquias_df["nome"].tolist() if not franquias_df.empty else []

locais_df = query_df("SELECT nome FROM locais ORDER BY nome")
lista_locais = locais_df["nome"].tolist() if not locais_df.empty else []

# Busca base conforme a fonte
if fonte == "Ativos & Estoque":
    df_base = query_df("""
        SELECT e.id AS ID,
               f.nome AS Franquia,
               c.codigo_set AS Código_Set,
               c.nome AS Nome_Carta,
               c.raridade AS Raridade,
               c.tipo AS Tipo,
               c.atributo AS Atributo,
               c.nivel_custo AS Nível_Custo,
               c.ataque AS ATK,
               c.defesa AS DEF,
               e.condicao AS Condição,
               e.idioma AS Idioma,
               e.localizacao AS Local_Alocado,
               e.status AS Status,
               e.valor_compra AS Custo_R$,
               CASE WHEN e.foto_real IS NOT NULL AND e.foto_real != '' THEN 'Sim' ELSE 'Não' END AS Possui_Foto
        FROM estoque_itens e
        JOIN cartas_catalogo c ON c.id = e.carta_id
        JOIN franquias f ON f.id = c.franquia_id
        ORDER BY e.id DESC
    """)
    campos_grupos = {
        "Identificação": ["ID", "Franquia", "Código_Set", "Nome_Carta"],
        "Atributos da Carta": ["Raridade", "Tipo", "Atributo", "Nível_Custo", "ATK", "DEF"],
        "Estoque & Local": ["Condição", "Idioma", "Local_Alocado", "Status", "Custo_R$", "Possui_Foto"],
    }

elif fonte == "Metas de Coleção":
    df_base = query_df("""
        SELECT f.nome AS Franquia,
               c.codigo_set AS Código_Set,
               c.nome AS Nome_Carta,
               c.raridade AS Raridade,
               c.tipo AS Tipo,
               c.meta_copias AS Meta_Cópias,
               COUNT(CASE WHEN e.status != 'Vendido' THEN e.id END) AS Tenho_no_Estoque,
               GREATEST(c.meta_copias - COUNT(CASE WHEN e.status != 'Vendido' THEN e.id END), 0) AS Faltam
        FROM cartas_catalogo c
        JOIN franquias f ON f.id = c.franquia_id
        LEFT JOIN estoque_itens e ON e.carta_id = c.id
        GROUP BY c.id
        ORDER BY f.nome, c.nome
    """)
    campos_grupos = {
        "Identificação": ["Franquia", "Código_Set", "Nome_Carta", "Raridade", "Tipo"],
        "Progresso da Meta": ["Meta_Cópias", "Tenho_no_Estoque", "Faltam"],
    }

elif fonte == "Movimentações (Financeiro)":
    df_base = query_df("""
        SELECT DATE(m.data_movimento) AS Data,
               m.tipo AS Tipo_Movimento,
               f.nome AS Franquia,
               c.codigo_set AS Código_Set,
               c.nome AS Nome_Carta,
               m.quantidade AS Quantidade,
               m.valor_unitario AS Valor_Unit_R$,
               m.valor_total AS Valor_Total_R$,
               m.contraparte AS Pessoa_Loja
        FROM movimentacoes m
        JOIN cartas_catalogo c ON c.id = m.carta_id
        JOIN franquias f ON f.id = c.franquia_id
        ORDER BY m.data_movimento DESC
    """)
    campos_grupos = {
        "Dados da Movimentação": ["Data", "Tipo_Movimento", "Pessoa_Loja"],
        "Carta": ["Franquia", "Código_Set", "Nome_Carta"],
        "Valores": ["Quantidade", "Valor_Unit_R$", "Valor_Total_R$"],
    }

else:  # Decks vs. Estoque
    df_base = query_df("""
        SELECT d.nome AS Deck,
               d.formato AS Formato,
               f.nome AS Franquia,
               dc.secao AS Seção,
               c.codigo_set AS Código_Set,
               c.nome AS Nome_Carta,
               dc.quantidade AS Qtd_no_Deck,
               (SELECT COUNT(*) FROM estoque_itens e WHERE e.carta_id = c.id AND e.status != 'Vendido') AS Tenho_no_Estoque
        FROM deck_cartas dc
        JOIN decks d ON d.id = dc.deck_id
        JOIN franquias f ON f.id = d.franquia_id
        JOIN cartas_catalogo c ON c.id = dc.carta_id
        ORDER BY d.nome, dc.secao, c.nome
    """)
    campos_grupos = {
        "Deck": ["Deck", "Formato", "Franquia", "Seção"],
        "Carta & Disponibilidade": ["Código_Set", "Nome_Carta", "Qtd_no_Deck", "Tenho_no_Estoque"],
    }

if df_base.empty:
    st.info(f"Ainda não há dados cadastrados em **{fonte}**.")
    st.stop()

todas_colunas = list(df_base.columns)

# Estado dos checkboxes
chave_estado = f"sel_campos_{fonte}"
if chave_estado not in st.session_state:
    st.session_state[chave_estado] = {col: True for col in todas_colunas}

# Layout em 2 colunas estilo /reports/custom do Snipe-IT
col_esq, col_dir = st.columns([1.15, 1.85], gap="large")

with col_esq:
    with st.container(border=True):
        st.markdown("<h3 style='margin:0 0 8px 0;font-size:1.1rem;'>📋 Colunas do Relatório</h3>", unsafe_allow_html=True)

        bc1, bc2 = st.columns(2)
        if bc1.button("Marcar tudo", key=f"all_{fonte}", use_container_width=True):
            for c in todas_colunas:
                st.session_state[f"chk_{fonte}_{c}"] = True
            st.rerun()
        if bc2.button("Limpar tudo", key=f"none_{fonte}", use_container_width=True):
            for c in todas_colunas:
                st.session_state[f"chk_{fonte}_{c}"] = False
            st.rerun()

        st.markdown("---")

        campos_selecionados = []
        for grupo, cols in campos_grupos.items():
            st.markdown(f"<div style='font-size:0.78rem;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;color:#60a5fa;margin:10px 0 4px 0;'>{grupo}</div>", unsafe_allow_html=True)
            for col in cols:
                key_chk = f"chk_{fonte}_{col}"
                if key_chk not in st.session_state:
                    st.session_state[key_chk] = True
                if st.checkbox(col.replace("_", " "), key=key_chk):
                    campos_selecionados.append(col)

with col_dir:
    with st.container(border=True):
        st.markdown("<h3 style='margin:0 0 12px 0;font-size:1.1rem;'>🎛️ Filtros & Opções</h3>", unsafe_allow_html=True)

        filtro_franquia = st.multiselect("Franquia", options=lista_franquias, key=f"f_frq_{fonte}")
        busca_livre = st.text_input("Busca livre (nome, código, etc.)", placeholder="Deixe vazio para trazer tudo...", key=f"f_txt_{fonte}")

        filtro_status = []
        filtro_condicao = []
        filtro_local = []
        somente_foto = "Todos"
        apenas_faltam = False
        filtro_tipo_mov = []
        data_ini = None
        data_fim = None
        filtro_deck = []

        if fonte == "Ativos & Estoque":
            c1, c2 = st.columns(2)
            filtro_status = c1.multiselect("Status", options=sorted(df_base["Status"].dropna().unique().tolist()))
            filtro_condicao = c2.multiselect("Condição", options=sorted(df_base["Condição"].dropna().unique().tolist()))
            c3, c4 = st.columns(2)
            filtro_local = c3.multiselect("Local Alocado", options=lista_locais or sorted(df_base["Local_Alocado"].dropna().unique().tolist()))
            somente_foto = c4.selectbox("Foto Real", ["Todos", "Apenas com foto", "Apenas sem foto"])

        elif fonte == "Metas de Coleção":
            apenas_faltam = st.checkbox("Trazer apenas cartas que ainda faltam (Faltam > 0)")

        elif fonte == "Movimentações (Financeiro)":
            filtro_tipo_mov = st.multiselect("Tipo de Movimento", options=sorted(df_base["Tipo_Movimento"].dropna().unique().tolist()))
            d1, d2 = st.columns(2)
            data_ini = d1.date_input("Data inicial", value=date.today() - timedelta(days=30))
            data_fim = d2.date_input("Data final", value=date.today())

        else:
            decks_unicos = sorted(df_base["Deck"].dropna().unique().tolist())
            filtro_deck = st.multiselect("Decks específicos", options=decks_unicos)

        st.markdown("---")
        o1, o2, o3 = st.columns([2, 1.4, 1.2])
        ordenar_por = o1.selectbox("Ordenar por", options=todas_colunas, index=0)
        ordem_cresc = o2.selectbox("Direção", ["Crescente", "Decrescente"]) == "Crescente"
        formato_saida = o3.selectbox("Formato Export.", ["CSV (Excel)", "JSON"])

        gerar = st.button("🚀 Gerar Relatório", use_container_width=True)

# Só exibe/gera após clicar (ou mantém o último gerado enquanto mexe no download)
if gerar:
    st.session_state["relatorio_gerado"] = True

if st.session_state.get("relatorio_gerado"):
    st.markdown("---")
    if not campos_selecionados:
        st.warning("Marque pelo menos uma coluna na esquerda e clique em **Gerar Relatório**.")
    else:
        df_filt = df_base.copy()

        if filtro_franquia and "Franquia" in df_filt.columns:
            df_filt = df_filt[df_filt["Franquia"].isin(filtro_franquia)]

        if busca_livre.strip():
            termo = busca_livre.strip().lower()
            mask = df_filt.astype(str).apply(lambda col: col.str.lower().str.contains(termo, na=False)).any(axis=1)
            df_filt = df_filt[mask]

        if fonte == "Ativos & Estoque":
            if filtro_status:
                df_filt = df_filt[df_filt["Status"].isin(filtro_status)]
            if filtro_condicao:
                df_filt = df_filt[df_filt["Condição"].isin(filtro_condicao)]
            if filtro_local:
                df_filt = df_filt[df_filt["Local_Alocado"].isin(filtro_local)]
            if somente_foto == "Apenas com foto":
                df_filt = df_filt[df_filt["Possui_Foto"] == "Sim"]
            elif somente_foto == "Apenas sem foto":
                df_filt = df_filt[df_filt["Possui_Foto"] == "Não"]

        elif fonte == "Metas de Coleção" and apenas_faltam:
            df_filt = df_filt[df_filt["Faltam"] > 0]

        elif fonte == "Movimentações (Financeiro)":
            if filtro_tipo_mov:
                df_filt = df_filt[df_filt["Tipo_Movimento"].isin(filtro_tipo_mov)]
            if data_ini and data_fim:
                datas_col = pd.to_datetime(df_filt["Data"]).dt.date
                df_filt = df_filt[(datas_col >= data_ini) & (datas_col <= data_fim)]

        elif fonte == "Decks vs. Estoque" and filtro_deck:
            df_filt = df_filt[df_filt["Deck"].isin(filtro_deck)]

        df_filt = df_filt.sort_values(by=ordenar_por, ascending=ordem_cresc, na_position="last")
        df_final = df_filt[campos_selecionados]

        st.markdown(f"### Resultado do Relatório ({len(df_final)} linhas · {len(campos_selecionados)} colunas)")
        st.dataframe(df_final, use_container_width=True, hide_index=True)

        nome_base = f"ghost_relatorio_{fonte.lower().replace(' ', '_').replace('&', 'e').replace('(', '').replace(')', '').replace('.', '')}"
        if formato_saida == "CSV (Excel)":
            st.download_button(
                "⬇️ Baixar CSV (Excel)",
                df_final.to_csv(index=False, sep=";").encode("utf-8-sig"),
                f"{nome_base}.csv",
                "text/csv",
            )
        else:
            st.download_button(
                "⬇️ Baixar JSON",
                df_final.to_json(orient="records", force_ascii=False, indent=2).encode("utf-8"),
                f"{nome_base}.json",
                "application/json",
            )
