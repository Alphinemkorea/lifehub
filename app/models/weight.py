from datetime import datetime

from app.extensions import db


class WeightLog(db.Model):

    __tablename__ = "weight_logs"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    weight = db.Column(
        db.Float,
        nullable=False
    )

    recorded_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


    def __repr__(self):
        return f"<WeightLog {self.weight} kg>"