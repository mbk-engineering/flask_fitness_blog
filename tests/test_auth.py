from app.models import User
from tests.conftest import login_as


def test_registration_and_password_hashing(client, app):
    res = client.post(
        "/auth/register",
        data={
            "username": "new_athlete",
            "email": "athlete@ironforge.fit",
            "password": "MyPassword99",
            "confirm_password": "MyPassword99",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Account created successfully" in res.data

    with app.app_context():
        user = User.query.filter_by(email="athlete@ironforge.fit").first()
        assert user is not None
        assert user.password_hash != "MyPassword99"
        assert user.check_password("MyPassword99")
        assert not user.is_admin


def test_duplicate_email_prevented(client):
    res = client.post(
        "/auth/register",
        data={
            "username": "another_name",
            "email": "user@test.fit",
            "password": "MyPassword99",
            "confirm_password": "MyPassword99",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"already exists" in res.data


def test_login_valid_and_invalid_credentials(client):
    bad = client.post(
        "/auth/login",
        data={"email": "user@test.fit", "password": "WrongPassword1"},
        follow_redirects=True,
    )
    assert b"Invalid email or password" in bad.data

    good = login_as(client, "user@test.fit")
    assert good.status_code == 200
    assert b"Welcome back" in good.data


def test_logout(client):
    login_as(client, "user@test.fit")
    res = client.post("/auth/logout", follow_redirects=True)
    assert res.status_code == 200
    assert b"signed out" in res.data
