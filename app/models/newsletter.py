from datetime import datetime, timezone

from app.extensions import db


class Newsletter(db.Model):
    """Newsletter subscription record."""

    __tablename__ = "newsletters"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    subscribed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    def __repr__(self) -> str:
        return f"<Newsletter {self.email}>"
