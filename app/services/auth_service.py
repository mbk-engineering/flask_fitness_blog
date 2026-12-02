import re
from app.extensions import db
from app.models import User
from app.repositories.user_repository import UserRepository


class AuthService:
    """Business logic for user registration, authentication, and profile updates."""

    @staticmethod
    def validate_password_strength(password: str) -> str | None:
        if len(password) < 8:
            return "Password must be at least 8 characters long."
        if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
            return "Password must contain at least one letter and one number."
        return None

    @classmethod
    def register_user(cls, username: str, email: str, password: str, role_name: str = "user") -> tuple[User | None, str | None]:
        clean_username = username.strip()
        clean_email = email.strip().lower()

        if UserRepository.get_by_email(clean_email):
            return None, "An account with this email already exists."
        if UserRepository.get_by_username(clean_username):
            return None, "This username is already taken."

        pw_error = cls.validate_password_strength(password)
        if pw_error:
            return None, pw_error

        role = UserRepository.get_or_create_role(role_name)
        user = User(
            username=clean_username,
            email=clean_email,
            role_id=role.id,
            profile_image="/static/images/author-coach.jpg",
            is_active=True,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user, None

    @staticmethod
    def authenticate(email: str, password: str) -> tuple[User | None, str | None]:
        user = UserRepository.get_by_email(email)
        if user is None or not user.check_password(password):
            return None, "Invalid email or password."
        if not user.is_active:
            return None, "Your account has been deactivated. Contact an administrator."
        return user, None

    @classmethod
    def update_profile(cls, user: User, username: str, bio: str | None = None, profile_image: str | None = None) -> tuple[bool, str | None]:
        clean_username = username.strip()
        existing = UserRepository.get_by_username(clean_username)
        if existing and existing.id != user.id:
            return False, "This username is already taken."

        user.username = clean_username
        user.bio = (bio or "").strip() or None
        if profile_image:
            user.profile_image = profile_image
        db.session.commit()
        return True, None
