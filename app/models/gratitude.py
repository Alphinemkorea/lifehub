from datetime import datetime, timezone

from app.extensions import db


class GratitudeEntry(db.Model):
    __tablename__ = "gratitude_entries"

    id = db.Column(db.Integer, primary_key=True)

    text = db.Column(db.String(300), nullable=False)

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
        return f"<GratitudeEntry {self.text[:30]}>"