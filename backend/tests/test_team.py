from datetime import timedelta

from app.feature_models import BusinessInviteDB
from app.routers import team
from app.saas_models import AuditLogDB, BusinessMembershipDB
from app.services.audit import utc_now


def _client(make_client, user=None):
    return make_client(team.router, team.invites_router, user=user)


def test_my_access_lists_role_permissions(make_client, seed_business):
    business = seed_business(members={"viewer-1": "viewer"})
    client = _client(
        make_client,
        {"sub": "viewer-1", "email": "v@example.com"},
    )

    response = client.get(f"/businesses/{business.id}/me")

    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "viewer"
    assert "view_reports" in body["permissions"]
    assert "manage_members" not in body["permissions"]


def test_owner_can_invite_and_token_is_not_stored_raw(
    make_client, seed_business, test_db
):
    business = seed_business()
    client = _client(make_client)

    response = client.post(
        f"/businesses/{business.id}/invites",
        json={"email": "New.Person@Example.com", "role": "manager"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "new.person@example.com"
    assert body["token"]

    stored = test_db.query(BusinessInviteDB).one()
    assert stored.token_hash != body["token"]
    assert body["token"] not in (stored.token_hash, stored.email)

    # Listing never exposes the token.
    listing = client.get(f"/businesses/{business.id}/invites").json()
    assert "token" not in listing["invites"][0]


def test_duplicate_pending_invite_conflicts(make_client, seed_business):
    business = seed_business()
    client = _client(make_client)
    url = f"/businesses/{business.id}/invites"

    assert client.post(url, json={"email": "a@example.com"}).status_code == 201
    assert client.post(url, json={"email": "A@example.com"}).status_code == 409


def test_invalid_email_and_role_rejected(make_client, seed_business):
    business = seed_business()
    client = _client(make_client)
    url = f"/businesses/{business.id}/invites"

    assert client.post(url, json={"email": "not-an-email"}).status_code == 422
    assert (
        client.post(
            url, json={"email": "a@example.com", "role": "owner"}
        ).status_code
        == 422
    )


def test_admin_cannot_invite_admins_but_can_invite_viewers(
    make_client, seed_business
):
    business = seed_business(members={"admin-1": "admin"})
    client = _client(make_client, {"sub": "admin-1", "email": "a@example.com"})
    url = f"/businesses/{business.id}/invites"

    assert (
        client.post(url, json={"email": "x@example.com", "role": "admin"}).status_code
        == 403
    )
    assert (
        client.post(url, json={"email": "x@example.com", "role": "viewer"}).status_code
        == 201
    )


def test_manager_and_viewer_cannot_manage_invites(make_client, seed_business):
    business = seed_business(
        members={"manager-1": "manager", "viewer-1": "viewer"}
    )

    for user_id in ("manager-1", "viewer-1"):
        client = _client(make_client, {"sub": user_id, "email": "x@example.com"})
        url = f"/businesses/{business.id}/invites"
        assert client.post(url, json={"email": "z@example.com"}).status_code == 403
        assert client.get(url).status_code == 403


def test_accept_invite_creates_membership(
    make_client, seed_business, test_db
):
    business = seed_business()
    owner = _client(make_client)
    token = owner.post(
        f"/businesses/{business.id}/invites",
        json={"email": "invitee@example.com", "role": "manager"},
    ).json()["token"]

    invitee = _client(
        make_client, {"sub": "invitee-9", "email": "Invitee@Example.com"}
    )
    response = invitee.post("/invites/accept", json={"token": token})

    assert response.status_code == 200
    assert response.json()["role"] == "manager"

    membership = (
        test_db.query(BusinessMembershipDB)
        .filter_by(business_id=business.id, user_id="invitee-9")
        .one()
    )
    assert membership.role == "manager"
    assert membership.invited_by == "owner-1"
    assert (
        test_db.query(AuditLogDB).filter_by(action="invite.accepted").count()
        == 1
    )

    # A token is single-use.
    again = invitee.post("/invites/accept", json={"token": token})
    assert again.status_code == 404


def test_accept_rejects_wrong_email(make_client, seed_business, test_db):
    business = seed_business()
    token = _client(make_client).post(
        f"/businesses/{business.id}/invites",
        json={"email": "invitee@example.com"},
    ).json()["token"]

    attacker = _client(
        make_client, {"sub": "attacker", "email": "attacker@example.com"}
    )
    response = attacker.post("/invites/accept", json={"token": token})

    assert response.status_code == 403
    assert (
        test_db.query(BusinessMembershipDB).filter_by(user_id="attacker").count()
        == 0
    )


def test_accept_rejects_unknown_expired_and_revoked(
    make_client, seed_business, test_db
):
    business = seed_business()
    owner = _client(make_client)
    url = f"/businesses/{business.id}/invites"

    expired_token = owner.post(url, json={"email": "e@example.com"}).json()["token"]
    test_db.query(BusinessInviteDB).update(
        {"expires_at": utc_now() - timedelta(days=1)}
    )
    test_db.commit()

    revoked = owner.post(url, json={"email": "r@example.com"}).json()
    assert owner.delete(f"{url}/{revoked['id']}").status_code == 200

    for token, email in (
        (expired_token, "e@example.com"),
        (revoked["token"], "r@example.com"),
        ("x" * 43, "u@example.com"),
    ):
        user = _client(make_client, {"sub": "u-1", "email": email})
        assert user.post("/invites/accept", json={"token": token}).status_code == 404


def test_existing_member_cannot_accept(make_client, seed_business):
    business = seed_business(members={"viewer-1": "viewer"})
    token = _client(make_client).post(
        f"/businesses/{business.id}/invites",
        json={"email": "viewer@example.com"},
    ).json()["token"]

    viewer = _client(
        make_client, {"sub": "viewer-1", "email": "viewer@example.com"}
    )
    assert viewer.post("/invites/accept", json={"token": token}).status_code == 409


def test_revoke_requires_pending_and_existing(make_client, seed_business):
    business = seed_business()
    client = _client(make_client)
    url = f"/businesses/{business.id}/invites"

    assert client.delete(f"{url}/999").status_code == 404

    invite = client.post(url, json={"email": "a@example.com"}).json()
    assert client.delete(f"{url}/{invite['id']}").status_code == 200
    assert client.delete(f"{url}/{invite['id']}").status_code == 409


def test_cannot_revoke_other_business_invite(make_client, seed_business):
    first = seed_business(owner="owner-1")
    second = seed_business(owner="owner-2")

    invite = _client(make_client).post(
        f"/businesses/{first.id}/invites", json={"email": "a@example.com"}
    ).json()

    other_owner = _client(
        make_client, {"sub": "owner-2", "email": "o2@example.com"}
    )
    response = other_owner.delete(
        f"/businesses/{second.id}/invites/{invite['id']}"
    )
    assert response.status_code == 404


def test_transfer_ownership(make_client, seed_business, test_db):
    business = seed_business(members={"admin-1": "admin"})
    client = _client(make_client)

    response = client.post(
        f"/businesses/{business.id}/transfer-ownership",
        json={"user_id": "admin-1"},
    )

    assert response.status_code == 200
    roles = {
        m.user_id: m.role
        for m in test_db.query(BusinessMembershipDB).filter_by(
            business_id=business.id
        )
    }
    assert roles == {"admin-1": "owner", "owner-1": "admin"}


def test_transfer_ownership_guards(make_client, seed_business):
    business = seed_business(members={"admin-1": "admin"})
    url = f"/businesses/{business.id}/transfer-ownership"

    owner = _client(make_client)
    assert owner.post(url, json={"user_id": "owner-1"}).status_code == 400
    assert owner.post(url, json={"user_id": "stranger"}).status_code == 404

    admin = _client(make_client, {"sub": "admin-1", "email": "a@example.com"})
    assert admin.post(url, json={"user_id": "admin-1"}).status_code == 403
