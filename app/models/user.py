from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    goal_weight = db.Column(db.Float, default=60)
    
    occupation = db.Column(db.String(120))
    location = db.Column(db.String(120))
    phone = db.Column(db.String(30))
    website = db.Column(db.String(255))
    birthday = db.Column(db.Date)
    bio = db.Column(db.Text)
    profile_picture = db.Column(db.String(255))
    
    # New Fields for XP & Level System
    xp = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # All relationships centralized here using backref
    weight_logs = db.relationship("WeightLog", backref="user", lazy=True, cascade="all, delete-orphan")
    water_logs = db.relationship("WaterLog", backref="user", lazy=True, cascade="all, delete-orphan")
    study_sessions = db.relationship("StudySession", backref="user", lazy=True, cascade="all, delete-orphan")
    bmi_records = db.relationship("BMIRecord", backref="user", lazy=True, cascade="all, delete-orphan")
    workout_logs = db.relationship("WorkoutLog", backref="user", lazy=True, cascade="all, delete-orphan")
    nutrition_logs = db.relationship("NutritionLog", backref="user", lazy=True, cascade="all, delete-orphan")
    journal_entries = db.relationship(
        "JournalEntry",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )
    mood_entries = db.relationship(
        "MoodEntry",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )
    gratitude_entries = db.relationship(
        "GratitudeEntry",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )
    
    # Pomodoro relationship
    pomodoro_logs = db.relationship(
        "PomodoroLog",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # Relationship for Education Profile
    education_profile = db.relationship(
        "EducationProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # Relationship for Subjects
    subjects = db.relationship(
        "Subject",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # Relationship for User Settings
    settings = db.relationship(
        "UserSettings",
        backref="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # Relationship for Notifications
    notifications = db.relationship(
        "Notification",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"