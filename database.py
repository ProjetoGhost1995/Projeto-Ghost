import streamlit as st
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor


def get_connection():
    cfg = st.secrets["postgres"]
    return psycopg2.connect(
        host=cfg["host"],
        port=cfg["port"],
        database=cfg["database"],
        user=cfg["user"],
        password=cfg["password"],
    )


@st.cache_data(ttl=60, show_spinner=False)
def query_df(sql, params=None):
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params or ())
            rows = cur.fetchall()
            return pd.DataFrame(rows)
    finally:
        conn.close()


def execute(sql, params=None):
    """Use para INSERT, UPDATE ou DELETE. Já faz commit e limpa o cache."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            conn.commit()
    finally:
        conn.close()
    st.cache_data.clear()


# Atalho de compatibilidade caso alguma página chame execute_sql
execute_sql = execute


def limpar_cache():
    st.cache_data.clear()
