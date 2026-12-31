import requests
import streamlit as st

@st.cache_data(ttl=3600, show_spinner=False)
def buscar_yugioh(nome: str):
    try:
        r = requests.get(
            "https://db.ygoprodeck.com/api/v7/cardinfo.php",
            params={"fname": nome},
            timeout=8,
        )
        if r.status_code != 200:
            return []
        dados = r.json().get("data", [])[:12]
        resultados = []
        for c in dados:
            sets = c.get("card_sets", [])
            primeiro_set = sets[0] if sets else {}
            imgs = c.get("card_images", [])
            precos = c.get("card_prices", [{}])[0]
            resultados.append({
                "nome": c.get("name", ""),
                "card_game": "Yu-Gi-Oh!",
                "colecao": primeiro_set.get("set_name", ""),
                "codigo": primeiro_set.get("set_code", str(c.get("id", ""))),
                "raridade": primeiro_set.get("set_rarity", "Common"),
                "imagem": imgs[0].get("image_url", "") if imgs else "",
                "preco_usd": float(precos.get("tcgplayer_price") or 0),
            })
        return resultados
    except Exception:
        return []

@st.cache_data(ttl=3600, show_spinner=False)
def buscar_pokemon(nome: str):
    try:
        r = requests.get(
            "https://api.pokemontcg.io/v2/cards",
            params={"q": f'name:"*{nome}*"', "pageSize": 12},
            timeout=8,
        )
        if r.status_code != 200:
            return []
        dados = r.json().get("data", [])
        resultados = []
        for c in dados:
            s = c.get("set", {})
            imgs = c.get("images", {})
            resultados.append({
                "nome": c.get("name", ""),
                "card_game": "Pokémon TCG",
                "colecao": s.get("name", ""),
                "codigo": c.get("number", ""),
                "raridade": c.get("rarity", "Common"),
                "imagem": imgs.get("large") or imgs.get("small", ""),
                "preco_usd": 0.0,
            })
        return resultados
    except Exception:
        return []

@st.cache_data(ttl=3600, show_spinner=False)
def buscar_magic(nome: str):
    try:
        r = requests.get(
            "https://api.scryfall.com/cards/search",
            params={"q": nome},
            timeout=8,
        )
        if r.status_code != 200:
            return []
        dados = r.json().get("data", [])[:12]
        resultados = []
        for c in dados:
            imgs = c.get("image_uris", {})
            if not imgs and c.get("card_faces"):
                imgs = c["card_faces"][0].get("image_uris", {})
            preco = float((c.get("prices", {}) or {}).get("usd") or 0)
            resultados.append({
                "nome": c.get("name", ""),
                "card_game": "Magic: The Gathering",
                "colecao": c.get("set_name", ""),
                "codigo": f"{c.get('set', '').upper()}-{c.get('collector_number', '')}",
                "raridade": c.get("rarity", "common").capitalize(),
                "imagem": imgs.get("normal", ""),
                "preco_usd": preco,
            })
        return resultados
    except Exception:
        return []

def buscar_carta(card_game: str, termo: str):
    if not termo or len(termo.strip()) < 2:
        return []
    if card_game == "Yu-Gi-Oh!":
        return buscar_yugioh(termo.strip())
    if card_game == "Pokémon TCG":
        return buscar_pokemon(termo.strip())
    if card_game == "Magic: The Gathering":
        return buscar_magic(termo.strip())
    return []
