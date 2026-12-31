import math
import pandas as pd
import streamlit as st
from ui_theme import aplicar_tema, kpi_card

aplicar_tema(
    "Calculadora de Probabilidade",
    "Calcule a chance exata (hipergeométrica) de comprar suas cartas-chave na mão inicial.",
)


def prob_exata(N: int, K: int, n: int, k: int) -> float:
    """Probabilidade hipergeométrica P(X = k)."""
    if k < 0 or k > min(K, n) or (n - k) > (N - K):
        return 0.0
    return (math.comb(K, k) * math.comb(N - K, n - k)) / math.comb(N, n)


# Entradas
st.markdown('<div class="ghost-card">', unsafe_allow_html=True)
st.markdown("#### ⚙️ Parâmetros do Deck")

c1, c2, c3, c4 = st.columns(4)
with c1:
    N = st.number_input("Tamanho do Deck (N)", min_value=1, max_value=200, value=40, step=1)
with c2:
    K = st.number_input("Cópias no Deck (K)", min_value=0, max_value=int(N), value=3, step=1)
with c3:
    n = st.number_input("Cartas na Mão (n)", min_value=1, max_value=int(N), value=5, step=1)
with c4:
    k_alvo = st.number_input("Cópias Desejadas (k)", min_value=0, max_value=min(int(K), int(n)), value=1, step=1)

st.markdown("</div>", unsafe_allow_html=True)

# Cálculos
p_exato = prob_exata(int(N), int(K), int(n), int(k_alvo))
p_pelo_menos = sum(prob_exata(int(N), int(K), int(n), x) for x in range(int(k_alvo), min(int(K), int(n)) + 1))
p_nenhuma = prob_exata(int(N), int(K), int(n), 0)
p_max = prob_exata(int(N), int(K), int(n), min(int(K), int(n)))

# KPIs
k1, k2, k3, k4 = st.columns(4)
with k1:
    kpi_card(f"Pelo menos {k_alvo}x", f"{p_pelo_menos * 100:.2f}%", "Chance de sucesso", "green")
with k2:
    kpi_card(f"Exatamente {k_alvo}x", f"{p_exato * 100:.2f}%", "Ocorrência exata", "blue")
with k3:
    kpi_card("Brick (0 cópias)", f"{p_nenhuma * 100:.2f}%", "Não comprar nenhuma", "orange")
with k4:
    kpi_card("Máximo possível", f"{p_max * 100:.2f}%", f"Comprar {min(int(K), int(n))}x", "blue")

st.markdown("---")

# Distribuição completa
max_k = min(int(K), int(n))
linhas = []
for x in range(0, max_k + 1):
    px = prob_exata(int(N), int(K), int(n), x)
    linhas.append({
        "Cópias na Mão": f"{x}x",
        "Probabilidade (%)": round(px * 100, 2),
        "Acumulada >= x (%)": round(
            sum(prob_exata(int(N), int(K), int(n), j) for j in range(x, max_k + 1)) * 100, 2
        ),
    })

df_dist = pd.DataFrame(linhas)

g_col, t_col = st.columns([1.4, 1], gap="large")
with g_col:
    st.markdown("#### 📊 Distribuição de Probabilidades (%)")
    st.bar_chart(df_dist.set_index("Cópias na Mão")[["Probabilidade (%)"]], height=260)

with t_col:
    st.markdown("#### 📋 Tabela Detalhada")
    st.dataframe(df_dist, width="stretch", hide_index=True)

# Dica rápida de consistência
st.markdown("---")
st.markdown("#### 💡 Atalhos Comuns (Yu-Gi-Oh! — Deck de 40 cartas, mão de 5)")
a1, a2, a3 = st.columns(3)
with a1:
    p1 = sum(prob_exata(40, 3, 5, x) for x in range(1, 4)) * 100
    kpi_card("3 cópias (1x+)", f"{p1:.2f}%", "Ex: Ash Blossom / Starter", "green")
with a2:
    p2 = sum(prob_exata(40, 6, 5, x) for x in range(1, 6)) * 100
    kpi_card("6 cópias (1x+)", f"{p2:.2f}%", "Combo 2 starters iguais", "blue")
with a3:
    p3 = sum(prob_exata(40, 9, 5, x) for x in range(1, 6)) * 100
    kpi_card("9 cópias (1x+)", f"{p3:.2f}%", "Base de hand traps", "orange")
