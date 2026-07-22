from datetime import datetime, date
from flask import Blueprint, render_template
from flask_login import login_required, current_user

from app.extensions import db
from app.models.weight import WeightLog
from app.models.journal import JournalEntry
from app.models.gratitude import GratitudeEntry
from app.models.memory import Memory
from app.models.transaction import Transaction
from app.models.notification import Notification
from app.models.water import WaterLog
from app.models.workout import WorkoutLog
from app.models.study import StudySession
from app.models.savings_goal import SavingsGoal

dashboard = Blueprint("dashboard", __name__)

WATER_GOAL = 2000  # ml


# =====================================================
# HELPER FUNCTIONS FOR DASHBOARD METRICS
# =====================================================

def get_water_metrics():
    today_date = date.today()
    water_today = (
        db.session.query(db.func.coalesce(db.func.sum(WaterLog.amount), 0))
        .filter(
            WaterLog.user_id == current_user.id,
            db.func.date(WaterLog.recorded_at) == today_date
        )
        .scalar()
    )
    water_percentage = min(100, int((water_today / WATER_GOAL) * 100))
    water_score = min(20, int((water_today / WATER_GOAL) * 20))
    return water_today, water_percentage, water_score


def get_weight_metrics():
    latest_weight = (
        WeightLog.query
        .filter_by(user_id=current_user.id)
        .order_by(WeightLog.recorded_at.desc())
        .first()
    )
    goal_weight = current_user.goal_weight or 60.0
    current_weight = latest_weight.weight if latest_weight else None

    remaining = (
        goal_weight - current_weight
        if current_weight is not None
        else None
    )

    weight_logs_count = WeightLog.query.filter_by(user_id=current_user.id).count()
    
    today_date = date.today()
    weight_today = (
        WeightLog.query.filter(
            WeightLog.user_id == current_user.id,
            db.func.date(WeightLog.recorded_at) == today_date
        ).count()
    )

    weight_percentage = 0
    weight_score = 0
    if current_weight is not None and goal_weight > 0:
        weight_ratio = min(float(current_weight) / float(goal_weight), 2.0)
        if weight_ratio > 1.0:
            weight_ratio = max(0.0, 2.0 - weight_ratio)
        weight_percentage = min(100, int(weight_ratio * 100))
        weight_score = min(20, int(weight_ratio * 20))
    elif weight_logs_count > 0:
        weight_score = 10
        weight_percentage = 50

    return current_weight, goal_weight, remaining, weight_percentage, weight_score, weight_today, weight_logs_count


def get_fitness_metrics():
    today_date = date.today()
    workout_minutes_today = (
        db.session.query(db.func.coalesce(db.func.sum(WorkoutLog.duration), 0))
        .filter(
            WorkoutLog.user_id == current_user.id,
            db.func.date(WorkoutLog.recorded_at) == today_date
        )
        .scalar()
    )
    workout_percentage = min(100, int((workout_minutes_today / 30) * 100))
    workout_score = min(20, int((workout_minutes_today / 30) * 20))
    return workout_minutes_today, workout_percentage, workout_score


def get_study_metrics():
    today_date = date.today()
    study_sessions_count = StudySession.query.filter_by(user_id=current_user.id).count()
    study_today = (
        StudySession.query.filter(
            StudySession.user_id == current_user.id,
            db.func.date(StudySession.recorded_at) == today_date
        ).count()
    )
    study_percentage = min(100, int((study_today / 2) * 100))
    
    if study_today >= 2:
        study_score = 15
    elif study_today == 1:
        study_score = 8
    else:
        study_score = 0

    return study_today, study_sessions_count, study_percentage, study_score


def get_savings_metrics():
    from decimal import Decimal
    balance = Decimal("0.00")
    transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    for t in transactions:
        if t.transaction_type == "income":
            balance += t.amount
        else:
            balance -= t.amount

    savings_goals_count = SavingsGoal.query.filter_by(user_id=current_user.id).count()
    all_goals = SavingsGoal.query.filter_by(user_id=current_user.id).all()
    
    savings_percentage = 0
    savings_score = 0
    if all_goals:
        total_target = sum(float(g.target_amount) for g in all_goals if g.target_amount)
        total_current = sum(float(g.current_amount) for g in all_goals if g.current_amount)
        if total_target > 0:
            savings_ratio = min(total_current / total_target, 1.0)
            savings_percentage = int(savings_ratio * 100)
            savings_score = int(savings_ratio * 15)
        else:
            savings_score = 15
            savings_percentage = 100
    elif savings_goals_count > 0:
        savings_score = 10
        savings_percentage = 50

    return balance, savings_percentage, savings_score, savings_goals_count


def get_journal_metrics():
    today_date = date.today()
    journal_count = JournalEntry.query.filter_by(user_id=current_user.id).count()
    gratitude_count = GratitudeEntry.query.filter_by(user_id=current_user.id).count()

    journal_today = (
        JournalEntry.query.filter(
            JournalEntry.user_id == current_user.id,
            db.func.date(JournalEntry.created_at) == today_date
        ).count()
    )
    gratitude_today = (
        GratitudeEntry.query.filter(
            GratitudeEntry.user_id == current_user.id,
            db.func.date(GratitudeEntry.created_at) == today_date
        ).count()
    )

    journal_percentage = 100 if journal_today > 0 else 0

    journal_score = 0
    if journal_today > 0 and gratitude_today > 0:
        journal_score = 10
    elif journal_today > 0 or gratitude_today > 0:
        journal_score = 5

    return journal_today, gratitude_today, journal_count, gratitude_count, journal_percentage, journal_score


def get_recent_activity():
    activity = []
    
    latest_water = WaterLog.query.filter_by(user_id=current_user.id).order_by(WaterLog.recorded_at.desc()).first()
    if latest_water and latest_water.recorded_at:
        activity.append({
            "icon": "💧",
            "title": f"Logged {latest_water.amount} ml of water",
            "time": latest_water.recorded_at.strftime("%I:%M %p")
        })

    latest_weight = WeightLog.query.filter_by(user_id=current_user.id).order_by(WeightLog.recorded_at.desc()).first()
    if latest_weight and latest_weight.recorded_at:
        activity.append({
            "icon": "⚖",
            "title": f"Weight updated to {latest_weight.weight} kg",
            "time": latest_weight.recorded_at.strftime("%b %d")
        })

    latest_study = StudySession.query.filter_by(user_id=current_user.id).order_by(StudySession.recorded_at.desc()).first()
    if latest_study and latest_study.recorded_at:
        activity.append({
            "icon": "📚",
            "title": f"Completed study session",
            "time": latest_study.recorded_at.strftime("%b %d")
        })

    return activity[:4]


# =====================================================
# DASHBOARD ROUTE
# =====================================================

@dashboard.route("/")
@login_required
def home():
    # Fetch metrics using helper functions
    water_today, water_percentage, water_score = get_water_metrics()
    current_weight, goal_weight, remaining, weight_percentage, weight_score, weight_today, weight_logs_count = get_weight_metrics()
    workout_minutes_today, workout_percentage, workout_score = get_fitness_metrics()
    study_today, study_sessions_count, study_percentage, study_score = get_study_metrics()
    savings_balance, savings_percentage, savings_score, savings_goals_count = get_savings_metrics()
    journal_today, gratitude_today, journal_count, gratitude_count, journal_percentage, journal_score = get_journal_metrics()

    # Calculate overall life score (out of 100)
    life_score = (
        water_score
        + weight_score
        + workout_score
        + study_score
        + savings_score
        + journal_score
    )

    # Miscellaneous profile/nav counts
    memory_count = Memory.query.filter_by(user_id=current_user.id).count()
    notifications_count = Notification.query.filter_by(user_id=current_user.id).count()

    # Greeting & date string formatting
    hour = datetime.now().hour
    if hour < 12:
        greeting = "Good Morning"
    elif hour < 17:
        greeting = "Good Afternoon"
    else:
        greeting = "Good Evening"

    today_str = datetime.now().strftime("%A, %d %B %Y")

    # Daily checklist dictionary consumed by the frontend
    daily_tasks = {
        "water": water_today >= WATER_GOAL,
        "weight": weight_today > 0,
        "study": study_today > 0,
        "journal": journal_today > 0,
        "gratitude": gratitude_today > 0,
    }

    recent_activity = get_recent_activity()

    print("===== DASHBOARD =====")
    print("Life Score:", life_score)
    print("=====================")

    return render_template(
        "dashboard/index.html",
        user=current_user,
        greeting=greeting,
        today=today_str,
        life_score=life_score,
        
        # Scores & Percentages
        water_score=water_score,
        water_percentage=water_percentage,
        weight_score=weight_score,
        weight_percentage=weight_percentage,
        workout_score=workout_score,
        workout_percentage=workout_percentage,
        study_score=study_score,
        study_percentage=study_percentage,
        savings_score=savings_score,
        savings_percentage=savings_percentage,
        journal_score=journal_score,
        journal_percentage=journal_percentage,

        # Raw data values
        savings_balance=savings_balance,
        journal_count=journal_count,
        gratitude_count=gratitude_count,
        memory_count=memory_count,
        notifications_count=notifications_count,
        current_weight=current_weight,
        goal_weight=goal_weight,
        remaining=remaining,
        water_today=water_today,
        weight_logs=weight_logs_count,
        study_sessions=study_sessions_count,
        savings_goals=savings_goals_count,
        
        # Today state flags
        journal_today=journal_today,
        gratitude_today=gratitude_today,
        study_today=study_today,
        weight_today=weight_today,
        water_goal=WATER_GOAL,

        # Advanced UI bundles
        daily_tasks=daily_tasks,
        recent_activity=recent_activity
    )