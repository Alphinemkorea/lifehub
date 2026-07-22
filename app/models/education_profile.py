from app.extensions import db

class EducationProfile(db.Model):
    __tablename__ = "education_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    education_level = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(150), nullable=False)
    institution = db.Column(db.String(150))
    batch = db.Column(db.String(100))
    subjects = db.Column(db.Text)
    learning_goal = db.Column(db.Text)
    weekly_goal_hours = db.Column(db.Integer, default=10, nullable=False)

    user = db.relationship("User", back_populates="education_profile")