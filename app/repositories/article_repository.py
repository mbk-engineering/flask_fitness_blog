from datetime import datetime, timezone

from sqlalchemy import or_

from app.extensions import db
from app.models import Article, Category


class ArticleRepository:
    """Data-access layer for Article queries."""

    @staticmethod
    def _now_utc():
        return datetime.now(timezone.utc).replace(tzinfo=None)

    @classmethod
    def published_query(cls):
        now = cls._now_utc()
        return Article.query.filter(
            or_(
                Article.status == Article.STATUS_PUBLISHED,
                db.and_(
                    Article.status == Article.STATUS_SCHEDULED,
                    Article.published_at <= now,
                ),
            )
        )

    @classmethod
    def get_by_id(cls, article_id: int) -> Article | None:
        return db.session.get(Article, article_id)

    @classmethod
    def get_by_slug(cls, slug: str) -> Article | None:
        return Article.query.filter_by(slug=slug).first()

    @classmethod
    def get_published_by_slug(cls, slug: str) -> Article | None:
        return cls.published_query().filter(Article.slug == slug).first()

    @classmethod
    def get_featured(cls, limit: int = 4) -> list[Article]:
        return (
            cls.published_query()
            .filter(Article.is_featured.is_(True))
            .order_by(Article.published_at.desc(), Article.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def get_by_category_slug(cls, category_slug: str, limit: int = 6) -> list[Article]:
        return (
            cls.published_query()
            .join(Category)
            .filter(Category.slug == category_slug)
            .order_by(Article.published_at.desc(), Article.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def get_recent_published(cls, limit: int = 6) -> list[Article]:
        return (
            cls.published_query()
            .order_by(Article.published_at.desc(), Article.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def get_related(cls, article: Article, limit: int = 3) -> list[Article]:
        return (
            cls.published_query()
            .filter(Article.category_id == article.category_id, Article.id != article.id)
            .order_by(Article.published_at.desc(), Article.created_at.desc())
            .limit(limit)
            .all()
        )

    @classmethod
    def search_published(cls, query_text: str):
        pattern = f"%{query_text.strip()}%"
        return (
            cls.published_query()
            .filter(
                or_(
                    Article.title.ilike(pattern),
                    Article.subtitle.ilike(pattern),
                    Article.description.ilike(pattern),
                    Article.target_muscle.ilike(pattern),
                )
            )
            .order_by(Article.published_at.desc(), Article.created_at.desc())
        )

    @classmethod
    def admin_filter(cls, search: str = "", category_id: int | None = None, status: str = ""):
        query = Article.query
        if search:
            pattern = f"%{search.strip()}%"
            query = query.filter(or_(Article.title.ilike(pattern), Article.slug.ilike(pattern)))
        if category_id:
            query = query.filter(Article.category_id == category_id)
        if status and status in Article.VALID_STATUSES:
            query = query.filter(Article.status == status)
        return query.order_by(Article.updated_at.desc())
