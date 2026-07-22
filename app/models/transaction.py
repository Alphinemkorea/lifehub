from app.extensions import db
from sqlalchemy.sql import func

class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(
        db.Integer, 
        primary_key=True
    )
    
    # 1. Numeric prevents floating-point rounding bugs
    amount = db.Column(
        db.Numeric(precision=10, scale=2), 
        nullable=False
    )

    category = db.Column(
        db.String(100), 
        nullable=False
    )

    # 2. Enum strictly limits values to 'income' or 'expense'
    transaction_type = db.Column(
        db.Enum("income", "expense", name="transaction_type_enum"), 
        nullable=False
    )

    description = db.Column(
        db.String(255)
    )

    # 3. Timezone-aware server-side default
    recorded_at = db.Column(
        db.DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )

    user_id = db.Column(
        db.Integer, 
        db.ForeignKey("users.id"), 
        nullable=False
    )

    # Optional: Add relationship back to the User model
    # user = db.relationship("User", back_populates="transactions")