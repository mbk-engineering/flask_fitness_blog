from datetime import datetime, timezone

from app.extensions import db


class Comment(db.Model):
    """User comment on an article with moderation status."""

    __tablename__ = "comments"

    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    VALID_STATUSES = (STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    article_id = db.Column(db.Integer, db.ForeignKey("articles.id"), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default=STATUS_APPROVED, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    user = db.relationship("User", back_populates="comments")
    article = db.relationship("Article", back_populates="comments")

    def __repr__(self) -> str:
        return f"<Comment id={self.id} article={self.article_id} status={self.status}>"
