import streamlit as st
from datetime import date
from database import query_df, get_connection
from ui_theme import aplicar_tema
from tcg_apis import buscar_carta

aplicar_tema(
    "Adicionar Carta",
    "Cadastre novas cartas em poucos segundos usando autocomplete do catálogo, busca na API ou entrada manual.",
)

# Carrega locais existentes no banco
locais_df = query_df("SELECT nome FROM locais ORDER BY nome")
lista_locais = locais_df["nome"].tolist() if not locais_df.empty else ["Pasta Principal"]

# Etapa 1 — Identificação (Autocomplete estilo Google + API opcional)
st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
st.markdown("#### 1. Identificação")

game = st.selectbox("Card Game", ["Yu-Gi-Oh!", "Pokémon TCG", "Magic: The Gathering", "Outro"])

# Busca todas as cartas já no catálogo para o autocomplete instantâneo
cat_df = query_df(
    """
    SELECT c.id, c.nome, COALESCE(c.imagem_url, '') AS imagem_url, COALESCE(f.nome, '') AS franquia
    FROM cartas_catalogo c
    LEFT JOIN franquias f ON f.id = c.franquia_id
    ORDER BY c.nome ASC
    """
)
if not cat_df.empty and game != "Outro":
    cat_filtrado = cat_df[cat_df["franquia"] == game]
    if cat_filtrado.empty:
        cat_filtrado = cat_df
else:
    cat_filtrado = cat_df

nomes_catalogo = cat_filtrado["nome"].tolist() if not cat_filtrado.empty else []

st.caption("Digite parte do nome abaixo para ver sugestões instantâneas (estilo Google):")
carta_escolhida_nome = st.selectbox(
    "Buscar no catálogo (digite para filtrar)",
    options=[""] + nomes_catalogo,
    index=0,
    placeholder="Ex.: Ash Blossom, Dark Magician, Toon...",
)

selecionada = None
if carta_escolhida_nome:
    linha = cat_filtrado[cat_filtrado["nome"] == carta_escolhida_nome].iloc[0]
    selecionada = {
        "nome": linha["nome"],
        "imagem": linha["imagem_url"],
    }

# Opção secundária: buscar na API caso a carta ainda não exista no catálogo
with st.expander("Não achou no catálogo? Buscar na API oficial"):
    c2, c3 = st.columns([2.6, 0.9])
    with c2:
        termo = st.text_input("Pesquisar carta na API", placeholder="Digite o nome exato ou parcial...")
    with c3:
        st.write("")
        st.write("")
        pesquisar = st.button("Buscar", type="primary", width="stretch")

    if pesquisar and termo.strip():
        with st.spinner("Consultando catálogo oficial..."):
            st.session_state["resultados_api"] = buscar_carta(game, termo.strip())

    resultados = st.session_state.get("resultados_api", [])
    if resultados:
        opcoes = [r["nome"] for r in resultados]
        idx = st.selectbox("Selecione a carta encontrada na API", range(len(opcoes)), format_func=lambda i: opcoes[i])
        r_api = resultados[idx]
        selecionada = {
            "nome": r_api.get("nome", ""),
            "imagem": r_api.get("imagem", ""),
        }

if selecionada and selecionada.get("imagem"):
    st.image(selecionada["imagem"], width=160)

st.markdown("</div>", unsafe_allow_html=True)

# Etapas 2 e 3 — Coleção e Financeiro
with st.form("form_cadastro_rapido", clear_on_submit=True):
    st.markdown("#### 2. Informações da Coleção")
    a1, a2, a3 = st.columns(3)
    with a1:
        nome = st.text_input("Nome da carta *", value=selecionada["nome"] if selecionada else "")
        codigo = st.text_input("Código do Set (opcional)", value="", placeholder="Ex.: MP22-EN257")
    with a2:
        raridade = st.text_input("Raridade (opcional)", value="", placeholder="Ex.: Secret Rare, Common...")
        localizacao = st.selectbox("Local Alocado", lista_locais)
    with a3:
        idioma = st.selectbox("Idioma", ["PT", "EN", "JP", "ES", "Outro"])
        condicao = st.selectbox("Condição física", ["NM", "LP", "MP", "HP", "D"])

    b1, b2, b3 = st.columns(3)
    with b1:
        status = st.selectbox("Status", ["Colecao", "Em Deck", "Para Troca", "A Venda"])
    with b2:
        quantidade = st.number_input("Quantidade *", min_value=1, value=1, step=1)
    with b3:
        data_aquisicao = st.date_input("Data de aquisição", value=date.today())

    st.markdown("#### 3. Informações Financeiras")
    f1, f2 = st.columns(2)
    with f1:
        preco_unit = st.number_input("Preço pago por unidade (R$)", min_value=0.0, value=0.0, step=0.50, format="%.2f")
    with f2:
        st.metric(
            "Valor total da aquisição",
            f"R$ {preco_unit * quantidade:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
        )

    contraparte = st.text_input("Loja / Vendedor (opcional)", placeholder="Ex: LigaYugioh, Loja Local, Troca...")
    imagem_url = selecionada["imagem"] if selecionada else ""

    salvar = st.form_submit_button("💾 Salvar na Coleção", type="primary", width="stretch")

    if salvar:
        if not nome.strip():
            st.error("O nome da carta é obrigatório.")
        else:
            try:
                conn = get_connection()
                cur = conn.cursor()

                # 1. Garante a franquia e obtém o ID
                cur.execute(
                    "INSERT INTO franquias (nome) VALUES (%s) ON CONFLICT DO NOTHING;",
                    (game,),
                )
                cur.execute("SELECT id FROM franquias WHERE nome = %s LIMIT 1;", (game,))
                franquia_id = cur.fetchone()[0]

                # 2. Busca ou insere a carta no catálogo (sem duplicar)
                cur.execute(
                    "SELECT id FROM cartas_catalogo WHERE franquia_id = %s AND nome = %s LIMIT 1;",
                    (franquia_id, nome.strip()),
                )
                row_cat = cur.fetchone()
                if row_cat:
                    carta_id = row_cat[0]
                    if imagem_url:
                        cur.execute(
                            "UPDATE cartas_catalogo SET imagem_url = %s WHERE id = %s AND (imagem_url IS NULL OR imagem_url = '');",
                            (imagem_url, carta_id),
                        )
                else:
                    cur.execute(
                        """
                        INSERT INTO cartas_catalogo (franquia_id, codigo_set, nome, raridade, imagem_url)
                        VALUES (%s, %s, %s, %s, %s)
                        RETURNING id;
                        """,
                        (franquia_id, codigo.strip(), nome.strip(), raridade.strip(), imagem_url),
                    )
                    carta_id = cur.fetchone()[0]

                # 3. Insere as unidades físicas em estoque_itens e registra em movimentacoes
                for _ in range(int(quantidade)):
                    cur.execute(
                        """
                        INSERT INTO estoque_itens (carta_id, condicao, idioma, localizacao, status, valor_compra)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        RETURNING id;
                        """,
                        (carta_id, condicao, idioma, localizacao, status, float(preco_unit)),
                    )
                    estoque_item_id = cur.fetchone()[0]

                    cur.execute(
                        """
                        INSERT INTO movimentacoes (
                            estoque_item_id, carta_id, tipo, quantidade, valor_unitario, valor_total, contraparte, data_movimento
                        )
                        VALUES (%s, %s, 'COMPRA', 1, %s, %s, %s, %s);
                        """,
                        (estoque_item_id, carta_id, float(preco_unit), float(preco_unit), contraparte.strip(), data_aquisicao),
                    )

                conn.commit()
                cur.close()
                conn.close()
                st.cache_data.clear()
                st.session_state["resultados_api"] = []
                st.success(f"✅ **{quantidade}x {nome.strip()}** salva com sucesso no seu estoque e registrada no financeiro!")
            except Exception as e:
                st.error(f"Erro ao salvar no banco de dados: {e}")
