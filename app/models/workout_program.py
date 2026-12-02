from datetime import datetime, timezone

from app.extensions import db


class WorkoutProgram(db.Model):
    """Structured training program displayed on the platform."""

    __tablename__ = "workout_programs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    slug = db.Column(db.String(160), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(255), nullable=True)
    duration = db.Column(db.String(64), nullable=False)
    difficulty = db.Column(db.String(32), nullable=False)
    target_muscles = db.Column(db.String(140), nullable=False)
    rating = db.Column(db.Float, default=4.8, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    def __repr__(self) -> str:
        return f"<WorkoutProgram {self.title}>"
