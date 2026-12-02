from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Rating


class RatingService:
    """Business logic for article ratings (one rating per user per article)."""

    @staticmethod
    def get_user_rating(user_id: int, article_id: int) -> Rating | None:
        return Rating.query.filter_by(user_id=user_id, article_id=article_id).first()

    @classmethod
    def submit_rating(cls, user_id: int, article_id: int, score: int) -> tuple[bool, str]:
        if not isinstance(score, int) or score < 1 or score > 5:
            return False, "Rating score must be between 1 and 5."

        existing = cls.get_user_rating(user_id, article_id)
        if existing is not None:
            return False, "You have already rated this article."

        rating = Rating(user_id=user_id, article_id=article_id, score=score)
        db.session.add(rating)
        try:
            db.session.commit()
            return True, "Thank you for rating this article!"
        except IntegrityError:
            db.session.rollback()
            return False, "You have already rated this article."
