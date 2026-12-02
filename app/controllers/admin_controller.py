import json
import os

from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from app.decorators.permissions import admin_required
from app.extensions import db
from app.forms.admin_forms import CategoryForm, WorkoutProgramForm
from app.forms.article_forms import ArticleForm
from app.models import Article, Category, Comment, Newsletter, Rating, Role, User, WorkoutProgram
from app.repositories.article_repository import ArticleRepository
from app.repositories.category_repository import CategoryRepository
from app.services.article_service import ArticleService
from app.services.image_service import ImageService
from app.services.user_service import UserService

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _populate_article_form_choices(form: ArticleForm) -> None:
    categories = CategoryRepository.get_all()
    users = User.query.order_by(User.username.asc()).all()
    form.category_id.choices = [(c.id, c.name) for c in categories]
    form.author_id.choices = [(u.id, u.username) for u in users]


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    stats = {
        "total_articles": Article.query.count(),
        "published_articles": Article.query.filter_by(status=Article.STATUS_PUBLISHED).count(),
        "draft_articles": Article.query.filter_by(status=Article.STATUS_DRAFT).count(),
        "scheduled_articles": Article.query.filter_by(status=Article.STATUS_SCHEDULED).count(),
        "total_users": User.query.count(),
        "total_comments": Comment.query.count(),
        "total_ratings": Rating.query.count(),
        "total_programs": WorkoutProgram.query.count(),
        "total_subscribers": Newsletter.query.filter_by(is_active=True).count(),
    }
    recent_articles = Article.query.order_by(Article.updated_at.desc()).limit(6).all()
    recent_comments = Comment.query.order_by(Comment.created_at.desc()).limit(6).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_articles=recent_articles,
        recent_comments=recent_comments,
        recent_users=recent_users,
    )


@admin_bp.route("/articles")
@admin_required
def articles_list():
    search = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", type=int)
    status = request.args.get("status", "").strip()
    page = request.args.get("page", 1, type=int)

    pagination = ArticleRepository.admin_filter(
        search=search,
        category_id=category_id,
        status=status,
    ).paginate(page=page, per_page=12, error_out=False)

    categories = CategoryRepository.get_all()
    return render_template(
        "admin/articles.html",
        pagination=pagination,
        categories=categories,
        search=search,
        selected_category=category_id,
        selected_status=status,
    )


@admin_bp.route("/articles/new", methods=["GET", "POST"])
@admin_required
def article_create():
    form = ArticleForm()
    _populate_article_form_choices(form)
    if request.method == "GET":
        form.author_id.data = current_user.id

    if form.validate_on_submit():
        featured_path = None
        if form.featured_image.data and form.featured_image.data.filename:
            featured_path, err = ImageService.save_image(form.featured_image.data, subfolder="articles")
            if err:
                flash(err, "error")
                return render_template("admin/article_form.html", form=form, article=None, mode="create")

        extra_paths = []
        for file_item in form.additional_images.data or []:
            if file_item and file_item.filename:
                p, err = ImageService.save_image(file_item, subfolder="articles")
                if err:
                    flash(err, "error")
                    return render_template("admin/article_form.html", form=form, article=None, mode="create")
                if p:
                    extra_paths.append(p)

        data = {
            "title": form.title.data,
            "slug": form.slug.data,
            "subtitle": form.subtitle.data,
            "category_id": form.category_id.data,
            "author_id": form.author_id.data,
            "description": form.description.data,
            "content": form.content.data,
            "featured_image": featured_path or "/static/images/workout-chest.jpg",
            "additional_images": extra_paths,
            "published_at": form.published_at.data,
            "reading_time": form.reading_time.data,
            "difficulty": form.difficulty.data,
            "target_muscle": form.target_muscle.data,
            "seo_title": form.seo_title.data,
            "seo_description": form.seo_description.data,
            "status": form.status.data,
            "is_featured": form.is_featured.data,
        }
        article = ArticleService.create_article(data, author_id=current_user.id)
        flash(f"Article '{article.title}' created successfully.", "success")
        return redirect(url_for("admin.articles_list"))

    return render_template("admin/article_form.html", form=form, article=None, mode="create")


@admin_bp.route("/articles/<int:article_id>/edit", methods=["GET", "POST"])
@admin_required
def article_edit(article_id: int):
    article = ArticleRepository.get_by_id(article_id)
    if article is None:
        abort(404)

    form = ArticleForm(obj=article)
    _populate_article_form_choices(form)

    if form.validate_on_submit():
        featured_path = None
        if form.featured_image.data and form.featured_image.data.filename:
            featured_path, err = ImageService.save_image(form.featured_image.data, subfolder="articles")
            if err:
                flash(err, "error")
                return render_template("admin/article_form.html", form=form, article=article, mode="edit")
            if article.featured_image and article.featured_image.startswith("/static/uploads/"):
                ImageService.delete_image(article.featured_image)

        existing_extras = article.extra_images_list
        if request.form.get("clear_extra_images") == "1":
            for old_img in existing_extras:
                ImageService.delete_image(old_img)
            existing_extras = []

        for file_item in form.additional_images.data or []:
            if file_item and file_item.filename:
                p, err = ImageService.save_image(file_item, subfolder="articles")
                if err:
                    flash(err, "error")
                    return render_template("admin/article_form.html", form=form, article=article, mode="edit")
                if p:
                    existing_extras.append(p)

        data = {
            "title": form.title.data,
            "slug": form.slug.data,
            "subtitle": form.subtitle.data,
            "category_id": form.category_id.data,
            "author_id": form.author_id.data,
            "description": form.description.data,
            "content": form.content.data,
            "featured_image": featured_path,
            "additional_images": json.dumps(existing_extras),
            "published_at": form.published_at.data,
            "reading_time": form.reading_time.data,
            "difficulty": form.difficulty.data,
            "target_muscle": form.target_muscle.data,
            "seo_title": form.seo_title.data,
            "seo_description": form.seo_description.data,
            "status": form.status.data,
            "is_featured": form.is_featured.data,
        }
        ArticleService.update_article(article, data)
        flash(f"Article '{article.title}' updated.", "success")
        return redirect(url_for("admin.articles_list"))

    return render_template("admin/article_form.html", form=form, article=article, mode="edit")


@admin_bp.route("/articles/<int:article_id>/delete", methods=["POST"])
@admin_required
def article_delete(article_id: int):
    article = ArticleRepository.get_by_id(article_id)
    if article is None:
        abort(404)
    title = article.title
    if article.featured_image and article.featured_image.startswith("/static/uploads/"):
        ImageService.delete_image(article.featured_image)
    for img in article.extra_images_list:
        ImageService.delete_image(img)
    ArticleService.delete_article(article)
    flash(f"Article '{title}' deleted.", "info")
    return redirect(url_for("admin.articles_list"))


@admin_bp.route("/articles/<int:article_id>/publish", methods=["POST"])
@admin_required
def article_publish(article_id: int):
    article = ArticleRepository.get_by_id(article_id)
    if article is None:
        abort(404)
    ArticleService.publish_article(article)
    flash(f"Article '{article.title}' is now published.", "success")
    return redirect(url_for("admin.articles_list"))


@admin_bp.route("/articles/<int:article_id>/unpublish", methods=["POST"])
@admin_required
def article_unpublish(article_id: int):
    article = ArticleRepository.get_by_id(article_id)
    if article is None:
        abort(404)
    ArticleService.unpublish_article(article)
    flash(f"Article '{article.title}' reverted to draft.", "info")
    return redirect(url_for("admin.articles_list"))


@admin_bp.route("/articles/<int:article_id>/preview")
@admin_required
def article_preview(article_id: int):
    article = ArticleRepository.get_by_id(article_id)
    if article is None:
        abort(404)
    return redirect(url_for("article.detail", slug=article.slug))


@admin_bp.route("/upload-image", methods=["POST"])
@admin_required
def upload_inline_image():
    file_storage = request.files.get("image")
    path, err = ImageService.save_image(file_storage, subfolder="articles")
    if err or not path:
        return jsonify({"error": err or "No image uploaded."}), 400
    return jsonify({"url": path}), 200


@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories_manage():
    form = CategoryForm()
    if form.validate_on_submit():
        slug = ArticleService.slugify(form.slug.data or form.name.data)
        if Category.query.filter((Category.name == form.name.data.strip()) | (Category.slug == slug)).first():
            flash("A category with that name or slug already exists.", "error")
        else:
            cat = Category(
                name=form.name.data.strip(),
                slug=slug,
                description=(form.description.data or "").strip() or None,
            )
            db.session.add(cat)
            db.session.commit()
            flash(f"Category '{cat.name}' created.", "success")
            return redirect(url_for("admin.categories_manage"))

    categories = CategoryRepository.get_all()
    return render_template("admin/categories.html", form=form, categories=categories)


@admin_bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@admin_required
def category_delete(category_id: int):
    cat = CategoryRepository.get_by_id(category_id)
    if cat is None:
        abort(404)
    if cat.articles.count() > 0:
        flash("Cannot delete a category that still has articles.", "error")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash(f"Category '{cat.name}' deleted.", "info")
    return redirect(url_for("admin.categories_manage"))


@admin_bp.route("/programs", methods=["GET", "POST"])
@admin_required
def programs_manage():
    form = WorkoutProgramForm()
    if form.validate_on_submit():
        image_path = "/static/images/program-ppl.jpg"
        if form.image.data and form.image.data.filename:
            saved, err = ImageService.save_image(form.image.data, subfolder="programs")
            if err:
                flash(err, "error")
                return redirect(url_for("admin.programs_manage"))
            if saved:
                image_path = saved

        base_slug = ArticleService.slugify(form.title.data)
        slug = base_slug
        counter = 1
        while WorkoutProgram.query.filter_by(slug=slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1

        prog = WorkoutProgram(
            title=form.title.data.strip(),
            slug=slug,
            description=form.description.data.strip(),
            duration=form.duration.data.strip(),
            difficulty=form.difficulty.data,
            target_muscles=form.target_muscles.data.strip(),
            rating=form.rating.data,
            image=image_path,
        )
        db.session.add(prog)
        db.session.commit()
        flash(f"Program '{prog.title}' created.", "success")
        return redirect(url_for("admin.programs_manage"))

    programs = WorkoutProgram.query.order_by(WorkoutProgram.created_at.desc()).all()
    return render_template("admin/programs.html", form=form, programs=programs)


@admin_bp.route("/programs/<int:program_id>/edit", methods=["GET", "POST"])
@admin_required
def program_edit(program_id: int):
    prog = db.session.get(WorkoutProgram, program_id)
    if prog is None:
        abort(404)
    form = WorkoutProgramForm(obj=prog)
    if form.validate_on_submit():
        if form.image.data and form.image.data.filename:
            saved, err = ImageService.save_image(form.image.data, subfolder="programs")
            if err:
                flash(err, "error")
                return render_template("admin/program_edit.html", form=form, program=prog)
            if prog.image and prog.image.startswith("/static/uploads/"):
                ImageService.delete_image(prog.image)
            prog.image = saved

        prog.title = form.title.data.strip()
        prog.description = form.description.data.strip()
        prog.duration = form.duration.data.strip()
        prog.difficulty = form.difficulty.data
        prog.target_muscles = form.target_muscles.data.strip()
        prog.rating = form.rating.data
        db.session.commit()
        flash(f"Program '{prog.title}' updated.", "success")
        return redirect(url_for("admin.programs_manage"))

    return render_template("admin/program_edit.html", form=form, program=prog)


@admin_bp.route("/programs/<int:program_id>/delete", methods=["POST"])
@admin_required
def program_delete(program_id: int):
    prog = db.session.get(WorkoutProgram, program_id)
    if prog is None:
        abort(404)
    if prog.image and prog.image.startswith("/static/uploads/"):
        ImageService.delete_image(prog.image)
    db.session.delete(prog)
    db.session.commit()
    flash(f"Program '{prog.title}' deleted.", "info")
    return redirect(url_for("admin.programs_manage"))


@admin_bp.route("/users")
@admin_required
def users_manage():
    users = User.query.order_by(User.created_at.desc()).all()
    roles = Role.query.all()
    return render_template("admin/users.html", users=users, roles=roles)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def user_toggle_active(user_id: int):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)
    ok, msg = UserService.toggle_active(user, current_user.id)
    flash(msg, "success" if ok else "error")
    return redirect(url_for("admin.users_manage"))


@admin_bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def user_change_role(user_id: int):
    user = db.session.get(User, user_id)
    if user is None:
        abort(404)
    role_name = request.form.get("role_name", "user")
    ok, msg = UserService.change_role(user, role_name, current_user.id)
    flash(msg, "success" if ok else "error")
    return redirect(url_for("admin.users_manage"))


@admin_bp.route("/comments")
@admin_required
def comments_manage():
    status_filter = request.args.get("status", "").strip()
    query = Comment.query
    if status_filter in Comment.VALID_STATUSES:
        query = query.filter_by(status=status_filter)
    comments = query.order_by(Comment.created_at.desc()).all()
    return render_template("admin/comments.html", comments=comments, selected_status=status_filter)


@admin_bp.route("/comments/<int:comment_id>/moderate", methods=["POST"])
@admin_required
def comment_moderate(comment_id: int):
    comment = db.session.get(Comment, comment_id)
    if comment is None:
        abort(404)
    new_status = request.form.get("status", Comment.STATUS_APPROVED)
    if new_status in Comment.VALID_STATUSES:
        comment.status = new_status
        db.session.commit()
        flash(f"Comment #{comment.id} marked as {new_status}.", "success")
    return redirect(url_for("admin.comments_manage"))


@admin_bp.route("/comments/<int:comment_id>/delete", methods=["POST"])
@admin_required
def comment_delete(comment_id: int):
    comment = db.session.get(Comment, comment_id)
    if comment is None:
        abort(404)
    db.session.delete(comment)
    db.session.commit()
    flash("Comment deleted.", "info")
    return redirect(url_for("admin.comments_manage"))


@admin_bp.route("/ratings")
@admin_required
def ratings_manage():
    ratings = Rating.query.order_by(Rating.created_at.desc()).all()
    articles = Article.query.order_by(Article.title.asc()).all()
    return render_template("admin/ratings.html", ratings=ratings, articles=articles)


@admin_bp.route("/images")
@admin_required
def images_manage():
    upload_root = current_app.config["UPLOAD_FOLDER"]
    images = []
    if os.path.isdir(upload_root):
        for root, _dirs, files in os.walk(upload_root):
            for fname in sorted(files):
                if fname.startswith("."):
                    continue
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, upload_root).replace("\\", "/")
                images.append({
                    "name": fname,
                    "url": f"/static/uploads/{rel}",
                    "size_kb": round(os.path.getsize(full) / 1024, 1),
                })
    return render_template("admin/images.html", images=images)


@admin_bp.route("/images/delete", methods=["POST"])
@admin_required
def image_delete():
    image_url = request.form.get("image_url", "")
    if ImageService.delete_image(image_url):
        flash("Image deleted from server.", "info")
    else:
        flash("Could not delete image.", "error")
    return redirect(url_for("admin.images_manage"))


@admin_bp.route("/newsletter")
@admin_required
def newsletter_manage():
    subscribers = Newsletter.query.order_by(Newsletter.subscribed_at.desc()).all()
    return render_template("admin/newsletter.html", subscribers=subscribers)


@admin_bp.route("/newsletter/<int:sub_id>/delete", methods=["POST"])
@admin_required
def newsletter_delete(sub_id: int):
    sub = db.session.get(Newsletter, sub_id)
    if sub is None:
        abort(404)
    db.session.delete(sub)
    db.session.commit()
    flash(f"Subscriber '{sub.email}' removed.", "info")
    return redirect(url_for("admin.newsletter_manage"))
