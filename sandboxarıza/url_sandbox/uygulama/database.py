import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "url_sandbox.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT,
        scan_mode TEXT,
        static_risk INTEGER,
        ai_risk INTEGER,
        ai_level TEXT,
        created_at TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sandbox_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        analysis_id INTEGER,
        http_status INTEGER,
        redirect_count INTEGER,
        content_type TEXT,
        content_hash TEXT,
        error TEXT,
        FOREIGN KEY (analysis_id) REFERENCES analyses(id)
    )
    """)

    conn.commit()
    conn.close()


def insert_analysis(url, scan_mode, static_risk, ai_risk, ai_level):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO analyses (url, scan_mode, static_risk, ai_risk, ai_level, created_at)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        url,
        scan_mode,
        static_risk,
        ai_risk,
        ai_level,
        datetime.now().isoformat()
    ))

    analysis_id = cur.lastrowid
    conn.commit()
    conn.close()
    return analysis_id


def insert_sandbox_result(
    analysis_id,
    http_status,
    redirect_count,
    content_type,
    content_hash,
    error
):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO sandbox_results
    (analysis_id, http_status, redirect_count, content_type, content_hash, error)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        analysis_id,
        http_status,
        redirect_count,
        content_type,
        content_hash,
        error
    ))

    conn.commit()
    conn.close()


# 🔥 YENİ EKLENEN KISIM – ANALİZ GEÇMİŞİ OKUMA
def get_analysis_history(limit=20):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT id, url, scan_mode, static_risk, ai_risk, ai_level, created_at
    FROM analyses
    ORDER BY created_at DESC
    LIMIT ?
    """, (limit,))

    rows = cur.fetchall()
    conn.close()
    return rows
def get_analysis_history(limit=20):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT id, url, scan_mode, static_risk, ai_risk, ai_level, created_at
    FROM analyses
    ORDER BY created_at DESC
    LIMIT ?
    """, (limit,))

    rows = cur.fetchall()
    conn.close()
    return rows
