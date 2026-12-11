"""Teste de regressão completo com AppTest (CATP-016).

Percorre todas as telas do front sem exceção:
- Importação
- Histórias
- Estúdio
- Curadoria
- Histórico

Sem rede, sem chave de API, delay zero.
O isolamento de credenciais (secrets.toml e GEMINI_API_KEY) é gerenciado
pela fixture `ocultar_secrets_reais` em conftest.py, que renomeia
temporariamente o .streamlit/secrets.toml antes do teste e o restaura ao
término, evitando chamadas externas ao Gemini/OCI e efeitos colaterais
sobre outros testes da suíte.
"""
import os
import sys
from pathlib import Path

# Adiciona app/ ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))

# Configura delay zero para o teste (sem impacto em outros testes da suíte)
os.environ["COMMUNITYLAB_DELAY"] = "0"
# GEMINI_API_KEY NÃO é removida aqui: a remoção e restauração ocorrem
# exclusivamente dentro da fixture ocultar_secrets_reais (conftest.py),
# garantindo isolamento sem afetar outros testes em tempo de importação.

from streamlit.testing.v1 import AppTest


def test_regressao_front_completo():
    """Teste de regressão: percorre todas as telas sem exceção."""
    # Usa caminho absoluto: AppTest.from_file resolve relativo ao arquivo chamador
    # (tests/), não à raiz do projeto — sem o Path explícito buscaria tests/app/main.py
    app_path = str(Path(__file__).parent.parent / "app" / "main.py")

    # O conftest.py (fixture ocultar_secrets_reais) oculta o secrets.toml
    # e limpa variáveis de ambiente antes deste teste, impedindo chamadas
    # externas ao Gemini/OCI — sem necessidade de secrets={} aqui.
    at = AppTest.from_file(app_path, default_timeout=10)
    at.run()
    
    # Verifica que o app iniciou sem erro
    assert not at.exception, f"Exceção ao iniciar: {at.exception}"
    
    # 2. HISTÓRIAS
    at.sidebar.button(key="nav_historias").click().run()
    assert not at.exception, f"Exceção na tela Histórias: {at.exception}"
    
    # 3. ESTÚDIO
    at.sidebar.button(key="nav_estudio").click().run()
    assert not at.exception, f"Exceção na tela Estúdio: {at.exception}"
    
    # 4. CURADORIA
    at.sidebar.button(key="nav_curadoria").click().run()
    assert not at.exception, f"Exceção na tela Curadoria: {at.exception}"
    
    # 5. HISTÓRICO
    at.sidebar.button(key="nav_historico").click().run()
    assert not at.exception, f"Exceção na tela Histórico: {at.exception}"
    
    # 1. IMPORTAÇÃO (voltar para tela inicial)
    at.sidebar.button(key="nav_importacao").click().run()
    assert not at.exception, f"Exceção na tela Importação: {at.exception}"
    
    print("✅ Regressão completa: todas as 5 telas navegaram sem exceção")


if __name__ == "__main__":
    test_regressao_front_completo()


def test_idioma_painel_principal():
    """A navegação e o conteúdo principal devem seguir a mesma sessão."""
    at = AppTest.from_file(str(Path(__file__).parents[1] / "app/main.py"), default_timeout=10)
    at.run()

    def painel():
        assert not at.exception
        return "\n".join(item.value for item in at.main.markdown)

    assert "Prévia das interações" in painel()
    at.sidebar.radio(key="cc_language").set_value("EN").run()
    assert "Import" in at.sidebar.button(key="nav_importacao").label
    assert "Interaction preview" in painel()
    assert "Prévia das interações" not in painel()
    assert "Data structure" in painel()
    assert "Demo data" in painel()
    assert "Paste JSON" in at.main.tabs[1].label
    assert "Filter by channel" in [x.label for x in at.main.selectbox]
    assert "Import interactions" in " ".join(x.label for x in at.main.button)
    for key, expected in [
        ("dashboard", "Track imported interactions"),
        ("historias", "No stories detected yet"),
        ("estudio", "Content Studio"),
        ("curadoria", "Curation"),
        ("historico", "Saved batches"),
        ("importacao", "Interaction preview"),
    ]:
        at.sidebar.button(key="nav_" + key).click().run()
        assert expected in painel()
    at.sidebar.radio(key="cc_language").set_value("PT").run()
    assert "Prévia das interações" in painel()
    assert "Interaction preview" not in painel()
