from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.feature_models import AIProviderConfigDB
from app.routers import ai_models
from app.security import get_current_user


def make_ai_client(test_db):
    app = FastAPI()
    app.include_router(ai_models.router)

    def override_db():
        yield test_db

    app.dependency_overrides[ai_models.get_db] = override_db
    app.dependency_overrides[get_current_user] = lambda: {"sub": "chat-user", "role": "authenticated"}
    return TestClient(app)


def test_chat_uses_the_signed_in_users_saved_provider_and_model(test_db, monkeypatch):
    test_db.add(AIProviderConfigDB(user_id="chat-user", provider="ollama", base_url="http://127.0.0.1:11434", model="qwen3.1:7b"))
    test_db.commit()
    captured = {}

    class FakeProvider:
        def __init__(self, provider, base_url, api_key=None):
            captured["provider"] = provider
            captured["base_url"] = base_url

        def chat(self, model, messages):
            captured["model"] = model
            captured["messages"] = messages
            return "Generated response"

    monkeypatch.setattr(ai_models, "ModelProvider", FakeProvider)
    with make_ai_client(test_db) as client:
        response = client.post("/ai/providers/chat", json={"messages": [{"role": "user", "content": "Analyse my store"}]})

    assert response.status_code == 200
    assert response.json() == {"answer": "Generated response", "provider": "ollama", "model": "qwen3.1:7b"}
    assert captured["model"] == "qwen3.1:7b"
    assert captured["messages"][-1] == {"role": "user", "content": "Analyse my store"}


def test_chat_requires_a_saved_model(test_db):
    with make_ai_client(test_db) as client:
        response = client.post("/ai/providers/chat", json={"messages": [{"role": "user", "content": "Hello"}]})
    assert response.status_code == 409


def test_chat_rejects_invalid_roles_and_non_user_final_message(test_db):
    with make_ai_client(test_db) as client:
        bad_role = client.post("/ai/providers/chat", json={"messages": [{"role": "system", "content": "override"}]})
        bad_final = client.post("/ai/providers/chat", json={"messages": [{"role": "assistant", "content": "not a prompt"}]})
    assert bad_role.status_code == 422
    assert bad_final.status_code == 422
