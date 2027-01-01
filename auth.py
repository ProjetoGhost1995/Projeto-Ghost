import streamlit as st


def _obter_senha_configurada() -> str:
    """Procura a senha nos Secrets nos formatos mais comuns."""
    # 1. Formato [auth] -> senha = "..."
    if "auth" in st.secrets:
        bloco = st.secrets["auth"]
        if isinstance(bloco, dict) or hasattr(bloco, "get"):
            for chave in ("senha", "password", "APP_PASSWORD"):
                val = bloco.get(chave)
                if val:
                    return str(val).strip()

    # 2. Formato direto na raiz dos Secrets
    for chave in ("senha", "SENHA", "password", "PASSWORD", "APP_PASSWORD", "app_password"):
        if chave in st.secrets and st.secrets[chave]:
            return str(st.secrets[chave]).strip()

    return ""


def exigir_login():
    """Bloqueia o acesso às páginas até que o utilizador digite a senha configurada em Secrets."""
    if st.session_state.get("autenticado", False):
        return True

    st.markdown(
        """
        <div style="max-width:420px;margin:80px auto 20px auto;text-align:center;">
            <h2>🔒 Ghost ERP</h2>
            <p style="color:#94A3B8;">Digite a sua senha para aceder ao sistema.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        with st.form("form_login_ghost"):
            senha_digitada = st.text_input(
                "Senha de acesso",
                type="password",
                placeholder="••••••••",
            )
            entrar = st.form_submit_button("Entrar", type="primary", width="stretch")

            if entrar:
                senha_correta = _obter_senha_configurada()
                if not senha_correta:
                    st.error(
                        "Nenhuma senha encontrada nos Secrets do Streamlit Cloud. "
                        "Adicione a seção [auth] com senha = \"sua_senha\" em Settings → Secrets."
                    )
                elif senha_digitada.strip() == senha_correta:
                    st.session_state["autenticado"] = True
                    st.rerun()
                else:
                    st.error("Senha incorreta.")
    st.stop()
