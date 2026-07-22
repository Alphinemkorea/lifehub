from datetime import datetime, timezone
from app.extensions import db

class StudySession(db.Model):
    __tablename__ = "study_sessions"

    id = db.Column(db.Integer, primary_key=True)
    
    subject_id = db.Column(
        db.Integer,
        db.ForeignKey("subjects.id"),
        nullable=False,
        index=True
    )
    
    subject = db.relationship(
        "Subject",
        back_populates="study_sessions"
    )
    
    topic = db.Column(db.String(200), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)
    
    recorded_at = db.Column(
        db.DateTime, 
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    user_id = db.Column(
        db.Integer, 
        db.ForeignKey("users.id"), 
        nullable=False, 
        index=True
    )

    __table_args__ = (
        db.CheckConstraint('duration >= 0', name='check_duration_positive'),
    )

    def __repr__(self):
        return f"<StudySession {self.subject}: {self.topic}>"