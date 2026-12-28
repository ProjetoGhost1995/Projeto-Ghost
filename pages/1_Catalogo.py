import pandas as pd
import streamlit as st
from database import query_df, execute
from ui_theme import aplicar_tema

aplicar_tema("Catálogo", "Catálogo de Cartas")

st.markdown("<h1 style='margin:0 0 4px 0;font-size:1.9rem;letter-spacing:-0.03em;'>Catálogo de Cartas</h1>", unsafe_allow_html=True)
st.markdown("<p style='margin:0 0 20px 0;color:#94a3b8;font-size:0.95rem;'>Gerencie os modelos de cartas, defina metas de cópias e importe lotes em CSV.</p>", unsafe_allow_html=True)

franquias = query_df("SELECT id, nome FROM franquias ORDER BY nome")
franquia_map = dict(zip(franquias["nome"], franquias["id"])) if not franquias.empty else {}

aba_lista, aba_novo, aba_csv = st.tabs(["Lista de Cartas", "Cadastrar Nova", "Importar CSV"])

with aba_lista:
    c1, c2 = st.columns([3, 1.5])
    busca_cat = c1.text_input("Buscar no catálogo", placeholder="🔎  Buscar por nome ou código do set...", label_visibility="collapsed")
    frq_filtro = c2.selectbox("Franquia", ["Todas"] + list(franquia_map.keys()), label_visibility="collapsed")

    where = ["1=1"]
    params = []
    if busca_cat.strip():
        where.append("(c.nome LIKE %s OR c.codigo_set LIKE %s)")
        like = f"%{busca_cat.strip()}%"
        params.extend([like, like])
    if frq_filtro != "Todas":
        where.append("f.nome = %s")
        params.append(frq_filtro)

    df = query_df(f"""
        SELECT c.id AS ID, f.nome AS Franquia, c.codigo_set AS Código,
               c.nome AS Nome, c.raridade AS Raridade, c.tipo AS Tipo, c.meta_copias AS Meta
        FROM cartas_catalogo c
        JOIN franquias f ON f.id = c.franquia_id
        WHERE {" AND ".join(where)}
        ORDER BY c.id DESC
        LIMIT 200
    """, params if params else None)

    st.caption(f"Exibindo até 200 resultados ({len(df)} encontrados nesta busca).")
    st.dataframe(df, use_container_width=True, hide_index=True)

with aba_novo:
    if not franquia_map:
        st.warning("Cadastre pelo menos uma franquia em **Cadastros Base** primeiro.")
    else:
        with st.container(border=True):
            with st.form("form_catalogo", clear_on_submit=True):
                col1, col2 = st.columns(2)
                franquia = col1.selectbox("Franquia", list(franquia_map.keys()))
                nome = col2.text_input("Nome da Carta *")
                col3, col4, col5 = st.columns(3)
                codigo_set = col3.text_input("Código do Set (ex: LOB-001)")
                raridade = col4.text_input("Raridade (ex: Ultra Rare)")
                meta_copias = col5.number_input("Meta de Cópias", min_value=1, value=3)
                col6, col7, col8, col9 = st.columns(4)
                tipo = col6.text_input("Tipo")
                atributo = col7.text_input("Atributo / Cor")
                nivel_custo = col8.text_input("Nível / Custo")
                ataque = col9.text_input("ATK / Poder")
                defesa = st.text_input("DEF / Resistência")
                descricao = st.text_area("Efeito / Descrição")
                if st.form_submit_button("Salvar no Catálogo"):
                    if nome.strip():
                        execute(
                            """INSERT INTO cartas_catalogo
                               (franquia_id, codigo_set, nome, raridade, tipo, atributo, nivel_custo, ataque, defesa, descricao, meta_copias)
                               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (franquia_map[franquia], codigo_set, nome.strip(), raridade, tipo, atributo, nivel_custo, ataque, defesa, descricao, meta_copias)
                        )
                        st.success(f"'{nome}' cadastrada com sucesso!")
                    else:
                        st.error("O nome da carta é obrigatório.")

with aba_csv:
    with st.container(border=True):
        st.markdown("<h3 style='margin-top:0;'>Importação em Lote (CSV)</h3>", unsafe_allow_html=True)
        st.caption("Suba um arquivo `.csv` com suas cartas para cadastrar tudo de uma vez no MySQL.")

        if not franquia_map:
            st.warning("Cadastre pelo menos uma franquia em **Cadastros Base** antes de importar.")
        else:
            modelo_df = pd.DataFrame([
                {
                    "franquia": "Yu-Gi-Oh!", "codigo_set": "LOB-005", "nome": "Dark Magician",
                    "raridade": "Ultra Rare", "tipo": "Spellcaster", "atributo": "DARK",
                    "nivel_custo": "7", "ataque": "2500", "defesa": "2100",
                    "descricao": "The ultimate wizard in terms of attack and defense.", "meta_copias": 3,
                }
            ])
            st.download_button(
                "Baixar Planilha Modelo (.csv)",
                modelo_df.to_csv(index=False).encode("utf-8-sig"),
                "modelo_catalogo_ghost.csv",
                "text/csv",
            )
            st.markdown("---")
            franquia_padrao = st.selectbox("Franquia padrão (caso a coluna 'franquia' esteja vazia):", list(franquia_map.keys()))
            arquivo_csv = st.file_uploader("Escolha o arquivo CSV preenchido", type=["csv"])

            if arquivo_csv is not None:
                try:
                    try:
                        df_imp = pd.read_csv(arquivo_csv, sep=None, engine="python", encoding="utf-8-sig")
                    except UnicodeDecodeError:
                        arquivo_csv.seek(0)
                        df_imp = pd.read_csv(arquivo_csv, sep=None, engine="python", encoding="latin1")
                    df_imp.columns = [c.strip().lower() for c in df_imp.columns]

                    if "nome" not in df_imp.columns:
                        st.error("O arquivo CSV precisa ter pelo menos a coluna **`nome`**.")
                    else:
                        st.dataframe(df_imp.head(20), use_container_width=True, hide_index=True)
                        if st.button("Confirmar Importação"):
                            importadas = 0
                            for _, row in df_imp.iterrows():
                                nome_carta = str(row.get("nome", "")).strip()
                                if not nome_carta or nome_carta.lower() == "nan":
                                    continue
                                frq_nome = str(row.get("franquia", "")).strip() if "franquia" in df_imp.columns else ""
                                f_id = franquia_map[frq_nome] if frq_nome in franquia_map else franquia_map[franquia_padrao]
                                def val(col):
                                    v = row.get(col, "")
                                    return "" if pd.isna(v) else str(v).strip()
                                try:
                                    meta_val = int(float(row.get("meta_copias", 3))) if not pd.isna(row.get("meta_copias", 3)) else 3
                                except Exception:
                                    meta_val = 3
                                execute(
                                    """INSERT INTO cartas_catalogo
                                       (franquia_id, codigo_set, nome, raridade, tipo, atributo, nivel_custo, ataque, defesa, descricao, meta_copias)
                                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                                    (f_id, val("codigo_set"), nome_carta, val("raridade"), val("tipo"), val("atributo"), val("nivel_custo"), val("ataque"), val("defesa"), val("descricao"), meta_val)
                                )
                                importadas += 1
                            st.success(f"Importação concluída: **{importadas}** cartas cadastradas.")
                except Exception as e:
                    st.error(f"Erro ao ler o arquivo CSV: {e}")
