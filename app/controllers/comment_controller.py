from flask import Blueprint, abort, flash, redirect, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.forms.comment_forms import CommentForm
from app.models import Comment
from app.repositories.article_repository import ArticleRepository

comment_bp = Blueprint("comment", __name__)


@comment_bp.route("/articles/<int:article_id>/comments", methods=["POST"])
@login_required
def create_comment(article_id: int):
    article = ArticleRepository.get_by_id(article_id)
    if article is None or not article.is_publicly_visible:
        abort(404)

    form = CommentForm()
    if form.validate_on_submit():
        comment = Comment(
            user_id=current_user.id,
            article_id=article.id,
            content=form.content.data.strip(),
            status=Comment.STATUS_APPROVED,
        )
        db.session.add(comment)
        db.session.commit()
        flash("Your comment has been posted.", "success")
    else:
        flash("Comment cannot be empty and must be under 1500 characters.", "error")

    return redirect(url_for("article.detail", slug=article.slug) + "#comments")


@comment_bp.route("/comments/<int:comment_id>/edit", methods=["POST"])
@login_required
def edit_comment(comment_id: int):
    comment = db.session.get(Comment, comment_id)
    if comment is None:
        abort(404)
    if comment.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    new_content = request.form.get("content", "").strip()
    if not new_content or len(new_content) > 1500:
        flash("Comment must be between 1 and 1500 characters.", "error")
    else:
        comment.content = new_content
        db.session.commit()
        flash("Comment updated.", "success")

    return redirect(url_for("article.detail", slug=comment.article.slug) + "#comments")


@comment_bp.route("/comments/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id: int):
    comment = db.session.get(Comment, comment_id)
    if comment is None:
        abort(404)
    if comment.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    slug = comment.article.slug
    db.session.delete(comment)
    db.session.commit()
    flash("Comment deleted.", "info")
    return redirect(url_for("article.detail", slug=slug) + "#comments")
