import streamlit as st
import requests
import psycopg2
from psycopg2.extras import execute_values
from ui_theme import aplicar_tema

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
st.markdown("#### 🔄 Catálogo Yu-Gi-Oh! (YGOPRODeck)")
st.write(
    "Baixa e atualiza todas as cartas oficiais de Yu-Gi-Oh! (TCG e OCG) direto da API pública **YGOPRODeck** "
    "para a sua tabela `cartas_catalogo` no Supabase. Cartas que já existem são ignoradas sem duplicar "
    "e sem afetar o seu estoque."
)

if st.button("Atualizar Catálogo Yu-Gi-Oh!", type="primary"):
    try:
        with st.spinner("1/3 Baixando catálogo completo da API YGOPRODeck..."):
            resp = requests.get("https://db.ygoprodeck.com/api/v7/cardinfo.php", timeout=60)
            resp.raise_for_status()
            todas_cartas = resp.json().get("data", [])

        with st.spinner(f"2/3 Preparando {len(todas_cartas)} cartas..."):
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

            registros = []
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

                registros.append((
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
                ))

        with st.spinner("3/3 Gravando no Supabase (pode levar 15 a 30 segundos)..."):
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
                    descricao
                )
                VALUES %s
                ON CONFLICT DO NOTHING;
                """,
                registros,
                page_size=500,
            )
            inseridas = cur.rowcount
            conn.commit()
            cur.close()
            conn.close()

        st.success(
            f"Concluído! **{len(todas_cartas)}** cartas verificadas na API "
            f"(**{max(inseridas, 0)}** novas adicionadas ao catálogo)."
        )
    except Exception as e:
        st.error(f"Erro ao atualizar catálogo: {e}")

st.markdown("</div>", unsafe_allow_html=True)

# Resumo rápido do banco
st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
st.markdown("#### 🗄️ Status do Banco de Dados")
try:
    conn = conectar_supabase()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM cartas_catalogo;")
    total_cat = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM estoque_itens;")
    total_est = cur.fetchone()[0]
    cur.close()
    conn.close()

    c1, c2 = st.columns(2)
    c1.metric("Cartas no Catálogo", f"{total_cat:,}".replace(",", "."))
    c2.metric("Itens no Seu Estoque", f"{total_est:,}".replace(",", "."))
except Exception as e:
    st.warning(f"Não foi possível consultar o status agora: {e}")
st.markdown("</div>", unsafe_allow_html=True)
