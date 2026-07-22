from datetime import datetime
from app.extensions import db

class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
    )

    name = db.Column(
        db.String(100),
        nullable=False,
    )

    color = db.Column(
        db.String(20),
        default="#3B82F6",
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
    )

    user = db.relationship(
        "User",
        back_populates="subjects",
    )

    study_sessions = db.relationship(
        "StudySession",
        back_populates="subject",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Subject {self.name}>"