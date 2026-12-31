import streamlit as st
import requests
import psycopg2
from psycopg2.extras import execute_values
from ui_theme import aplicar_tema, kpi_card

aplicar_tema("Configurações", "Gerencie o banco de dados, catálogos e sincronizações do Ghost ERP.")


def conectar_supabase():
    cfg = st.secrets["postgres"]
    return psycopg2.connect(
        host=cfg["host"],
        port=cfg["port"],
        database=cfg["database"],
        user=cfg["user"],
        password=cfg["password"],
    )


st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
st.markdown("#### 🔄 Catálogo Yu-Gi-Oh! (YGOPRODeck + Artes Oficiais)")
st.write(
    "Baixa e atualiza todas as cartas oficiais de Yu-Gi-Oh! (TCG e OCG) direto da API pública **YGOPRODeck** "
    "para a sua tabela `cartas_catalogo` no Supabase, incluindo o link da **imagem oficial** de cada carta. "
    "Cartas que já existem **não são duplicadas** e seu estoque não é afetado."
)

if st.button("Atualizar Catálogo e Imagens", type="primary"):
    try:
        with st.spinner("1/4 Baixando catálogo completo da API YGOPRODeck..."):
            resp = requests.get("https://db.ygoprodeck.com/api/v7/cardinfo.php", timeout=60)
            resp.raise_for_status()
            todas_cartas = resp.json().get("data", [])

        with st.spinner(f"2/4 Preparando {len(todas_cartas)} cartas e links de imagem..."):
            conn = conectar_supabase()
            cur = conn.cursor()

            # Garante que a franquia Yu-Gi-Oh! existe
            cur.execute("""
                INSERT INTO franquias (nome)
                VALUES ('Yu-Gi-Oh!')
                ON CONFLICT DO NOTHING;
            """)
            conn.commit()
            cur.execute("SELECT id FROM franquias WHERE nome = 'Yu-Gi-Oh!' LIMIT 1;")
            franquia_id = cur.fetchone()[0]

            registros_insert = []
            registros_img = []
            for c in todas_cartas:
                nome = c.get("name", "")[:250]
                codigo_base = str(c.get("id", ""))
                sets = c.get("card_sets", [])
                codigo_set = sets[0].get("set_code", codigo_base) if sets else codigo_base
                raridade = sets[0].get("set_rarity", "") if sets else ""
                tipo = c.get("type", "")
                atributo = c.get("attribute", "") or ""
                nivel_custo = c.get("level") if c.get("level") is not None else c.get("linkval")
                ataque = c.get("atk")
                defesa = c.get("def")
                descricao = c.get("desc", "")
                imgs = c.get("card_images", [])
                imagem_url = imgs[0].get("image_url", "") if imgs else ""

                registros_insert.append((
                    franquia_id,
                    codigo_set,
                    nome,
                    raridade,
                    tipo,
                    atributo,
                    nivel_custo,
                    ataque,
                    defesa,
                    descricao,
                    imagem_url,
                ))
                if imagem_url:
                    registros_img.append((imagem_url, franquia_id, nome))

        with st.spinner("3/4 Inserindo cartas novas no Supabase..."):
            execute_values(
                cur,
                """
                INSERT INTO cartas_catalogo (
                    franquia_id,
                    codigo_set,
                    nome,
                    raridade,
                    tipo,
                    atributo,
                    nivel_custo,
                    ataque,
                    defesa,
                    descricao,
                    imagem_url
                )
                VALUES %s
                ON CONFLICT DO NOTHING;
                """,
                registros_insert,
                page_size=500,
            )
            inseridas = max(cur.rowcount, 0)
            conn.commit()

        with st.spinner("4/4 Atualizando imagens das cartas que já estavam no catálogo..."):
            execute_values(
                cur,
                """
                UPDATE cartas_catalogo AS c
                SET imagem_url = v.img
                FROM (VALUES %s) AS v(img, fid, nm)
                WHERE c.franquia_id = v.fid
                  AND c.nome = v.nm
                  AND (c.imagem_url IS NULL OR c.imagem_url = '');
                """,
                registros_img,
                page_size=500,
            )
            imgs_atualizadas = max(cur.rowcount, 0)
            conn.commit()
            cur.close()
            conn.close()

        st.cache_data.clear()
        st.success(
            f"Concluído! **{len(todas_cartas)}** cartas verificadas na API "
            f"(**{inseridas}** novas adicionadas e **{imgs_atualizadas}** imagens preenchidas)."
        )
    except Exception as e:
        st.error(f"Erro ao atualizar catálogo: {e}")

st.markdown("</div>", unsafe_allow_html=True)

# Resumo rápido do banco
st.markdown("#### 🗄️ Status do Banco de Dados")
try:
    conn = conectar_supabase()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM cartas_catalogo;")
    total_cat = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM cartas_catalogo WHERE imagem_url IS NOT NULL AND imagem_url != '';")
    total_com_img = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM estoque_itens;")
    total_est = cur.fetchone()[0]
    cur.close()
    conn.close()

    c1, c2, c3 = st.columns(3)
    with c1:
        kpi_card("Cartas no Catálogo", f"{total_cat:,}".replace(",", "."), "Modelos cadastrados", "blue")
    with c2:
        kpi_card("Com Arte Oficial", f"{total_com_img:,}".replace(",", "."), "Prontas para a Galeria", "green")
    with c3:
        kpi_card("Itens no Seu Estoque", f"{total_est:,}".replace(",", "."), "Unidades físicas", "orange")
except Exception as e:
    st.warning(f"Não foi possível consultar o status agora: {e}")
