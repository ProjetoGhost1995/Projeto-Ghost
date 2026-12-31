import streamlit as st
from datetime import date
from database import query_df, execute
from ui_theme import aplicar_tema
from tcg_apis import buscar_carta

aplicar_tema("Adicionar Carta", "Cadastre novas cartas em poucos segundos usando busca automática ou entrada manual.")

# Etapa 1 — Identificação
st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
st.markdown("#### 1. Identificação")
c1, c2, c3 = st.columns([1.2, 2.2, 0.8])
with c1:
    game = st.selectbox("Card Game", ["Yu-Gi-Oh!", "Pokémon TCG", "Magic: The Gathering", "Outro"])
with c2:
    termo = st.text_input("Pesquisar carta na API", placeholder="Digite o nome da carta...")
with c3:
    st.write("")
    st.write("")
    pesquisar = st.button("Buscar", type="primary", use_container_width=True)

if pesquisar and termo:
    with st.spinner("Consultando catálogo oficial..."):
        st.session_state["resultados_api"] = buscar_carta(game, termo)

selecionada = None
resultados = st.session_state.get("resultados_api", [])
if resultados:
    opcoes = [f"{r['nome']} ({r['codigo']} • {r['raridade']})" for r in resultados]
    idx = st.selectbox("Selecione a carta encontrada", range(len(opcoes)), format_func=lambda i: opcoes[i])
    selecionada = resultados[idx]
    if selecionada["imagem"]:
        st.image(selecionada["imagem"], width=160)
st.markdown("</div>", unsafe_allow_html=True)

# Etapas 2 e 3 — Coleção e Financeiro
with st.form("form_cadastro_rapido", clear_on_submit=True):
    st.markdown("#### 2. Informações da Coleção")
    a1, a2, a3 = st.columns(3)
    with a1:
        nome = st.text_input("Nome da carta *", value=selecionada["nome"] if selecionada else "")
        colecao = st.text_input("Coleção / Edição", value=selecionada["colecao"] if selecionada else "")
    with a2:
        codigo = st.text_input("Código da carta", value=selecionada["codigo"] if selecionada else "")
        raridade = st.text_input("Raridade", value=selecionada["raridade"] if selecionada else "Common")
    with a3:
        idioma = st.selectbox("Idioma", ["PT", "EN", "JP", "ES", "Outro"])
        condicao = st.selectbox("Condição física", ["M", "NM", "SP/LP", "MP", "HP", "D/DM"])

    b1, b2 = st.columns(2)
    with b1:
        quantidade = st.number_input("Quantidade *", min_value=1, value=1, step=1)
    with b2:
        data_aquisicao = st.date_input("Data de aquisição", value=date.today())

    st.markdown("#### 3. Informações Financeiras")
    f1, f2, f3 = st.columns(3)
    with f1:
        preco_unit = st.number_input("Preço pago por unidade (R$)", min_value=0.0, value=0.0, step=0.50)
    with f2:
        st.metric("Valor total da aquisição", f"R$ {preco_unit * quantidade:,.2f}")
    with f3:
        valor_est = st.number_input("Valor estimado atual (R$)", min_value=0.0, value=0.0, step=0.50)

    obs = st.text_area("Observações", placeholder="Opcional: vendedor, troca, estado de bordas...")
    imagem_url = selecionada["imagem"] if selecionada else ""

    salvar = st.form_submit_button("Salvar na Coleção", type="primary", use_container_width=True)

    if salvar:
        if not nome.strip():
            st.error("O nome da carta é obrigatório.")
        else:
            st.success(f"**{nome}** pronta para ser gravada com **{quantidade}x** unidade(s)!")
            # Ajuste os nomes exatos das colunas se houver alguma diferença no seu schema PostgreSQL:
            # execute("INSERT INTO cartas_catalogo (nome, codigo_carta, imagem_url) VALUES (%s, %s, %s)", (nome, codigo, imagem_url))
