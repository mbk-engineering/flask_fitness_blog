from flask import Blueprint, abort, flash, redirect, url_for
from flask_login import current_user, login_required

from app.forms.comment_forms import RatingForm
from app.repositories.article_repository import ArticleRepository
from app.services.rating_service import RatingService

rating_bp = Blueprint("rating", __name__, url_prefix="/articles")


@rating_bp.route("/<int:article_id>/rate", methods=["POST"])
@login_required
def submit_rating(article_id: int):
    article = ArticleRepository.get_by_id(article_id)
    if article is None or not article.is_publicly_visible:
        abort(404)

    form = RatingForm()
    if form.validate_on_submit():
        ok, message = RatingService.submit_rating(current_user.id, article.id, form.score.data)
        flash(message, "success" if ok else "warning")
    else:
        flash("Please select a valid rating between 1 and 5 stars.", "error")

    return redirect(url_for("article.detail", slug=article.slug) + "#article-rating")
