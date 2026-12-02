from app.extensions import db
from app.models import Article, Category, Comment, Newsletter, User
from tests.conftest import login_as


def _seed_published_article(app):
    with app.app_context():
        admin = User.query.filter_by(email="admin@test.fit").first()
        cat = Category.query.first()
        art = Article(
            title="Barbell Squat Guide",
            slug="barbell-squat-guide",
            description="Master squat depth and bracing.",
            content="<p>Squat deep and brace hard.</p>",
            author_id=admin.id,
            category_id=cat.id,
            status=Article.STATUS_PUBLISHED,
        )
        db.session.add(art)
        db.session.commit()
        return art.id


def test_ratings_duplicate_prevention_and_average(client, app):
    art_id = _seed_published_article(app)

    login_as(client, "user@test.fit")
    res1 = client.post(f"/articles/{art_id}/rate", data={"score": 5}, follow_redirects=True)
    assert b"Thank you for rating" in res1.data

    # Duplicate rating by same user blocked
    res2 = client.post(f"/articles/{art_id}/rate", data={"score": 2}, follow_redirects=True)
    assert b"already rated" in res2.data
    client.post("/auth/logout")

    # Second user rates 3 -> average should be (5 + 3) / 2 = 4.0
    login_as(client, "other@test.fit")
    client.post(f"/articles/{art_id}/rate", data={"score": 3}, follow_redirects=True)

    with app.app_context():
        art = db.session.get(Article, art_id)
        assert art.ratings_count == 2
        assert art.average_rating == 4.0


def test_comments_create_ownership_and_moderation(client, app):
    art_id = _seed_published_article(app)

    login_as(client, "user@test.fit")
    res = client.post(
        f"/articles/{art_id}/comments",
        data={"content": "Great squat cue!"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Great squat cue!" in res.data

    with app.app_context():
        comment = Comment.query.first()
        comment_id = comment.id
    client.post("/auth/logout")

    # Another regular user cannot edit or delete someone else's comment
    login_as(client, "other@test.fit")
    assert client.post(f"/comments/{comment_id}/edit", data={"content": "Tamper"}).status_code == 403
    assert client.post(f"/comments/{comment_id}/delete").status_code == 403
    client.post("/auth/logout")

    # Admin can reject comment
    login_as(client, "admin@test.fit")
    mod = client.post(
        f"/admin/comments/{comment_id}/moderate",
        data={"status": "rejected"},
        follow_redirects=True,
    )
    assert mod.status_code == 200
    with app.app_context():
        assert db.session.get(Comment, comment_id).status == "rejected"


def test_newsletter_and_health(client, app):
    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json()["status"] == "ok"

    sub = client.post(
        "/newsletter/subscribe",
        data={"email": "subscriber@ironforge.fit"},
        follow_redirects=True,
    )
    assert sub.status_code == 200
    with app.app_context():
        assert Newsletter.query.filter_by(email="subscriber@ironforge.fit").first() is not None
