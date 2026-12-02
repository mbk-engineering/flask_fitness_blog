from app.extensions import db
from app.models import Article, Category, User
from tests.conftest import login_as


def _create_sample_article(app, status=Article.STATUS_PUBLISHED, slug="sample-workout"):
    with app.app_context():
        admin = User.query.filter_by(email="admin@test.fit").first()
        cat = Category.query.first()
        art = Article(
            title="Sample Workout",
            slug=slug,
            description="Detailed chest hypertrophy workout guide.",
            content="<p>Bench press 4 sets of 8 reps.</p>",
            author_id=admin.id,
            category_id=cat.id,
            status=status,
        )
        db.session.add(art)
        db.session.commit()
        return art.id


def test_anonymous_cannot_access_admin(client):
    res = client.get("/admin/dashboard")
    assert res.status_code == 302
    assert "/auth/login" in res.headers["Location"]


def test_regular_user_blocked_from_admin_routes(client, app):
    art_id = _create_sample_article(app)
    login_as(client, "user@test.fit")

    assert client.get("/admin/dashboard").status_code == 403
    assert client.get("/admin/articles/new").status_code == 403
    assert client.post("/admin/articles/new", data={"title": "Hack"}).status_code == 403
    assert client.post(f"/admin/articles/{art_id}/edit", data={"title": "Hack"}).status_code == 403
    assert client.post(f"/admin/articles/{art_id}/delete").status_code == 403


def test_draft_not_publicly_accessible_but_published_is(client, app):
    _create_sample_article(app, status=Article.STATUS_DRAFT, slug="secret-draft")
    _create_sample_article(app, status=Article.STATUS_PUBLISHED, slug="public-guide")

    assert client.get("/articles/secret-draft").status_code == 404
    assert client.get("/articles/public-guide").status_code == 200

    # Regular user still cannot view draft
    login_as(client, "user@test.fit")
    assert client.get("/articles/secret-draft").status_code == 404

    # Admin can preview draft
    client.post("/auth/logout")
    login_as(client, "admin@test.fit")
    assert client.get("/articles/secret-draft").status_code == 200
