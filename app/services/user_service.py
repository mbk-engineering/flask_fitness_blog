from app.extensions import db
from app.models import User
from app.repositories.user_repository import UserRepository


class UserService:
    """Administrative user management logic."""

    @staticmethod
    def toggle_active(user: User, acting_admin_id: int) -> tuple[bool, str]:
        if user.id == acting_admin_id:
            return False, "You cannot deactivate your own administrator account."
        user.is_active = not user.is_active
        db.session.commit()
        state = "activated" if user.is_active else "deactivated"
        return True, f"User '{user.username}' has been {state}."

    @staticmethod
    def change_role(user: User, role_name: str, acting_admin_id: int) -> tuple[bool, str]:
        if user.id == acting_admin_id and role_name != "admin":
            return False, "You cannot demote your own administrator account."
        role = UserRepository.get_role_by_name(role_name)
        if role is None:
            return False, "Invalid role specified."
        user.role_id = role.id
        db.session.commit()
        return True, f"User '{user.username}' role updated to '{role_name}'."
