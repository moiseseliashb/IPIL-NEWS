import sqlite3
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

def get_db_connection():
    conn = sqlite3.connect('database/projeto.db')
    conn.row_factory = sqlite3.Row
    return conn

def registrar_utilizador(nome, email, senha):
    """Cria um novo utilizador com senha criptografada."""
    senha_hash = bcrypt.generate_password_hash(senha).decode('utf-8')
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO usuarios (nome_completo, email, senha_hash) VALUES (?, ?, ?)',
            (nome, email, senha_hash)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False # Email já existe
    finally:
        conn.close()

def verificar_login(email, senha):
    """Verifica se as credenciais estão corretas."""
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM usuarios WHERE email = ?', (email,)).fetchone()
    conn.close()

    if user and bcrypt.check_password_hash(user['senha_hash'], senha):
        return user
    return None