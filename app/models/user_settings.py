from datetime import datetime, timezone

from app.extensions import db


class UserSettings(db.Model):
    __tablename__ = "user_settings"

    id = db.Column(db.Integer, primary_key=True)

    theme = db.Column(
        db.String(20),
        default="dark"
    )

    accent_color = db.Column(
        db.String(20),
        default="#4f7dff"
    )

    daily_reminder = db.Column(
        db.Boolean,
        default=True
    )

    journal_reminder = db.Column(
        db.Boolean,
        default=True
    )

    study_reminder = db.Column(
        db.Boolean,
        default=False
    )

    savings_reminder = db.Column(
        db.Boolean,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False
    )