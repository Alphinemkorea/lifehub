from datetime import datetime, timezone
from app.extensions import db


class PomodoroLog(db.Model):
    __tablename__ = "pomodoro_logs"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    duration = db.Column(db.Integer, nullable=False)

    completed_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    xp_earned = db.Column(db.Integer, default=25)

    def __repr__(self):
        return f"<Pomodoro {self.duration} min>"