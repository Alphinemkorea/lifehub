from app.models import StudySession, Subject, EducationProfile, PomodoroLog
from datetime import datetime, timedelta, date

class EducationService:
    def __init__(self, user):
        self.user = user
        self.sessions = StudySession.query.filter_by(user_id=user.id).all()

    @property
    def total_hours(self):
        total_minutes = sum(session.duration for session in self.sessions)
        return total_minutes / 60

    @property
    def total_sessions(self):
        return len(self.sessions)

    @property
    def favorite_subject(self):
        if not self.sessions: return "None"
        counts = {}
        for s in self.sessions:
            if s.subject: counts[s.subject.name] = counts.get(s.subject.name, 0) + 1
        return max(counts, key=counts.get) if counts else "None"

    @property
    def xp(self):
        return self.user.xp or 0

    @property
    def level(self):
        return self.user.level or 1

    @property
    def weekly_hours(self):
        weekly_data = [0] * 7
        today = datetime.now()
        start = (today - timedelta(days=today.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
        for s in self.sessions:
            if s.recorded_at and s.recorded_at >= start:
                weekly_data[s.recorded_at.weekday()] += (s.duration / 60)
        return weekly_data

    @property
    def subject_totals(self):
        totals = {}
        for s in self.sessions:
            name = s.subject.name if s.subject else "Uncategorized"
            totals[name] = totals.get(name, 0) + s.duration
        return totals

    @property
    def study_streak(self):
        if not self.sessions: return 0
        study_days = {s.recorded_at.date() for s in self.sessions if s.recorded_at}
        streak, current_day = 0, date.today()
        while current_day in study_days:
            streak += 1
            current_day -= timedelta(days=1)
        return streak

    @property
    def badges(self):
        badges = []
        if self.total_sessions >= 1: badges.append("🎉 First Study Session")
        if self.total_sessions >= 10: badges.append("📚 Study Enthusiast")
        if self.total_hours >= 10: badges.append("⏰ 10 Hour Club")
        if self.level >= 5: badges.append("⭐ Level 5 Learner")
        return badges

    @property
    def goal_hours(self):
        return self.user.education_profile.weekly_goal_hours if self.user.education_profile else 10

    @property
    def goal_progress(self):
        if self.goal_hours == 0: return 0
        return min(round((self.total_hours / self.goal_hours) * 100), 100)

    @property
    def today_hours(self):
        today = date.today()
        minutes = sum(
            s.duration
            for s in self.sessions
            if s.recorded_at
            and s.recorded_at.date() == today
        )
        return round(minutes / 60, 1)

    @property
    def this_week_hours(self):
        today = date.today()
        start = today - timedelta(days=today.weekday())
        minutes = sum(
            s.duration
            for s in self.sessions
            if s.recorded_at
            and s.recorded_at.date() >= start
        )
        return round(minutes / 60, 1)

    @property
    def this_month_hours(self):
        today = date.today()
        minutes = sum(
            s.duration
            for s in self.sessions
            if s.recorded_at
            and s.recorded_at.month == today.month
            and s.recorded_at.year == today.year
        )
        return round(minutes / 60, 1)

    @property
    def average_session(self):
        if not self.sessions:
            return 0
        return round(sum(s.duration for s in self.sessions) / len(self.sessions))

    @property
    def longest_session(self):
        if not self.sessions:
            return 0
        return max(s.duration for s in self.sessions)

    @property
    def total_subjects(self):
        return Subject.query.filter_by(user_id=self.user.id).count()

    @property
    def sessions_this_week(self):
        today = date.today()
        start = today - timedelta(days=today.weekday())
        return sum(
            1
            for s in self.sessions
            if s.recorded_at
            and s.recorded_at.date() >= start
        )

    @property
    def sessions_this_month(self):
        today = date.today()
        return sum(
            1
            for s in self.sessions
            if s.recorded_at
            and s.recorded_at.month == today.month
            and s.recorded_at.year == today.year
        )