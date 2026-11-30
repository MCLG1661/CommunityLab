import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from services import llm_provider as p


@pytest.mark.parametrize("raw,expected", [("180", 180), ("0", 60), ("bad", 60)])
def test_timeout_config(monkeypatch, raw, expected):
    monkeypatch.setattr(p, "_secrets", lambda: {})
    monkeypatch.setenv("LLM_TIMEOUT_SECONDS", raw)
    assert p.LLMProvider().timeout == expected
    assert p.LLMProvider(timeout=12).timeout == 12


def test_all_failures_preserved(monkeypatch):
    def missing(*args):
        raise p.ErroProvedor("missing key")

    def timeout(*args):
        raise requests.Timeout("private request details")

    provider = p.LLMProvider()
    monkeypatch.setattr(provider, "_ordem", lambda: [
        ("gemini", missing, "g"), ("cohere", timeout, "c"), ("groq", missing, "q")
    ])
    with pytest.raises(p.ErroProvedor) as exc:
        provider.gerar("prompt", {}, natureza_dados="ficticios")
    message = str(exc.value)
    assert "gemini: missing key" in message
    assert "cohere: Falha de transporte HTTP: timeout" in message
    assert "groq: missing key" in message
    assert "private request details" not in message
