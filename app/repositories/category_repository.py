from app.extensions import db
from app.models import Category


class CategoryRepository:
    """Data-access layer for Category queries."""

    @staticmethod
    def get_all() -> list[Category]:
        return Category.query.order_by(Category.name.asc()).all()

    @staticmethod
    def get_by_id(category_id: int) -> Category | None:
        return db.session.get(Category, category_id)

    @staticmethod
    def get_by_slug(slug: str) -> Category | None:
        return Category.query.filter_by(slug=slug).first()
