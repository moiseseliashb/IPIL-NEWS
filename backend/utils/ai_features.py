def gerar_resumo(texto):
    """
    Simula a geração de um resumo inteligente.
    Em um cenário real, aqui chamaríamos uma API de LLM.
    """
    if not texto or len(texto) < 20:
        return "Conteúdo insuficiente para gerar um resumo detalhado."
    
    # Lógica simples de curadoria de frases para o laboratório
    frases = texto.split('.')
    resumo = ". ".join(frases[:2]) + "..." # Pega as duas primeiras frases
    return f"Resumo Inteligente: {resumo}"