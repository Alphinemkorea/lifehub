from datetime import datetime, timezone
from app.extensions import db


class MoodEntry(db.Model):
    __tablename__ = "mood_entries"

    id = db.Column(db.Integer, primary_key=True)

    mood = db.Column(db.String(20), nullable=False)

    note = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    def __repr__(self):
        return f"<MoodEntry {self.mood}>"