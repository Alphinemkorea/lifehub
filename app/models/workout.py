from datetime import datetime

from app.extensions import db


class WorkoutLog(db.Model):

    __tablename__ = "workout_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    workout_type = db.Column(
        db.String(100),
        nullable=False
    )

    duration = db.Column(
        db.Integer,
        nullable=False
    )

    calories = db.Column(
        db.Integer,
        nullable=False
    )

    recorded_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Workout {self.workout_type}>"