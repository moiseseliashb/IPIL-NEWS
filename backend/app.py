import os
import sqlite3
from flask import Flask, request, jsonify, session
from auth import registrar_utilizador, verificar_login, bcrypt
from flask import render_template
from news_api import get_news

app = app = Flask(__name__, 
            template_folder='../frontend/templates', 
            static_folder='../frontend/static')
# Chave secreta para manter as sessões seguras
app.secret_key = os.urandom(24)
bcrypt.init_app(app)

# --- INICIALIZAÇÃO DA BASE DE DADOS ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/news')
def api_news():
    categoria = request.args.get('category')
    noticias = get_news(categoria)
    return jsonify(noticias)

def init_db():
    # Garante que a pasta database existe
    if not os.path.exists('database'):
        os.makedirs('database')
    
    conn = sqlite3.connect('database/projeto.db')
    try:
        with open('database/schema.sql', 'r') as f:
            conn.executescript(f.read())
        print("Base de dados inicializada com sucesso!")
    except Exception as e:
        print(f"Erro ao inicializar base de dados: {e}")
    finally:
        conn.close()

# --- ROTAS DE AUTENTICAÇÃO ---

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    if not data or not all(k in data for k in ('nome', 'email', 'senha')):
        return jsonify({"erro": "Dados incompletos"}), 400
        
    sucesso = registrar_utilizador(data['nome'], data['email'], data['senha'])
    if sucesso:
        return jsonify({"mensagem": "Utilizador criado com sucesso!"}), 201
    return jsonify({"erro": "Email já registado"}), 400

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    user = verificar_login(data['email'], data['senha'])
    if user:
        session['user_id'] = user['id']
        session['user_nome'] = user['nome_completo']
        return jsonify({"mensagem": f"Bem-vindo, {user['nome_completo']}!"}), 200
    return jsonify({"erro": "Credenciais inválidas"}), 401

@app.route('/logout')
def logout():
    session.clear()
    return jsonify({"mensagem": "Sessão terminada"}), 200

# --- INICIALIZAÇÃO DO SERVIDOR ---

if __name__ == "__main__":
    # Inicializa o banco de dados antes de rodar o servidor
    init_db()
    # Roda o app em modo debug para facilitar o desenvolvimento
    app.run(debug=True, port=8000)