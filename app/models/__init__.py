from app.models.article import Article
from app.models.category import Category
from app.models.comment import Comment
from app.models.newsletter import Newsletter
from app.models.rating import Rating
from app.models.role import Role
from app.models.user import User
from app.models.workout_program import WorkoutProgram

__all__ = [
    "Role",
    "User",
    "Category",
    "Article",
    "Rating",
    "Comment",
    "WorkoutProgram",
    "Newsletter",
]
