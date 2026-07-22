from datetime import datetime

from app.extensions import db


class NutritionLog(db.Model):

    __tablename__ = "nutrition_logs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    meal = db.Column(
        db.String(100),
        nullable=False
    )

    calories = db.Column(
        db.Integer,
        nullable=False
    )

    protein = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    carbs = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    fat = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    recorded_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<Nutrition {self.meal}>"