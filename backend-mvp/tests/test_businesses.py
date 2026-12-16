
from app.security import get_current_user
from app.saas_models import BusinessMembershipDB


def create_test_business(client, name="Test Business"):
    return client.post(
        "/businesses",
        json={
            "name": name,
            "currency": "USD",
            "timezone": "UTC",
        },
    )


def test_create_business(client):
    response = create_test_business(client)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test Business"
    assert data["currency"] == "USD"
    assert data["timezone"] == "UTC"
    assert data["role"] == "owner"
    assert data["id"] is not None


def test_list_businesses(client):
    create_test_business(client, "Business One")
    create_test_business(client, "Business Two")

    response = client.get("/businesses")

    assert response.status_code == 200

    businesses = response.json()["businesses"]

    assert len(businesses) == 2
    assert businesses[0]["name"] == "Business One"
    assert businesses[1]["name"] == "Business Two"


def test_create_store_under_business(client):
    business_response = create_test_business(client)

    business_id = business_response.json()["id"]

    response = client.post(
        f"/businesses/{business_id}/stores",
        json={
            "name": "Shopify Main Store",
            "platform": "shopify",
            "external_store_id": "test-shop-001",
            "domain": "test-shop.myshopify.com",
        },
    )

    assert response.status_code == 201
    assert response.json()["business_id"] == business_id
    assert response.json()["name"] == "Shopify Main Store"


def test_list_business_stores(client):
    business_response = create_test_business(client)
    business_id = business_response.json()["id"]

    client.post(
        f"/businesses/{business_id}/stores",
        json={
            "name": "Main Store",
            "platform": "shopify",
        },
    )

    response = client.get(f"/businesses/{business_id}/stores")

    assert response.status_code == 200

    stores = response.json()["stores"]

    assert len(stores) == 1
    assert stores[0]["name"] == "Main Store"


def test_cannot_access_nonexistent_business(client):
    response = client.get("/businesses/999999/stores")

    assert response.status_code == 403


def test_user_cannot_access_another_users_business(client):
    business_response = create_test_business(client, "User A Business")
    business_id = business_response.json()["id"]

    client.app.dependency_overrides[get_current_user] = lambda: {
        "sub": "test-user-456",
        "email": "userb@example.com",
        "role": "authenticated",
    }

    response = client.get(f"/businesses/{business_id}/stores")

    assert response.status_code == 403


def test_unauthenticated_user_cannot_list_businesses(client):
    client.app.dependency_overrides.pop(get_current_user)

    response = client.get("/businesses")

    assert response.status_code == 401


def test_viewer_cannot_create_store(client, test_db):
    business_response = create_test_business(client)
    business_id = business_response.json()["id"]

    membership = test_db.query(BusinessMembershipDB).filter_by(
        business_id=business_id,
        user_id="test-user-123",
    ).first()

    assert membership is not None

    membership.role = "viewer"
    test_db.commit()

    response = client.post(
        f"/businesses/{business_id}/stores",
        json={
            "name": "Viewer Store",
            "platform": "shopify",
        },
    )

    assert response.status_code == 403
