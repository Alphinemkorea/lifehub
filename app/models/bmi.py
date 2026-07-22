from datetime import datetime, timezone
from app.extensions import db

class BMIRecord(db.Model):
    __tablename__ = "bmi_records"

    id = db.Column(db.Integer, primary_key=True)
    
    user_id = db.Column(
        db.Integer, 
        db.ForeignKey("users.id"), 
        nullable=False, 
        index=True
    )

    height = db.Column(db.Float, nullable=False)
    weight = db.Column(db.Float, nullable=False)
    bmi = db.Column(db.Float, nullable=False)

    recorded_at = db.Column(
        db.DateTime, 
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    def __repr__(self):
        return f"<BMI {self.bmi}>"