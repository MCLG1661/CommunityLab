"""Armazenamento local explícito, com o contrato do adaptador OCI."""
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .oci_storage import caminho_do_lote, caminho_do_pacote, ErroArmazenamento


def _raiz():
    return Path(os.environ.get("COMMUNITYLAB_STORAGE_DIR") or
                str(Path.home() / ".communitylab" / "storage")).expanduser().resolve()


def _caminho(caminho):
    partes = str(caminho).split("/")
    if not partes or any(not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", p)
                         or p.endswith(".") for p in partes):
        raise ErroArmazenamento("Caminho local inválido.")
    if not partes[-1].endswith(".json"):
        raise ErroArmazenamento("Objeto local deve ser JSON.")
    raiz = _raiz()
    destino = raiz.joinpath(*partes)
    if not destino.resolve().is_relative_to(raiz):
        raise ErroArmazenamento("Caminho fora do armazenamento.")
    return destino


def nome_bucket():
    return "Armazenamento local"


def disponivel():
    try:
        _raiz().mkdir(parents=True, exist_ok=True)
        return _raiz().is_dir()
    except OSError:
        return False


def motivo_indisponivel():
    return "" if disponivel() else "Diretório de armazenamento local indisponível."


def _resumo(caminho, arquivo):
    info = arquivo.stat()
    return {"caminho": caminho, "tamanho_bytes": info.st_size,
            "tamanho": f"{info.st_size / 1024:.1f} KB".replace(".", ","),
            "salvo_em": datetime.fromtimestamp(info.st_mtime, timezone.utc).isoformat(timespec="seconds"),
            "status": "salvo"}


def salvar_objeto(caminho, dados):
    destino = _caminho(caminho)
    corpo = json.dumps(dados, ensure_ascii=False, indent=2).encode("utf-8")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(dir=destino.parent, delete=False) as f:
            temporario = Path(f.name)
            f.write(corpo)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporario, destino)
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)
    return _resumo(caminho, destino)


def ler_objeto(caminho):
    try:
        return json.loads(_caminho(caminho).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def salvar_pacote(lote_id, dados):
    return {**salvar_objeto(caminho_do_pacote(lote_id), dados), "lote": lote_id}


def ler_pacote(lote_id):
    return ler_objeto(caminho_do_pacote(lote_id))


def listar_pacotes():
    raiz = _raiz()
    itens = []
    for arquivo in (raiz / "ativos").glob("*/*.json"):
        caminho = arquivo.relative_to(raiz).as_posix()
        if _caminho(caminho).is_file():
            itens.append({**_resumo(caminho, arquivo), "lote": arquivo.parent.name})
    return sorted(itens, key=lambda item: item["salvo_em"], reverse=True)
