import pytest

from app import create_app
from app.extensions import db as _db
from app.models import Article, Category, Role, User


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        admin_role = Role(name="admin")
        user_role = Role(name="user")
        _db.session.add_all([admin_role, user_role])

        cat = Category(name="Workouts", slug="workouts", description="Gym sessions")
        _db.session.add(cat)
        _db.session.commit()

        admin_user = User(
            username="admin_tester",
            email="admin@test.fit",
            role_id=admin_role.id,
            is_active=True,
        )
        admin_user.set_password("StrongPass123")

        regular_user = User(
            username="regular_lifter",
            email="user@test.fit",
            role_id=user_role.id,
            is_active=True,
        )
        regular_user.set_password("StrongPass123")

        other_user = User(
            username="other_lifter",
            email="other@test.fit",
            role_id=user_role.id,
            is_active=True,
        )
        other_user.set_password("StrongPass123")

        _db.session.add_all([admin_user, regular_user, other_user])
        _db.session.commit()

        yield app

        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def login_as(client, email: str, password: str = "StrongPass123"):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
