import json
from datetime import datetime, timezone

from app.extensions import db


class Article(db.Model):
    """Fitness & bodybuilding editorial article."""

    __tablename__ = "articles"

    STATUS_DRAFT = "draft"
    STATUS_PUBLISHED = "published"
    STATUS_SCHEDULED = "scheduled"
    VALID_STATUSES = (STATUS_DRAFT, STATUS_PUBLISHED, STATUS_SCHEDULED)

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False, index=True)
    subtitle = db.Column(db.String(280), nullable=True)
    description = db.Column(db.Text, nullable=False)
    content = db.Column(db.Text, nullable=False)
    featured_image = db.Column(db.String(255), nullable=True)
    additional_images = db.Column(db.Text, nullable=True)  # JSON array of image URLs/paths

    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True)

    status = db.Column(db.String(20), default=STATUS_DRAFT, nullable=False, index=True)
    is_featured = db.Column(db.Boolean, default=False, nullable=False, index=True)
    reading_time = db.Column(db.Integer, default=5, nullable=False)
    difficulty = db.Column(db.String(32), default="Intermediate", nullable=False)
    target_muscle = db.Column(db.String(64), default="Full Body", nullable=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    published_at = db.Column(db.DateTime, nullable=True, index=True)

    seo_title = db.Column(db.String(180), nullable=True)
    seo_description = db.Column(db.String(300), nullable=True)

    author = db.relationship("User", back_populates="articles")
    category = db.relationship("Category", back_populates="articles")
    ratings = db.relationship("Rating", back_populates="article", cascade="all, delete-orphan", lazy="dynamic")
    comments = db.relationship("Comment", back_populates="article", cascade="all, delete-orphan", lazy="dynamic")

    @property
    def is_publicly_visible(self) -> bool:
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        if self.status == self.STATUS_PUBLISHED:
            return True
        if self.status == self.STATUS_SCHEDULED and self.published_at is not None:
            pub = self.published_at.replace(tzinfo=None) if self.published_at.tzinfo else self.published_at
            return pub <= now
        return False

    @property
    def average_rating(self) -> float:
        all_ratings = self.ratings.all()
        if not all_ratings:
            return 0.0
        return round(sum(r.score for r in all_ratings) / len(all_ratings), 1)

    @property
    def ratings_count(self) -> int:
        return self.ratings.count()

    @property
    def approved_comments_count(self) -> int:
        return self.comments.filter_by(status="approved").count()

    @property
    def extra_images_list(self) -> list[str]:
        if not self.additional_images:
            return []
        try:
            data = json.loads(self.additional_images)
            return data if isinstance(data, list) else []
        except (ValueError, TypeError):
            return [img.strip() for img in self.additional_images.split(",") if img.strip()]

    def __repr__(self) -> str:
        return f"<Article {self.slug}>"
