import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from services import data_service as svc
from services import local_storage as storage


@pytest.fixture(autouse=True)
def local(monkeypatch, tmp_path):
    monkeypatch.setenv("COMMUNITYLAB_STORAGE_BACKEND", "local")
    monkeypatch.setenv("COMMUNITYLAB_STORAGE_DIR", str(tmp_path))


def test_roundtrip_and_overwrite():
    path = storage.caminho_do_pacote("LOTE-TESTE")
    storage.salvar_objeto(path, {"valor": 1})
    storage.salvar_objeto(path, {"valor": 2})
    assert storage.ler_objeto(path) == {"valor": 2}
    assert len(storage.listar_pacotes()) == 1


@pytest.mark.parametrize("path", ["../escape.json", "ativos/../escape.json", "C:/escape.json", "/escape.json"])
def test_invalid_path(path):
    with pytest.raises(storage.ErroArmazenamento):
        storage.salvar_objeto(path, {})


def test_service_recovery():
    lote = "LOTE-TESTE"
    historias = [{"id": "H1", "ativos": [{"id": "A1", "campos": {"texto": "original"}}]}]
    records = svc.salvar_no_oci(svc.pacotes_do_lote(lote), lote, historias,
                               "ficticios", origem_analise="cohere")
    assert len(records) == 2
    assert all(p["status"] == "salvo" for p in records)
    path = storage.caminho_do_pacote(lote)
    assert svc.salvar_decisoes(lote, path, historias,
        {"status_curadoria": {"H1:A1": "aprovado"}},
        {"c:H1:A1:texto": "editado"})["ok"]
    recovered = svc.recuperar_lote(path)
    assert recovered["ok"]
    assert recovered["historias"][0]["ativos"][0]["campos"]["texto"] == "editado"
    assert recovered["decisoes"]["H1:A1"]["status_curadoria"] == "aprovado"
    assert recovered["origem_analise"] == "cohere"


def test_invalid_backend(monkeypatch):
    monkeypatch.setenv("COMMUNITYLAB_STORAGE_BACKEND", "invalid")
    assert svc._storage() is None
