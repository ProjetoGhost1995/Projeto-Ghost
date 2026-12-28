import math
import streamlit as st
from ui_theme import aplicar_tema

aplicar_tema("Calculadora", "Probabilidade Hipergeométrica")

st.markdown("<h1 style='margin:0 0 4px 0;font-size:1.9rem;letter-spacing:-0.03em;'>Calculadora de Probabilidade</h1>", unsafe_allow_html=True)
st.markdown("<p style='margin:0 0 20px 0;color:#94a3b8;font-size:0.95rem;'>Distribuição hipergeométrica exata para testar consistência de starters, hand traps e bricks.</p>", unsafe_allow_html=True)

def hypergeom(N, K, n, k):
    if k < 0 or k > K or n - k < 0 or n - k > N - K:
        return 0.0
    return (math.comb(K, k) * math.comb(N - K, n - k)) / math.comb(N, n)

with st.container(border=True):
    c1, c2 = st.columns(2)
    N = c1.number_input("Tamanho do Deck (População N)", min_value=1, value=40)
    n = c2.number_input("Tamanho da Mão / Compras (Amostra n)", min_value=1, value=5)
    c3, c4 = st.columns(2)
    K = c3.number_input("Cópias no Deck (Sucessos K)", min_value=0, value=3)
    k = c4.number_input("Quantas quer abrir na mão (Alvo k)", min_value=0, value=1)

if K > N or n > N:
    st.error("O número de cópias ou da mão não pode ser maior que o tamanho do deck.")
else:
    exato = hypergeom(N, K, n, k)
    pelo_menos = sum(hypergeom(N, K, n, i) for i in range(k, min(K, n) + 1))
    menos_que = sum(hypergeom(N, K, n, i) for i in range(0, k))
    zero = hypergeom(N, K, n, 0)

    st.markdown("---")
    r1, r2, r3, r4 = st.columns(4)
    r1.metric(f"Pelo menos {k}", f"{pelo_menos*100:.2f}%")
    r2.metric(f"Exatamente {k}", f"{exato*100:.2f}%")
    r3.metric(f"Menos que {k}", f"{menos_que*100:.2f}%")
    r4.metric("Zero cópias (0)", f"{zero*100:.2f}%")

    st.caption(f"Chance de sucesso (abrir pelo menos {k} cópia(s)): {pelo_menos*100:.2f}%")
    st.progress(min(max(pelo_menos, 0.0), 1.0))
