import requests
import os
from dotenv import load_dotenv

# Carregar a chave do ficheiro .env
load_dotenv()
API_KEY = os.getenv("NEWS_API_KEY")
BASE_URL = "https://newsapi.org/v2/top-headlines"

def get_news(category=None):
    """
    Busca notícias da API filtradas por categoria (opcional)[cite: 61, 93].
    """
    params = {
        "apiKey": API_KEY,
        "language": "pt", # Notícias em português
        "country": "br"   # Ou 'pt' para Portugal
    }
    
    if category:
        params["category"] = category

    try:
        response = requests.get(BASE_URL, params=params)
        response.raise_for_status() # Gera erro se a API falhar [cite: 52]
        
        data = response.json()
        articles = data.get("articles", [])
        
        # Filtrar apenas os dados que o roteiro pediu 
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

    except requests.exceptions.RequestException as e:
        print(f"Erro na conexão com a API: {e}") [cite: 52, 118]
        return []