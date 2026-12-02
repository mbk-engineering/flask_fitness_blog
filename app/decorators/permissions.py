from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def role_required(*roles: str):
    """Ensure the authenticated user is active and holds one of the allowed roles."""

    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            if not current_user.is_active:
                abort(403)
            user_role = current_user.role.name if current_user.role else None
            if user_role not in roles:
                abort(403)
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def admin_required(fn):
    """Shortcut decorator restricting access to administrators only."""
    return role_required("admin")(fn)
