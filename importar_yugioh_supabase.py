import requests
import psycopg2
from psycopg2.extras import execute_values

# 1. Dados de conexão do seu Supabase (Transaction Pooler)
DB_CONFIG = {
    "host": "aws-2-us-east-1.pooler.supabase.com",
    "port": 6543,
    "database": "postgres",
    "user": "postgres.wywyniujkwvlvrlttbsz",
    "password": "SUA_SENHA_DO_SUPABASE_AQUI",
}

print("1/4 Baixando todas as cartas de Yu-Gi-Oh! da API YGOPRODeck...")
resp = requests.get("https://db.ygoprodeck.com/api/v7/cardinfo.php", timeout=60)
resp.raise_for_status()
todas_cartas = resp.json().get("data", [])
print(f"    -> {len(todas_cartas)} cartas encontradas!")

print("2/4 Conectando ao Supabase...")
conn = psycopg2.connect(**DB_CONFIG)
cur = conn.cursor()

# Garante que a franquia "Yu-Gi-Oh!" existe e pega o ID dela
cur.execute("""
    INSERT INTO franquias (nome)
    VALUES ('Yu-Gi-Oh!')
    ON CONFLICT DO NOTHING;
""")
conn.commit()
cur.execute("SELECT id FROM franquias WHERE nome = 'Yu-Gi-Oh!' LIMIT 1;")
franquia_id = cur.fetchone()[0]

print("3/4 Preparando os dados para inserção em lote...")
registros = []
for c in todas_cartas:
    nome = c.get("name", "")[:250]
    codigo = str(c.get("id", ""))  # Passcode oficial da carta (único)
    sets = c.get("card_sets", [])
    if sets:
        set_code = sets[0].get("set_code", codigo)
    else:
        set_code = codigo
    imgs = c.get("card_images", [])
    imagem_url = imgs[0].get("image_url", "") if imgs else ""
    registros.append((nome, franquia_id, set_code, imagem_url))

print("4/4 Gravando no Supabase (isso leva cerca de 10 a 20 segundos)...")
# Ajuste os nomes das colunas abaixo se a sua tabela cartas_catalogo usar nomes diferentes
execute_values(
    cur,
    """
    INSERT INTO cartas_catalogo (nome, franquia_id, codigo_carta, imagem_url)
    VALUES %s
    ON CONFLICT DO NOTHING;
    """,
    registros,
    page_size=500,
)
conn.commit()
cur.close()
conn.close()

print("Concluído! Todas as cartas de Yu-Gi-Oh! já estão no seu banco.")
