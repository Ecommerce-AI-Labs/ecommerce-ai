from unittest.mock import Mock
import pytest
import httpx
from app.ai_providers import ModelProvider, normalize_base_url


def test_ollama_model_discovery_uses_exact_local_tags(monkeypatch):
    response = Mock()
    response.json.return_value = {"models": [{"name": "qwen3.1:7b"}, {"name": "llama3.1:8b"}]}
    response.raise_for_status.return_value = None
    monkeypatch.setattr(httpx, "get", lambda *a, **k: response)
    provider = ModelProvider("ollama", "http://127.0.0.1:11434")
    assert [m["id"] for m in provider.list_models()] == ["qwen3.1:7b", "llama3.1:8b"]


def test_ollama_chat_uses_selected_model(monkeypatch):
    response = Mock()
    response.json.return_value = {"message": {"content": "Hello from Qwen"}}
    response.raise_for_status.return_value = None
    captured = {}
    def fake_post(url, **kwargs):
        captured.update(kwargs["json"])
        return response
    monkeypatch.setattr(httpx, "post", fake_post)
    provider = ModelProvider("ollama", "http://127.0.0.1:11434")
    result = provider.chat("qwen3.1:7b", [{"role": "user", "content": "Hi"}])
    assert result == "Hello from Qwen"
    assert captured["model"] == "qwen3.1:7b"
    assert captured["stream"] is False


def test_endpoint_validation_rejects_credentials_and_metadata_host():
    with pytest.raises(ValueError): normalize_base_url("ollama", "http://user:pass@localhost:11434")
    with pytest.raises(ValueError): normalize_base_url("ollama", "http://169.254.169.254/latest/meta-data")


def test_openai_compatible_adapter_parses_chat_completion(monkeypatch):
    response = Mock()
    monkeypatch.setattr("app.ai_providers.socket.getaddrinfo", lambda *a, **k: [(None, None, None, None, ("93.184.216.34", 0))])
    response.json.return_value = {"choices": [{"message": {"content": "A response"}}]}
    response.raise_for_status.return_value = None
    monkeypatch.setattr(httpx, "post", lambda *a, **k: response)
    provider = ModelProvider("openai_compatible", "https://example.test/v1", "secret")
    assert provider.chat("custom-model", [{"role": "user", "content": "Hi"}]) == "A response"


def test_endpoint_validation_rejects_private_and_link_local_addresses():
    for address in ("http://10.0.0.5:8080", "http://192.168.1.10:11434", "http://169.254.169.254/latest", "http://[::1]:8080"):
        with pytest.raises(ValueError):
            normalize_base_url("openai_compatible", address)


def test_endpoint_validation_rejects_hostname_resolving_to_private_ip(monkeypatch):
    monkeypatch.setattr("app.ai_providers.socket.getaddrinfo", lambda *a, **k: [(None, None, None, None, ("127.0.0.1", 0))])
    with pytest.raises(ValueError):
        normalize_base_url("openai_compatible", "https://internal.example/v1")


def test_ollama_loopback_remains_supported():
    assert normalize_base_url("ollama", "http://127.0.0.1:11434") == "http://127.0.0.1:11434"
