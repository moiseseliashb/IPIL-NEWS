import requests
import os
from dotenv import load_dotenv

# Carregar a chave do ficheiro .env
load_dotenv()
API_KEY = os.getenv("NEWS_API_KEY")


import requests
import os
from dotenv import load_dotenv

load_dotenv()
# O os.getenv vai procurar no teu ficheiro .env a chave NEWS_API_KEY
API_KEY = os.getenv("NEWS_API_KEY")

def get_news(category=None):
    # Endpoint de Top Headlines
    url = "https://newsapi.org/v2/top-headlines"
    
    # Parâmetros base: apenas o idioma em português para ser mais abrangente
    params = {
        "apiKey": API_KEY,
        "language": "pt",
        "pageSize": 12
    }
    
    if category:
        params["category"] = category

    try:
        response = requests.get(url, params=params)
        data = response.json()
        articles = data.get("articles", [])
        
        # Se ainda assim estiver vazio, fazemos uma busca geral (Everything) 
        # sobre um tema neutro para não deixar a tela vazia
        if not articles:
            print("Lista vazia em Headlines. Tentando busca global por notícias recentes...")
            url_everything = "https://newsapi.org/v2/everything"
            params_ev = {
                "apiKey": API_KEY,
                "q": category if category else "notícias",
                "language": "pt",
                "sortBy": "publishedAt",
                "pageSize": 12
            }
            response = requests.get(url_everything, params=params_ev)
            articles = response.json().get("articles", [])

        return formatar_noticias(articles)
    except Exception as e:
        print(f"Erro na conexão: {e}")
        return []
    
def formatar_noticias(articles):
    # Limpa os dados para o frontend não receber lixo
    return [{
        "titulo": a.get("title"),
        "descricao": a.get("description"),
        "fonte": a.get("source", {}).get("name"),
        "url": a.get("url"),
        "imagem": a.get("urlToImage"),
        "data": a.get("publishedAt")
    } for a in articles if a.get("title")]

def search_news(query):
    """
    Procura notícias baseadas numa palavra-chave.
    """
    # Mudamos o endpoint para 'everything' para pesquisas globais
    SEARCH_URL = "https://newsapi.org/v2/everything"
    params = {
        "apiKey": API_KEY,
        "q": query,
        "language": "pt",
        "sortBy": "publishedAt",
        "pageSize": 10 # Limitar para poupar recursos
    }
    
    try:
        response = requests.get(SEARCH_URL, params=params)
        response.raise_for_status()
        data = response.json()
        articles = data.get("articles", [])
        
        cleaned_articles = []
        for art in articles:
            cleaned_articles.append({
                "titulo": art.get("title"),
                "descricao": art.get("description"),
                "fonte": art.get("source", {}).get("name"),
                "data": art.get("publishedAt"),
                "url": art.get("url"),
                "imagem": art.get("urlToImage")
            })
        return cleaned_articles
    except Exception as e:
        print(f"Erro na pesquisa: {e}")
        return []