import os

from dotenv import load_dotenv
from flask import Flask, render_template, send_from_directory

from config import config_by_name
from app.extensions import csrf, db, limiter, login_manager, migrate


def create_app(config_name: str | None = None) -> Flask:
    """Flask application factory."""
    load_dotenv()

    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    cfg = config_by_name.get(env_name, config_by_name["development"])

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(cfg)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Register models for SQLAlchemy / Alembic discovery
    from app import models  # noqa: F401

    # Register blueprints
    from app.controllers.main_controller import main_bp
    from app.controllers.auth_controller import auth_bp
    from app.controllers.article_controller import article_bp
    from app.controllers.rating_controller import rating_bp
    from app.controllers.comment_controller import comment_bp
    from app.controllers.admin_controller import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(article_bp)
    app.register_blueprint(rating_bp)
    app.register_blueprint(comment_bp)
    app.register_blueprint(admin_bp)

    # Keep existing /static/uploads URLs while storing files on persistent storage.
    @app.get("/static/uploads/<path:filename>")
    def uploaded_file(filename: str):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    # Register CLI commands
    from app.cli import register_cli
    register_cli(app)

    # Global template context
    @app.context_processor
    def inject_globals():
        from app.repositories.category_repository import CategoryRepository
        try:
            nav_categories = CategoryRepository.get_all()
        except Exception:
            nav_categories = []
        return {"nav_categories": nav_categories}

    # Security headers
    @app.after_request
    def set_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    # Error handlers
    @app.errorhandler(403)
    def forbidden(_err):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_err):
        return render_template("errors/404.html"), 404

    @app.errorhandler(429)
    def rate_limited(_err):
        return render_template("errors/429.html"), 429

    @app.errorhandler(500)
    def server_error(_err):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    return app
