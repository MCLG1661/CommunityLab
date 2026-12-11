"""Read the current Streamlit session only when rendering localized copy."""


def english():
    try:
        from streamlit import session_state
    except ImportError:
        return False
    return session_state.get("cc_language", "PT") == "EN"


_LABELS = {
    "Testemunho estruturado": "Structured testimonial", "Case de sucesso": "Success story",
    "Post para LinkedIn": "LinkedIn post", "Card de conquista": "Achievement card",
    "Pendente": "Pending", "Validada": "Verified", "Evidências insuficientes": "Insufficient evidence",
    "Contradição não resolvida": "Unresolved contradiction", "Todas as categorias": "All categories",
    "Todos": "All", "Salvos": "Saved", "Com erro": "Failed", "Carregando": "Loading",
    "Vazio": "Empty", "Erro de conexão": "Connection error", "positivo": "positive",
    "negativo": "negative", "neutro": "neutral",
}


def labels():
    mapping = _LABELS if english() else {}
    return lambda value: mapping.get(value, value)
