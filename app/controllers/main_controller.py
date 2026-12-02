from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import text

from app.extensions import db
from app.forms.comment_forms import NewsletterForm
from app.models import Newsletter, WorkoutProgram
from app.repositories.article_repository import ArticleRepository
from app.repositories.category_repository import CategoryRepository

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured_articles = ArticleRepository.get_featured(limit=4)
    workout_articles = ArticleRepository.get_by_category_slug("workouts", limit=6)
    fitness_updates = ArticleRepository.get_recent_published(limit=6)
    if not featured_articles:
        featured_articles = fitness_updates[:4]

    programs = WorkoutProgram.query.order_by(WorkoutProgram.rating.desc(), WorkoutProgram.created_at.desc()).limit(6).all()
    categories = CategoryRepository.get_all()
    newsletter_form = NewsletterForm()

    return render_template(
        "home/index.html",
        featured_articles=featured_articles,
        workout_articles=workout_articles,
        fitness_updates=fitness_updates,
        programs=programs,
        categories=categories,
        newsletter_form=newsletter_form,
    )


@main_bp.route("/search")
def search():
    query = request.args.get("q", "").strip()
    page = request.args.get("page", 1, type=int)
    if query:
        pagination = ArticleRepository.search_published(query).paginate(page=page, per_page=9, error_out=False)
    else:
        pagination = ArticleRepository.published_query().order_by(None).paginate(page=page, per_page=9, error_out=False)
    return render_template("home/search.html", query=query, pagination=pagination)


@main_bp.route("/category/<slug>")
def category_view(slug: str):
    category = CategoryRepository.get_by_slug(slug)
    if category is None:
        flash("Category not found.", "warning")
        return redirect(url_for("main.index"))
    page = request.args.get("page", 1, type=int)
    pagination = (
        ArticleRepository.published_query()
        .filter_by(category_id=category.id)
        .order_by(ArticleRepository.published_query().column_descriptions[0]["entity"].published_at.desc())
        .paginate(page=page, per_page=9, error_out=False)
    )
    return render_template("home/category.html", category=category, pagination=pagination)


@main_bp.route("/programs/<slug>")
def program_detail(slug: str):
    program = WorkoutProgram.query.filter_by(slug=slug).first_or_404()
    related_workouts = ArticleRepository.get_by_category_slug("workouts", limit=3)
    return render_template("home/program_detail.html", program=program, related_workouts=related_workouts)


@main_bp.route("/newsletter/subscribe", methods=["POST"])
def newsletter_subscribe():
    form = NewsletterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        existing = Newsletter.query.filter_by(email=email).first()
        if existing:
            if not existing.is_active:
                existing.is_active = True
                db.session.commit()
                flash("Welcome back! Your newsletter subscription has been reactivated.", "success")
            else:
                flash("You are already subscribed to our weekly training brief.", "info")
        else:
            db.session.add(Newsletter(email=email, is_active=True))
            db.session.commit()
            flash("Successfully subscribed to the IronForge Weekly Brief!", "success")
    else:
        flash("Please enter a valid email address.", "error")
    return redirect(url_for("main.index") + "#newsletter")


@main_bp.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        posts_count = ArticleRepository.published_query().count()
        return {"status": "ok", "database": "connected", "articles_count": posts_count}, 200
    except Exception:
        return {"status": "error", "database": "disconnected"}, 500
