import streamlit as st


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
                senha_correta = st.secrets.get("auth", {}).get("senha", "")
                if senha_correta and senha_digitada == senha_correta:
                    st.session_state["autenticado"] = True
                    st.rerun()
                else:
                    st.error("Senha incorreta.")
    st.stop()
