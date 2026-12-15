from datetime import datetime, timedelta
from app.models import ShopifyOrder
from app.routers import marketing
from app.routers.marketing import router
from app.integrations.registry import PROVIDERS


def test_marketing_performance_returns_shopify_revenue_and_empty_ad_connections(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    test_db.add(ShopifyOrder(store_id=store.id, shopify_id="mkt-1", order_name="#M1", created_at=datetime.utcnow()-timedelta(days=1), total_price=125, currency="USD", line_items=[]))
    test_db.commit()
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    response = client.get(f"/marketing/stores/{store.id}/performance?days=30")
    assert response.status_code == 200
    payload = response.json()
    assert payload["shopify_order_revenue_by_currency"] == {"USD": 125.0}
    assert payload["providers"] == []
    assert any("attributed" in note.lower() for note in payload["limitations"])


def test_marketing_date_range_validation(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    assert client.get(f"/marketing/stores/{store.id}/performance?days=2").status_code == 422


def test_ad_provider_credentials_are_catalogued():
    assert PROVIDERS["meta_ads"]["required_credentials"] == ["access_token", "ad_account_id"]
    assert PROVIDERS["google_ads"]["required_credentials"] == ["access_token", "developer_token", "customer_id"]


def test_campaign_performance_returns_empty_provider_list_when_no_ad_accounts_connected(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    response = client.get(f"/marketing/stores/{store.id}/campaigns?days=30")
    assert response.status_code == 200
    payload = response.json()
    assert payload["store_id"] == store.id
    assert payload["providers"] == []
    assert any("ROAS" in note for note in payload["metric_notes"])


def test_campaign_performance_rejects_invalid_date_range(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    assert client.get(f"/marketing/stores/{store.id}/campaigns?days=2").status_code == 422


def test_attribution_groups_utm_revenue_and_keeps_unattributed_separate(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    now = datetime.utcnow()
    test_db.add_all([
        ShopifyOrder(store_id=store.id, shopify_id="attr-1", order_name="#A1", created_at=now-timedelta(days=1), total_price=100, currency="USD", customer_id="c1", utm_source="google", utm_medium="cpc", utm_campaign="winter", customer_order_index=1, customer_journey_ready=1, line_items=[]),
        ShopifyOrder(store_id=store.id, shopify_id="attr-2", order_name="#A2", created_at=now, total_price=50, currency="USD", customer_id="c1", referring_site="https://example.com", customer_order_index=2, customer_journey_ready=1, line_items=[]),
        ShopifyOrder(store_id=store.id, shopify_id="attr-3", order_name="#A3", created_at=now, total_price=25, currency="EUR", line_items=[]),
    ])
    test_db.commit()
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    response = client.get(f"/marketing/stores/{store.id}/attribution?days=30")
    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]["attributed_orders"] == 2
    assert payload["summary"]["unattributed_orders"] == 1
    assert payload["summary"]["attributed_revenue_by_currency"] == {"USD": 150.0}
    assert payload["campaigns"][0]["campaign"] == "winter"
    assert payload["summary"]["shopify_first_orders"] == 1
    assert payload["summary"]["shopify_repeat_orders"] == 1
    assert payload["summary"]["shopify_indexed_orders"] == 2
    assert payload["summary"]["observed_first_orders"] == 1
    assert payload["summary"]["observed_repeat_orders"] == 1


def test_attribution_rejects_invalid_date_range(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    assert client.get(f"/marketing/stores/{store.id}/attribution?days=2").status_code == 422


def test_marketing_optimization_returns_insufficient_evidence_when_no_campaign_data(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    async def empty_campaigns(store_id, days, user, db):
        return {"store_id": store_id, "period_days": days, "providers": [], "metric_notes": []}
    monkeypatch.setattr(marketing, "campaign_performance", empty_campaigns)
    response = client.get(f"/marketing/stores/{store.id}/optimization?days=30")
    assert response.status_code == 200
    payload = response.json()
    assert payload["recommendations"][0]["category"] == "insufficient_evidence"
    assert any("does not change" in note for note in payload["guardrails"])


def test_marketing_optimization_flags_conversion_friction_and_scale_candidate(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    async def campaigns(store_id, days, user, db):
        return {"store_id": store_id, "period_days": days, "providers": [{"provider": "meta_ads", "status": "connected", "currency": "USD", "campaigns": [
            {"campaign_id": "1", "name": "No conversions", "spend": 80, "clicks": 100, "conversions": 0, "roas": None},
            {"campaign_id": "2", "name": "Scale candidate", "spend": 120, "clicks": 200, "conversions": 5, "roas": 2.5},
        ]}], "metric_notes": []}
    monkeypatch.setattr(marketing, "campaign_performance", campaigns)
    response = client.get(f"/marketing/stores/{store.id}/optimization?days=30")
    assert response.status_code == 200
    categories = {item["category"] for item in response.json()["recommendations"]}
    assert "conversion" in categories
    assert "scale_candidate" in categories


def test_marketing_optimization_rejects_invalid_date_range(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    assert client.get(f"/marketing/stores/{store.id}/optimization?days=2").status_code == 422


def test_marketing_automation_rule_crud(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    created = client.post(f"/marketing/stores/{store.id}/automation/rules", json={
        "name": "High spend", "metric": "spend", "operator": "gt", "threshold": 100,
        "severity": "warning", "cooldown_hours": 12,
    })
    assert created.status_code == 201, created.text
    rule_id = created.json()["id"]
    assert client.get(f"/marketing/stores/{store.id}/automation/rules").json()["rules"][0]["name"] == "High spend"
    updated = client.patch(f"/marketing/stores/{store.id}/automation/rules/{rule_id}", json={"is_active": False})
    assert updated.status_code == 200 and updated.json()["is_active"] is False
    deleted = client.delete(f"/marketing/stores/{store.id}/automation/rules/{rule_id}")
    assert deleted.status_code == 200 and deleted.json()["deleted"] is True


def test_marketing_automation_rejects_invalid_rule(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    response = client.post(f"/marketing/stores/{store.id}/automation/rules", json={
        "name": "Bad rule", "metric": "revenue", "operator": "equals", "threshold": -1,
    })
    assert response.status_code == 422


def test_marketing_automation_evaluation_records_triggered_rule(make_client, seed_business, seed_store, test_db, monkeypatch):
    from app.feature_models import MarketingAutomationRuleDB, MarketingAutomationRunDB
    business = seed_business(); store = seed_store(business.id)
    test_db.add(MarketingAutomationRuleDB(business_id=business.id, store_id=store.id, name="Spend alert", metric="spend", operator="gt", threshold=50, severity="warning", is_active=True, cooldown_hours=24, created_by="owner"))
    test_db.commit()
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    async def campaigns(store_id, days, user, db):
        return {"providers": [{"provider": "meta_ads", "currency": "USD", "status": "connected", "campaigns": [{"campaign_id": "c1", "name": "Spring", "spend": 75, "clicks": 10, "conversions": 1, "roas": 1.2}]}]}
    monkeypatch.setattr(marketing, "campaign_performance", campaigns)
    response = client.post(f"/marketing/stores/{store.id}/automation/evaluate?days=30")
    assert response.status_code == 200, response.text
    assert len(response.json()["triggered"]) == 1
    assert test_db.query(MarketingAutomationRunDB).count() == 1


def test_marketing_ai_requires_saved_provider(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner-1"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    response = client.post(f"/marketing/stores/{store.id}/ai-analysis", json={"question": "What should I improve?"})
    assert response.status_code == 409
    assert "AI Model Settings" in response.json()["detail"]


def test_marketing_ai_uses_saved_model_and_scoped_campaign_data(make_client, seed_business, seed_store, test_db, monkeypatch):
    from app.feature_models import AIProviderConfigDB
    business = seed_business(); store = seed_store(business.id)
    test_db.add(AIProviderConfigDB(user_id="owner-1", provider="ollama", base_url="http://127.0.0.1:11434", model="qwen3.1:7b"))
    test_db.commit()
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner-1"})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    async def campaigns(store_id, days, user, db):
        return {"providers": [{"provider": "meta_ads", "status": "connected", "currency": "USD", "campaigns": [{"campaign_id": "c1", "name": "Spring", "spend": 100, "clicks": 50, "conversions": 2, "roas": 1.5}]}]}
    monkeypatch.setattr(marketing, "campaign_performance", campaigns)
    monkeypatch.setattr(marketing, "marketing_attribution", lambda *args: {"summary": {"attributed_orders": 2}, "campaigns": []})
    captured = {}
    class FakeProvider:
        def __init__(self, provider, base_url, api_key): captured["config"] = (provider, base_url, api_key)
        def chat(self, model, messages):
            captured["model"] = model
            captured["messages"] = messages
            return "Prioritise landing-page testing and validate conversion tracking."
    monkeypatch.setattr(marketing, "ModelProvider", FakeProvider)
    response = client.post(f"/marketing/stores/{store.id}/ai-analysis?days=30", json={"question": "What should I improve first?"})
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["model"] == "qwen3.1:7b"
    assert payload["provider"] == "ollama"
    assert "validate conversion tracking" in payload["answer"]
    assert "Spring" in captured["messages"][1]["content"]
    assert "automatic" in " ".join(payload["guardrails"]).lower() or "executed" in " ".join(payload["guardrails"]).lower()


def test_campaign_budget_crud_and_validation(make_client, seed_business, seed_store, test_db, monkeypatch):
    from app.feature_models import MarketingCampaignBudgetDB
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner-1", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    payload = {
        "provider": "meta_ads", "campaign_id": "cmp-123", "campaign_name": "Winter launch",
        "budget_type": "daily", "budget_amount": 75, "currency": "usd",
        "start_date": "2026-12-01", "end_date": "2026-12-31",
    }
    created = client.post(f"/marketing/stores/{store.id}/budgets", json=payload)
    assert created.status_code == 201
    budget = created.json()["budget"]
    assert budget["currency"] == "USD"
    assert budget["budget_amount"] == 75
    listed = client.get(f"/marketing/stores/{store.id}/budgets")
    assert listed.status_code == 200
    assert len(listed.json()["budgets"]) == 1
    updated = client.patch(f"/marketing/stores/{store.id}/budgets/{budget['id']}", json={"budget_amount": 90})
    assert updated.status_code == 200
    assert updated.json()["budget"]["budget_amount"] == 90
    assert client.delete(f"/marketing/stores/{store.id}/budgets/{budget['id']}").status_code == 204
    assert test_db.query(MarketingCampaignBudgetDB).count() == 0


def test_campaign_budget_rejects_duplicate_and_invalid_dates(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner-1", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    payload = {"provider":"google_ads","campaign_id":"42","campaign_name":"Search","budget_type":"lifetime","budget_amount":1000,"currency":"USD","start_date":"2026-12-20","end_date":"2026-12-10"}
    assert client.post(f"/marketing/stores/{store.id}/budgets", json=payload).status_code == 422
    payload["end_date"] = None
    assert client.post(f"/marketing/stores/{store.id}/budgets", json=payload).status_code == 201
    assert client.post(f"/marketing/stores/{store.id}/budgets", json=payload).status_code == 409


def test_campaign_budget_requires_management_permission(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "viewer-1", "business_id": business.id})
    def deny(access, permission):
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Forbidden")
    monkeypatch.setattr(marketing, "ensure_business_permission", deny)
    payload = {"provider":"meta_ads","campaign_id":"1","campaign_name":"Campaign","budget_type":"daily","budget_amount":25,"currency":"USD","start_date":"2026-12-01"}
    assert client.post(f"/marketing/stores/{store.id}/budgets", json=payload).status_code == 403


def test_budget_allocation_proposal_decision_is_store_scoped_and_persisted(make_client, seed_business, seed_store, test_db, monkeypatch):
    from app.feature_models import AIRecommendationDB
    business = seed_business(); store = seed_store(business.id)
    row = AIRecommendationDB(business_id=business.id, store_id=store.id,
        recommendation_type="marketing_budget_allocation", title="Allocation proposal",
        description="Move a portion of spend after reviewing evidence.", evidence={"period_days": 30}, status="pending")
    test_db.add(row); test_db.commit(); test_db.refresh(row)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    listed = client.get(f"/marketing/stores/{store.id}/budget-allocation-proposals")
    assert listed.status_code == 200
    assert listed.json()["proposals"][0]["id"] == row.id
    decided = client.patch(f"/marketing/stores/{store.id}/budget-allocation-proposals/{row.id}/decision", json={"status": "accepted"})
    assert decided.status_code == 200, decided.text
    assert decided.json()["proposal"]["status"] == "accepted"
    assert "does not change advertising accounts" in decided.json()["note"]
    again = client.patch(f"/marketing/stores/{store.id}/budget-allocation-proposals/{row.id}/decision", json={"status": "dismissed"})
    assert again.status_code == 409


def test_budget_allocation_decision_rejects_invalid_status(make_client, seed_business, seed_store, test_db, monkeypatch):
    business = seed_business(); store = seed_store(business.id)
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    response = client.patch(f"/marketing/stores/{store.id}/budget-allocation-proposals/999/decision", json={"status": "executed"})
    assert response.status_code == 422


def test_budget_allocation_proposal_uses_selected_ai_and_persists_evidence(make_client, seed_business, seed_store, test_db, monkeypatch):
    from app.feature_models import AIProviderConfigDB, MarketingCampaignBudgetDB, AIRecommendationDB
    from datetime import date
    business = seed_business(); store = seed_store(business.id)
    test_db.add(AIProviderConfigDB(user_id="owner-1", provider="ollama", base_url="http://127.0.0.1:11434", model="qwen3.1:7b"))
    test_db.add(MarketingCampaignBudgetDB(business_id=business.id, store_id=store.id, provider="meta_ads", campaign_id="cmp-1", campaign_name="Spring", budget_type="daily", budget_amount=50, currency="USD", start_date=date(2026, 12, 1), created_by="owner-1"))
    test_db.commit()
    client = make_client(router)
    def override_db(): yield test_db
    client.app.dependency_overrides[marketing.get_db] = override_db
    monkeypatch.setattr(marketing, "require_store_access", lambda *args: {"user_id": "owner-1", "business_id": business.id})
    monkeypatch.setattr(marketing, "ensure_business_permission", lambda *args: None)
    async def campaigns(store_id, days, user, db):
        return {"providers": [{"provider": "meta_ads", "status": "connected", "currency": "USD", "campaigns": [{"campaign_id": "cmp-1", "name": "Spring", "spend": 200, "clicks": 80, "conversions": 5, "roas": 2.4}]}]}
    monkeypatch.setattr(marketing, "campaign_performance", campaigns)
    captured = {}
    class FakeProvider:
        def __init__(self, provider, base_url, api_key): captured["provider"] = provider
        def chat(self, model, messages):
            captured["model"] = model; captured["context"] = messages[1]["content"]
            return "Keep total spend unchanged and test a measured reallocation after validating margin."
    monkeypatch.setattr(marketing, "ModelProvider", FakeProvider)
    response = client.post(f"/marketing/stores/{store.id}/budget-allocation-proposals?days=30", json={"question": "Review and propose a cautious allocation."})
    assert response.status_code == 201, response.text
    payload = response.json()
    assert payload["model"] == "qwen3.1:7b"
    assert payload["proposal"]["status"] == "pending"
    assert payload["proposal"]["evidence"]["campaigns"][0]["planned_budget_amount"] == 50
    assert "Spring" in captured["context"]
    assert test_db.query(AIRecommendationDB).filter_by(recommendation_type="marketing_budget_allocation").count() == 1
