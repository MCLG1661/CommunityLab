import sys
from pathlib import Path

import pytest
import subprocess
import os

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


def test_history_renders_failed_record_without_batch(tmp_path):
    script = '''
from streamlit.testing.v1 import AppTest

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
'''
    env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1] / "app"))
    script_path = tmp_path / "history_regression.py"
    script_path.write_text(script, encoding="utf-8")
    result = subprocess.run([sys.executable, str(script_path)], env=env, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr


def test_retry_metadata_never_writes(monkeypatch):
    def forbidden():
        pytest.fail("Metadata-only retry must not access storage")

    monkeypatch.setattr(svc, "_storage", forbidden)
    original = {"lote": "LOTE-TESTE", "caminho": "ativos/LOTE-TESTE/pacote-distribuicao.json", "status": "falhou"}
    result = svc.reenviar_pacote(original)
    assert result["status"] == "falhou"
    assert result["persistencia"] == "nenhuma"
    assert result["lote"] == original["lote"]
    assert result["data"] is None
    assert result["tamanho"] is None
    assert "conteúdo integral" in result["motivo"]
    assert "motivo" not in original
