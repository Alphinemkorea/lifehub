from sqlalchemy.sql import func
from app.extensions import db


class SavingsGoal(db.Model):
    __tablename__ = "savings_goals"

    id = db.Column(
        db.Integer, 
        primary_key=True
    )

    goal_name = db.Column(
        db.String(100), 
        nullable=False
    )

    # 1. Exact precision for target funds
    target_amount = db.Column(
        db.Numeric(precision=10, scale=2), 
        nullable=False
    )

    # 2. Strict precision & database-level default
    current_amount = db.Column(
        db.Numeric(precision=10, scale=2), 
        nullable=False,
        server_default="0.00"
    )

    deadline = db.Column(
        db.Date
    )

    # 3. Timezone-aware server-side default
    created_at = db.Column(
        db.DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )

    user_id = db.Column(
        db.Integer, 
        db.ForeignKey("users.id"), 
        nullable=False
    )

    # Optional database-level constraints to prevent negative saving values
    __table_args__ = (
        db.CheckConstraint("target_amount > 0", name="positive_target_amount"),
        db.CheckConstraint("current_amount >= 0", name="non_negative_current_amount"),
    )