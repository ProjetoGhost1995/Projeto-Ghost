import os
import time
import streamlit as st
from database import query_df, execute
from ui_theme import aplicar_tema

aplicar_tema("Estoque & Fotos", "Movimentação de Estoque")

st.markdown("<h1 style='margin:0 0 4px 0;font-size:1.9rem;letter-spacing:-0.03em;'>Estoque & Fotos</h1>", unsafe_allow_html=True)
st.markdown("<p style='margin:0 0 20px 0;color:#94a3b8;font-size:0.95rem;'>Registre entradas, saídas e vincule fotos reais das suas cartas direto pelo PC ou celular.</p>", unsafe_allow_html=True)

FOTOS_DIR = r"C:\Ghost\fotos_reais"
os.makedirs(FOTOS_DIR, exist_ok=True)

cartas = query_df("SELECT id, nome, codigo_set FROM cartas_catalogo ORDER BY nome")
locais_df = query_df("SELECT nome FROM locais ORDER BY nome")
lista_locais = locais_df["nome"].tolist() if not locais_df.empty else ["Pasta Principal"]

if cartas.empty:
    st.info("Cadastre pelo menos uma carta no menu **Catálogo** primeiro.")
else:
    opcoes = {f"{r['nome']} ({r['codigo_set'] or 'S/N'}) [#{r['id']}]": r["id"] for _, r in cartas.iterrows()}
    aba_ent, aba_sai = st.tabs(["Entrada (Compra / Troca)", "Saída (Venda / Troca)"])

    with aba_ent:
        modo_foto = st.radio(
            "Origem da foto:",
            ["Galeria / Arquivo (no celular também abre a Câmera)", "Câmera ao vivo"],
            horizontal=True,
        )
        with st.container(border=True):
            with st.form("form_entrada", clear_on_submit=True):
                escolha = st.selectbox("Carta", list(opcoes.keys()))
                c1, c2, c3 = st.columns(3)
                condicao = c1.selectbox("Condição", ["NM", "LP", "MP", "HP", "D"])
                idioma = c2.text_input("Idioma", value="PT")
                status = c3.selectbox("Status", ["Colecao", "Em Deck", "Para Troca", "A Venda"])
                c4, c5, c6 = st.columns(3)
                localizacao = c4.selectbox("Local Alocado", lista_locais)
                valor = c5.number_input("Valor Pago (R$)", min_value=0.0, format="%.2f")
                tipo_mov = c6.selectbox("Tipo de Entrada", ["COMPRA", "TROCA_ENTRADA", "AJUSTE"])
                contraparte = st.text_input("Loja / Pessoa")

                if modo_foto == "Câmera ao vivo":
                    foto = st.camera_input("Aponte para a carta e tire a foto")
                else:
                    foto = st.file_uploader("Foto real da carta (opcional)", type=["jpg", "jpeg", "png"])

                if st.form_submit_button("Registrar Entrada"):
                    carta_id = opcoes[escolha]
                    foto_path = None
                    if foto:
                        nome_arq = f"carta_{carta_id}_{int(time.time())}.jpg"
                        foto_path = os.path.join(FOTOS_DIR, nome_arq)
                        with open(foto_path, "wb") as f:
                            f.write(foto.getbuffer())
                    item_id = execute(
                        """INSERT INTO estoque_itens (carta_id, condicao, idioma, localizacao, status, valor_compra, foto_real)
                           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                        (carta_id, condicao, idioma, localizacao, status, valor, foto_path)
                    )
                    execute(
                        """INSERT INTO movimentacoes (estoque_item_id, carta_id, tipo, quantidade, valor_unitario, valor_total, contraparte)
                           VALUES (%s,%s,%s,1,%s,%s,%s)""",
                        (item_id, carta_id, tipo_mov, valor, valor, contraparte)
                    )
                    st.success("Entrada e foto registradas com sucesso!")

    with aba_sai:
        itens_disp = query_df("""
            SELECT e.id, c.id AS carta_id, c.nome, c.codigo_set, e.condicao, e.idioma, e.localizacao
            FROM estoque_itens e JOIN cartas_catalogo c ON c.id = e.carta_id
            WHERE e.status != 'Vendido'
            ORDER BY c.nome
        """)
        if itens_disp.empty:
            st.info("Nenhum item disponível no estoque.")
        else:
            map_disp = {f"[#{r['id']}] {r['nome']} ({r['codigo_set'] or 'S/N'}) · {r['condicao']}/{r['idioma']} · {r['localizacao'] or ''}": (r["id"], r["carta_id"]) for _, r in itens_disp.iterrows()}
            with st.container(border=True):
                with st.form("form_saida", clear_on_submit=True):
                    item_sel = st.selectbox("Qual cópia está saindo?", list(map_disp.keys()))
                    c1, c2 = st.columns(2)
                    tipo_sai = c1.selectbox("Motivo", ["VENDA", "TROCA_SAIDA", "AJUSTE"])
                    valor_sai = c2.number_input("Valor da Venda (R$)", min_value=0.0, format="%.2f")
                    pessoa = st.text_input("Comprador / Pessoa da Troca")
                    if st.form_submit_button("Registrar Saída"):
                        item_id, carta_id = map_disp[item_sel]
                        execute("UPDATE estoque_itens SET status='Vendido' WHERE id=%s", (item_id,))
                        execute(
                            """INSERT INTO movimentacoes (estoque_item_id, carta_id, tipo, quantidade, valor_unitario, valor_total, contraparte)
                               VALUES (%s,%s,%s,1,%s,%s,%s)""",
                            (item_id, carta_id, tipo_sai, valor_sai, valor_sai, pessoa)
                        )
                        st.success("Saída registrada com sucesso!")
