import os
import sqlite3
from flask import Flask, request, jsonify, session
from auth import registrar_utilizador, verificar_login, bcrypt
from flask import render_template
from news_api import get_news
from utils.ai_features import gerar_resumo
from flask import redirect, url_for
from news_api import search_news # Certifique-se de importar a nova função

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


@app.route('/login-page')
def login_page():
    return render_template('login.html')

@app.route('/registo-page')
def registo_page():
    return render_template('registo.html')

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


@app.route('/api/search')
def api_search():
    query = request.args.get('q')
    if not query:
        return jsonify([])
    noticias = search_news(query)
    return jsonify(noticias)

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


@app.route('/api/favoritar', methods=['POST'])
def favoritar():
    if 'user_id' not in session:
        return jsonify({"erro": "Precisa estar logado para favoritar"}), 401
    
    data = request.json
    user_id = session['user_id']
    
    conn = sqlite3.connect('database/projeto.db')
    try:
        conn.execute(
            'INSERT INTO favoritos (usuario_id, titulo, url, url_imagem) VALUES (?, ?, ?, ?)',
            (user_id, data['titulo'], data['url'], data['imagem'])
        )
        conn.commit()
        return jsonify({"mensagem": "Adicionado aos favoritos!"}), 201
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
    finally:
        conn.close()


@app.route('/api/resumir', methods=['POST'])
def resumir():
    data = request.json
    texto_original = data.get('texto', '')
    resumo = gerar_resumo(texto_original)
    return jsonify({"resumo": resumo})



@app.route('/favoritos')
def pagina_favoritos():
    if 'user_id' not in session:
        return redirect('/login-page')
    return render_template('favoritos.html')

@app.route('/perfil')
def pagina_perfil():
    if 'user_id' not in session:
        return redirect('/login-page')
    return render_template('perfil.html')

@app.route('/api/meus-favoritos')
def api_meus_favoritos():
    if 'user_id' not in session:
        return jsonify([]), 401
    
    user_id = session['user_id']
    conn = sqlite3.connect('database/projeto.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Busca os favoritos do utilizador logado
    favoritos = cursor.execute(
        'SELECT id, titulo, url, url_imagem FROM favoritos WHERE usuario_id = ?', 
        (user_id,)
    ).fetchall()
    
    conn.close()
    
    # Converte para lista de dicionários para enviar como JSON
    lista_favs = [dict(f) for f in favoritos]
    return jsonify(lista_favs)

@app.route('/api/meu-perfil')
def api_meu_perfil():
    if 'user_id' not in session:
        return jsonify({"erro": "Sem sessao ativa"}), 401

    conn = sqlite3.connect('database/projeto.db')
    conn.row_factory = sqlite3.Row
    user = conn.execute(
        'SELECT id, nome_completo, email FROM usuarios WHERE id = ?',
        (session['user_id'],)
    ).fetchone()
    total_favoritos = conn.execute(
        'SELECT COUNT(*) AS total FROM favoritos WHERE usuario_id = ?',
        (session['user_id'],)
    ).fetchone()
    conn.close()

    if not user:
        return jsonify({"erro": "Utilizador nao encontrado"}), 404

    return jsonify({
        "id": user["id"],
        "nome": user["nome_completo"],
        "email": user["email"],
        "total_favoritos": total_favoritos["total"] if total_favoritos else 0
    })
# --- INICIALIZAÇÃO DO SERVIDOR ---

if __name__ == "__main__":
    # Inicializa o banco de dados antes de rodar o servidor
    init_db()
    # Roda o app em modo debug para facilitar o desenvolvimento
    app.run(debug=True, port=8000)