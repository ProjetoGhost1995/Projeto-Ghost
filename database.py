import psycopg2
from psycopg2.extras import RealDictCursor
import pandas as pd
import streamlit as st


def get_connection():
    cfg = st.secrets["postgres"]
    return psycopg2.connect(
        host=cfg["host"],
        port=int(cfg.get("port", 6543)),
        dbname=cfg.get("database", "postgres"),
        user=cfg["user"],
        password=cfg["password"],
        sslmode="require",
    )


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
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            conn.commit()
            try:
                return cur.fetchone()[0]
            except Exception:
                return None
    finally:
        conn.close()