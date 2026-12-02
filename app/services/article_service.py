import json
import re
from datetime import datetime, timezone

import bleach

from app.extensions import db
from app.models import Article
from app.repositories.article_repository import ArticleRepository

ALLOWED_HTML_TAGS = [
    "p", "br", "hr",
    "h2", "h3", "h4",
    "strong", "b", "em", "i", "u",
    "ul", "ol", "li",
    "blockquote", "pre", "code",
    "a", "img", "figure", "figcaption",
]

ALLOWED_HTML_ATTRS = {
    "a": ["href", "title", "target", "rel"],
    "img": ["src", "alt", "title", "class"],
    "figure": ["class"],
    "figcaption": ["class"],
}


class ArticleService:
    """Business logic for creating, sanitizing, publishing, and managing articles."""

    @staticmethod
    def slugify(text: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", text.lower().strip()).strip("-")
        return slug or "article"

    @classmethod
    def ensure_unique_slug(cls, raw_slug: str, exclude_id: int | None = None) -> str:
        base = cls.slugify(raw_slug)
        candidate = base
        counter = 1
        while True:
            existing = ArticleRepository.get_by_slug(candidate)
            if existing is None or existing.id == exclude_id:
                return candidate
            candidate = f"{base}-{counter}"
            counter += 1

    @staticmethod
    def sanitize_html(raw_html: str) -> str:
        return bleach.clean(
            raw_html or "",
            tags=ALLOWED_HTML_TAGS,
            attributes=ALLOWED_HTML_ATTRS,
            protocols=["http", "https", "mailto"],
            strip=True,
        )

    @classmethod
    def create_article(cls, data: dict, author_id: int) -> Article:
        raw_slug = data.get("slug") or data["title"]
        slug = cls.ensure_unique_slug(raw_slug)
        status = data.get("status", Article.STATUS_DRAFT)
        published_at = data.get("published_at")
        if status == Article.STATUS_PUBLISHED and published_at is None:
            published_at = datetime.now(timezone.utc).replace(tzinfo=None)

        extra_images = data.get("additional_images")
        if isinstance(extra_images, list):
            extra_images = json.dumps(extra_images)

        article = Article(
            title=data["title"].strip(),
            slug=slug,
            subtitle=(data.get("subtitle") or "").strip() or None,
            description=data["description"].strip(),
            content=cls.sanitize_html(data["content"]),
            featured_image=data.get("featured_image"),
            additional_images=extra_images,
            author_id=data.get("author_id") or author_id,
            category_id=int(data["category_id"]),
            status=status,
            is_featured=bool(data.get("is_featured", False)),
            reading_time=int(data.get("reading_time") or 5),
            difficulty=data.get("difficulty", "Intermediate"),
            target_muscle=data.get("target_muscle", "Full Body").strip(),
            published_at=published_at,
            seo_title=(data.get("seo_title") or "").strip() or None,
            seo_description=(data.get("seo_description") or "").strip() or None,
        )
        db.session.add(article)
        db.session.commit()
        return article

    @classmethod
    def update_article(cls, article: Article, data: dict) -> Article:
        raw_slug = data.get("slug") or data["title"]
        article.title = data["title"].strip()
        article.slug = cls.ensure_unique_slug(raw_slug, exclude_id=article.id)
        article.subtitle = (data.get("subtitle") or "").strip() or None
        article.description = data["description"].strip()
        article.content = cls.sanitize_html(data["content"])

        if data.get("featured_image"):
            article.featured_image = data["featured_image"]
        if "additional_images" in data and data["additional_images"] is not None:
            extra = data["additional_images"]
            article.additional_images = json.dumps(extra) if isinstance(extra, list) else extra

        if data.get("author_id"):
            article.author_id = int(data["author_id"])
        article.category_id = int(data["category_id"])
        article.status = data.get("status", article.status)
        article.is_featured = bool(data.get("is_featured", False))
        article.reading_time = int(data.get("reading_time") or 5)
        article.difficulty = data.get("difficulty", article.difficulty)
        article.target_muscle = data.get("target_muscle", article.target_muscle).strip()
        article.seo_title = (data.get("seo_title") or "").strip() or None
        article.seo_description = (data.get("seo_description") or "").strip() or None

        if data.get("published_at") is not None:
            article.published_at = data["published_at"]
        elif article.status == Article.STATUS_PUBLISHED and article.published_at is None:
            article.published_at = datetime.now(timezone.utc).replace(tzinfo=None)

        db.session.commit()
        return article

    @staticmethod
    def publish_article(article: Article) -> Article:
        article.status = Article.STATUS_PUBLISHED
        if article.published_at is None:
            article.published_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.commit()
        return article

    @staticmethod
    def unpublish_article(article: Article) -> Article:
        article.status = Article.STATUS_DRAFT
        db.session.commit()
        return article

    @staticmethod
    def delete_article(article: Article) -> None:
        db.session.delete(article)
        db.session.commit()
