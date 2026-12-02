from flask import Blueprint, abort, render_template
from flask_login import current_user

from app.forms.comment_forms import CommentForm, RatingForm
from app.models import Comment
from app.repositories.article_repository import ArticleRepository
from app.services.rating_service import RatingService

article_bp = Blueprint("article", __name__, url_prefix="/articles")


@article_bp.route("/<slug>")
def detail(slug: str):
    article = ArticleRepository.get_by_slug(slug)
    if article is None:
        abort(404)

    is_admin = current_user.is_authenticated and current_user.is_admin
    if not article.is_publicly_visible and not is_admin:
        abort(404)

    related_articles = ArticleRepository.get_related(article, limit=3)
    approved_comments = (
        article.comments.filter_by(status=Comment.STATUS_APPROVED)
        .order_by(Comment.created_at.desc())
        .all()
    )
    user_rating = None
    if current_user.is_authenticated:
        user_rating = RatingService.get_user_rating(current_user.id, article.id)

    comment_form = CommentForm()
    rating_form = RatingForm()

    return render_template(
        "articles/detail.html",
        article=article,
        related_articles=related_articles,
        comments=approved_comments,
        user_rating=user_rating,
        comment_form=comment_form,
        rating_form=rating_form,
    )
