from datetime import datetime, timezone

from app.extensions import db


class Rating(db.Model):
    """User rating (1-5) for an article, restricted to one per user per article."""

    __tablename__ = "ratings"
    __table_args__ = (
        db.UniqueConstraint("user_id", "article_id", name="uq_rating_user_article"),
        db.CheckConstraint("score >= 1 AND score <= 5", name="ck_rating_score_range"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    article_id = db.Column(db.Integer, db.ForeignKey("articles.id"), nullable=False, index=True)
    score = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    user = db.relationship("User", back_populates="ratings")
    article = db.relationship("Article", back_populates="ratings")

    def __repr__(self) -> str:
        return f"<Rating user={self.user_id} article={self.article_id} score={self.score}>"
