import os
import streamlit as st
from database import query_df, execute
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Estoque & Fotos", "Gerencie fotos reais, condições e edite os itens físicos da sua coleção.")

PASTA_FOTOS = "fotos_estoque"
os.makedirs(PASTA_FOTOS, exist_ok=True)

locais_df = query_df("SELECT nome FROM locais ORDER BY nome")
lista_locais = locais_df["nome"].tolist() if not locais_df.empty else ["Pasta Principal"]

sql = """
SELECT
    e.id,
    e.carta_id,
    c.nome,
    COALESCE(f.nome, 'Sem franquia') AS card_game,
    COALESCE(c.codigo_set, '') AS codigo_set,
    COALESCE(c.raridade, '') AS raridade,
    COALESCE(e.condicao, 'NM') AS condicao,
    COALESCE(e.idioma, 'PT') AS idioma,
    COALESCE(e.localizacao, '—') AS localizacao,
    COALESCE(e.status, 'Colecao') AS status,
    COALESCE(e.valor_compra, 0) AS valor_compra,
    COALESCE(NULLIF(e.foto_real, ''), '') AS foto_real,
    COALESCE(NULLIF(c.imagem_url, ''), '') AS imagem_oficial
FROM estoque_itens e
JOIN cartas_catalogo c ON c.id = e.carta_id
LEFT JOIN franquias f ON f.id = c.franquia_id
ORDER BY e.id DESC
"""
df = query_df(sql)

if df.empty:
    st.info("Seu estoque ainda está vazio. Use **Adicionar Carta** para cadastrar suas primeiras cartas.")
    st.stop()

# KPIs
tot_itens = len(df)
com_foto_real = int((df["foto_real"] != "").sum())
sem_foto_real = tot_itens - com_foto_real

c1, c2, c3 = st.columns(3)
with c1:
    kpi_card("Itens no Estoque", f"{tot_itens}", "Unidades físicas", "blue")
with c2:
    kpi_card("Com Foto Real", f"{com_foto_real}", "Fotos personalizadas", "green")
with c3:
    kpi_card("Sem Foto Real", f"{sem_foto_real}", "Usando arte oficial", "orange")

# Filtros
f1, f2, f3 = st.columns([2.2, 1.2, 1.2])
with f1:
    busca = st.text_input("Buscar por nome, código ou ID", placeholder="Ex.: Dark Magician, #12, Pasta 1...")
with f2:
    status_op = ["Todos", "Colecao", "Em Deck", "Para Troca", "A Venda", "Vendido"]
    sel_status = st.selectbox("Status", status_op)
with f3:
    filtro_foto = st.selectbox("Filtro de Foto", ["Todos", "Sem Foto Real", "Com Foto Real"])

filt = df.copy()
if busca.strip():
    t = busca.strip()
    m = (
        filt["nome"].str.contains(t, case=False, na=False)
        | filt["codigo_set"].str.contains(t, case=False, na=False)
        | filt["localizacao"].str.contains(t, case=False, na=False)
        | filt["id"].astype(str).str.contains(t.replace("#", ""), na=False)
    )
    filt = filt[m]
if sel_status != "Todos":
    filt = filt[filt["status"] == sel_status]
if filtro_foto == "Sem Foto Real":
    filt = filt[filt["foto_real"] == ""]
elif filtro_foto == "Com Foto Real":
    filt = filt[filt["foto_real"] != ""]

if filt.empty:
    st.warning("Nenhum item encontrado com os filtros atuais.")
    st.stop()

# Seletor do item para gerenciar foto e dados
opcoes = {
    f"#{int(r['id'])} — {r['nome']} ({r['codigo_set'] or 'S/N'}) | {r['condicao']} | {r['status']}": r
    for _, r in filt.iterrows()
}
st.markdown("---")
sel_lbl = st.selectbox("Selecione o item para editar ou atualizar a foto:", list(opcoes.keys()))
item = opcoes[sel_lbl]
item_id = int(item["id"])

col_img, col_form = st.columns([1, 2], gap="large")

with col_img:
    st.markdown('<div class="ghost-card" style="text-align:center;">', unsafe_allow_html=True)
    foto_atual = item["foto_real"]
    img_of = item["imagem_oficial"]
    if foto_atual and (foto_atual.startswith("http") or os.path.exists(foto_atual)):
        st.image(foto_atual, width="stretch", caption="📸 Foto Real atual")
    elif img_of:
        st.image(img_of, width="stretch", caption="🎨 Arte Oficial (sem foto real)")
    else:
        st.caption("Sem imagem disponível")
    st.markdown("</div>", unsafe_allow_html=True)

with col_form:
    with st.form(f"form_est_foto_{item_id}"):
        st.markdown(f"#### ✏️ Editar Item #{item_id} — {item['nome']}")
        ec1, ec2, ec3 = st.columns(3)
        conds = ["NM", "LP", "MP", "HP", "D"]
        idx_c = conds.index(item["condicao"]) if item["condicao"] in conds else 0
        nova_cond = ec1.selectbox("Condição", conds, index=idx_c)
        novo_idioma = ec2.text_input("Idioma", value=item["idioma"])
        status_lista = ["Colecao", "Em Deck", "Para Troca", "A Venda", "Vendido"]
        idx_s = status_lista.index(item["status"]) if item["status"] in status_lista else 0
        novo_status = ec3.selectbox("Status", status_lista, index=idx_s)

        ec4, ec5 = st.columns(2)
        op_loc = lista_locais.copy()
        if item["localizacao"] and item["localizacao"] not in op_loc:
            op_loc.append(item["localizacao"])
        idx_l = op_loc.index(item["localizacao"]) if item["localizacao"] in op_loc else 0
        novo_local = ec4.selectbox("Local Alocado", op_loc, index=idx_l)
        novo_valor = ec5.number_input("Custo (R$)", min_value=0.0, value=float(item["valor_compra"] or 0.0), format="%.2f")

        st.markdown("##### 📸 Foto Real da Carta")
        nova_url = st.text_input("Link (URL) da foto real (opcional)", value=foto_atual if foto_atual.startswith("http") else "")
        arquivo_foto = st.file_uploader("Ou envie uma foto do computador/celular", type=["png", "jpg", "jpeg", "webp"])

        b1, b2, b3 = st.columns([1.5, 1, 1])
        salvar = b1.form_submit_button("💾 Salvar Alterações", type="primary", width="stretch")
        limpar_foto = b2.form_submit_button("🧹 Remover Foto Real", width="stretch")
        excluir = b3.form_submit_button("🗑️ Excluir Item", width="stretch")

        if salvar:
            caminho_foto = foto_atual
            if arquivo_foto is not None:
                ext = os.path.splitext(arquivo_foto.name)[1].lower() or ".jpg"
                caminho_foto = os.path.join(PASTA_FOTOS, f"item_{item_id}{ext}")
                with open(caminho_foto, "wb") as f:
                    f.write(arquivo_foto.getbuffer())
            elif nova_url.strip():
                caminho_foto = nova_url.strip()

            execute(
                """
                UPDATE estoque_itens
                SET condicao=%s, idioma=%s, status=%s, localizacao=%s, valor_compra=%s, foto_real=%s
                WHERE id=%s
                """,
                (nova_cond, novo_idioma.strip(), novo_status, novo_local, float(novo_valor), caminho_foto, item_id),
            )
            st.success(f"Item #{item_id} atualizado com sucesso!")
            st.rerun()

        if limpar_foto:
            execute("UPDATE estoque_itens SET foto_real = NULL WHERE id = %s", (item_id,))
            st.success("Foto real removida! O item voltará a exibir a arte oficial.")
            st.rerun()

        if excluir:
            execute("DELETE FROM estoque_itens WHERE id = %s", (item_id,))
            st.success(f"Item #{item_id} excluído do estoque!")
            st.rerun()
