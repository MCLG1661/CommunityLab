import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from services import data_service as svc


@pytest.mark.parametrize("historias", [None, {}, []])
def test_failed_storage_preserves_batch(monkeypatch, historias):
    monkeypatch.setattr(svc, "_storage", lambda: None)
    result = svc.salvar_no_oci(
        [{"caminho": "ativos/LOTE-TESTE/pacote-distribuicao.json"}],
        "LOTE-TESTE",
        historias,
    )
    assert result[0]["lote"] == "LOTE-TESTE"
    assert result[0]["status"] == "falhou"
    assert result[0]["data"] is None
    assert result[0]["tamanho"] is None


def test_history_renders_failed_record_without_batch():
    def app():
        import streamlit as st
        from telas.historico import _tabela

        st.session_state.dados = {}
        st.session_state.lote_id = "LOTE-TESTE"
        _tabela([{
            "caminho": "ativos/LOTE-TESTE/pacote-distribuicao.json",
            "status": "falhou",
        }])

    at = AppTest.from_function(app).run()
    assert not at.exception
    assert any("Gravação não confirmada" in c.value for c in at.caption)
    assert not any("Tentar novamente" in b.label for b in at.button)
