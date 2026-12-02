from urllib.parse import urljoin, urlparse

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.extensions import limiter
from app.forms.auth_forms import LoginForm, ProfileForm, RegisterForm
from app.services.auth_service import AuthService
from app.services.image_service import ImageService

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def _is_safe_redirect_url(target: str | None) -> bool:
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc


@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("10 per minute")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        user, error = AuthService.register_user(
            username=form.username.data,
            email=form.email.data,
            password=form.password.data,
        )
        if error:
            flash(error, "error")
        else:
            login_user(user)
            flash("Account created successfully! Welcome to IronForge Editorial.", "success")
            return redirect(url_for("main.index"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("15 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard" if current_user.is_admin else "main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user, error = AuthService.authenticate(form.email.data, form.password.data)
        if error:
            flash(error, "error")
        else:
            login_user(user, remember=form.remember.data)
            flash(f"Welcome back, {user.username}.", "success")
            next_page = request.args.get("next")
            if _is_safe_redirect_url(next_page):
                return redirect(next_page)
            return redirect(url_for("admin.dashboard" if user.is_admin else "main.index"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        new_image_path = None
        if form.profile_image.data and form.profile_image.data.filename:
            new_image_path, img_error = ImageService.save_image(form.profile_image.data, subfolder="profiles")
            if img_error:
                flash(img_error, "error")
                return render_template("auth/profile.html", form=form)
            if current_user.profile_image and current_user.profile_image.startswith("/static/uploads/"):
                ImageService.delete_image(current_user.profile_image)

        ok, err = AuthService.update_profile(
            current_user,
            username=form.username.data,
            bio=form.bio.data,
            profile_image=new_image_path,
        )
        if not ok:
            flash(err, "error")
        else:
            flash("Profile updated successfully.", "success")
            return redirect(url_for("auth.profile"))

    return render_template("auth/profile.html", form=form)
