from app.extensions import db
from app.models import Role, User


class UserRepository:
    """Data-access layer for User and Role queries."""

    @staticmethod
    def get_by_id(user_id: int) -> User | None:
        return db.session.get(User, user_id)

    @staticmethod
    def get_by_email(email: str) -> User | None:
        return User.query.filter_by(email=email.strip().lower()).first()

    @staticmethod
    def get_by_username(username: str) -> User | None:
        return User.query.filter_by(username=username.strip()).first()

    @staticmethod
    def get_role_by_name(name: str) -> Role | None:
        return Role.query.filter_by(name=name).first()

    @classmethod
    def get_or_create_role(cls, name: str) -> Role:
        role = cls.get_role_by_name(name)
        if role is None:
            role = Role(name=name)
            db.session.add(role)
            db.session.flush()
        return role
