import sqlite3
import os
from flask import Flask, request, jsonify
DB_NAME = os.path.join(os.environ["USERPROFILE"], "Documents", "MyDay", "myday.db")
os.makedirs(os.path.dirname(DB_NAME), exist_ok=True)
# Inicializa o banco e garante que as tabelas e colunas existem
def init_data():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Tabela de usuários
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Tabela de diários
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS diarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            texto TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

    # Adiciona coluna usar_ia se ainda não existir
    adicionar_coluna_usar_ia()

# Adiciona a coluna usar_ia à tabela users
def adicionar_coluna_usar_ia():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN usar_ia INTEGER DEFAULT 1")
        conn.commit()
    except sqlite3.OperationalError as e:
        if "duplicate column name" not in str(e):
            print("Erro ao adicionar coluna usar_ia:", e)
    conn.close()

# Busca usuário pelo nome, email e senha
def find_user(name, email, password):
    name = name.strip().lower()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name=? AND email=? AND password=?", (name, email, password))
    user = cursor.fetchone()
    conn.close()
    return user

# Registra novo usuário
def register_user(name, email, password):
    name = name.strip().lower()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, password))
    conn.commit()
    conn.close()

# Salva texto do diário
def salvar_diario(username, texto):
    username = username.strip().lower()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO diarios (username, texto) VALUES (?, ?)", (username, texto))
    conn.commit()
    conn.close()

# Lista textos do diário
def listar_diarios(username):
    username = username.strip().lower()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT texto FROM diarios WHERE username=?", (username,))
    resultados = cursor.fetchall()
    conn.close()
    return [r[0] for r in resultados]

# Deleta usuário e seus dados
def deletar_usuario(nome):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM diarios WHERE username = ?", (nome,))
        cursor.execute("DELETE FROM users WHERE name = ?", (nome,))
        conn.commit()
        sucesso = cursor.rowcount > 0
        conn.close()
        return sucesso
    except Exception as e:
        print("Erro ao deletar usuário:", e)
        return False

# Salva configuração de IA
def salvar_config_ia(nome, usar_ia):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET usar_ia = ? WHERE name = ?", (int(usar_ia), nome))
    conn.commit()
    conn.close()

# Lê configuração de IA
def ler_config_ia(nome):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT usar_ia FROM users WHERE name = ?", (nome,))
    resultado = cursor.fetchone()
    conn.close()
    return bool(resultado[0]) if resultado else True  # padrão: True