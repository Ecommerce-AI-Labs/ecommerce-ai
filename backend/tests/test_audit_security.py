from app.routers.audit_logs import router
from app.saas_models import AuditLogDB
from app.services.audit import record_audit, sanitize_audit_details


def test_audit_details_drop_secrets_and_bound_values():
    clean = sanitize_audit_details({
        "provider": "ollama",
        "api_key": "super-secret-value",
        "authorization": "Bearer abc.def.ghi",
        "nested": {"password": "pw", "count": 3},
        "note": "Bearer very-secret-token",
    })
    assert "api_key" not in clean
    assert "authorization" not in clean
    assert "password" not in clean["nested"]
    assert clean["nested"]["count"] == 3
    assert "very-secret-token" not in clean["note"]


def test_record_audit_adds_sanitized_row(test_db):
    row = record_audit(
        test_db, business_id=7, actor_user_id="actor-1",
        action="integration.updated", resource_type="integration",
        resource_id=4, details={"api_token": "do-not-store", "provider": "ollama"},
    )
    test_db.commit()
    saved = test_db.query(AuditLogDB).filter_by(id=row.id).one()
    assert saved.details == {"provider": "ollama"}


def test_audit_endpoint_is_tenant_scoped(make_client, seed_business, test_db):
    first = seed_business()
    second = seed_business(owner="owner-2")
    test_db.add_all([
        AuditLogDB(business_id=first.id, actor_user_id="owner-1", action="member.changed", resource_type="membership", details={}),
        AuditLogDB(business_id=second.id, actor_user_id="owner-2", action="billing.changed", resource_type="invoice", details={}),
    ])
    test_db.commit()
    client = make_client(router)
    response = client.get(f"/businesses/{first.id}/audit-logs")
    assert response.status_code == 200
    body = response.json()
    assert len(body["items"]) == 1
    assert body["items"][0]["action"] == "member.changed"
    assert client.get(f"/businesses/{second.id}/audit-logs").status_code == 403
