import io
from PIL import Image

from app.extensions import db
from app.models import Article, Category, User, WorkoutProgram
from tests.conftest import login_as


def _make_png_bytes():
    buf = io.BytesIO()
    Image.new("RGB", (40, 40), color=(220, 38, 38)).save(buf, format="PNG")
    buf.seek(0)
    return buf


def test_admin_article_crud_and_xss_sanitization(client, app):
    login_as(client, "admin@test.fit")
    with app.app_context():
        cat = Category.query.first()
        admin = User.query.filter_by(email="admin@test.fit").first()
        cat_id, admin_id = cat.id, admin.id

    # Create article with XSS payload in content
    res = client.post(
        "/admin/articles/new",
        data={
            "title": "Hypertrophy Masterclass",
            "slug": "hypertrophy-masterclass",
            "subtitle": "Grow faster",
            "category_id": cat_id,
            "author_id": admin_id,
            "description": "A comprehensive hypertrophy training breakdown.",
            "content": "<h2>Sets</h2><p>Train hard.</p><script>alert('xss')</script>",
            "reading_time": 6,
            "difficulty": "Intermediate",
            "target_muscle": "Chest",
            "status": "draft",
            "is_featured": True,
        },
        follow_redirects=True,
    )
    assert res.status_code == 200

    with app.app_context():
        art = Article.query.filter_by(slug="hypertrophy-masterclass").first()
        assert art is not None
        assert "<script>" not in art.content
        assert "<h2>Sets</h2>" in art.content
        art_id = art.id

    # Publish & Unpublish
    client.post(f"/admin/articles/{art_id}/publish", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Article, art_id).status == "published"

    client.post(f"/admin/articles/{art_id}/unpublish", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Article, art_id).status == "draft"

    # Delete
    client.post(f"/admin/articles/{art_id}/delete", follow_redirects=True)
    with app.app_context():
        assert db.session.get(Article, art_id) is None


def test_admin_image_upload_validation(client):
    login_as(client, "admin@test.fit")

    # Reject disguised executable / non-image
    bad_res = client.post(
        "/admin/upload-image",
        data={"image": (io.BytesIO(b"MZ-fake-executable"), "malware.png")},
        content_type="multipart/form-data",
    )
    assert bad_res.status_code == 400

    # Accept valid PNG image
    good_res = client.post(
        "/admin/upload-image",
        data={"image": (_make_png_bytes(), "valid.png")},
        content_type="multipart/form-data",
    )
    assert good_res.status_code == 200
    assert good_res.get_json()["url"].startswith("/static/uploads/articles/")


def test_admin_category_and_program_management(client, app):
    login_as(client, "admin@test.fit")

    client.post(
        "/admin/categories",
        data={"name": "Supplements", "description": "Creatine and whey"},
        follow_redirects=True,
    )
    client.post(
        "/admin/programs",
        data={
            "title": "Arnold Split",
            "description": "Classic 6-day high volume split for experienced lifters.",
            "duration": "8 Weeks",
            "difficulty": "Advanced",
            "target_muscles": "Full Body",
            "rating": 4.9,
        },
        follow_redirects=True,
    )

    with app.app_context():
        assert Category.query.filter_by(slug="supplements").first() is not None
        assert WorkoutProgram.query.filter_by(slug="arnold-split").first() is not None
