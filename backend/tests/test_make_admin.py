from app.services.user_service import promote_to_admin


def test_promote_makes_an_existing_user_an_admin(
    client, db, registered_user, credentials
):
    assert promote_to_admin(db, credentials["email"]) is True
    assert db.users.find_one({"email": credentials["email"]})["role"] == "admin"


def test_promote_an_unknown_email_returns_false(db):
    assert promote_to_admin(db, "nobody@example.com") is False