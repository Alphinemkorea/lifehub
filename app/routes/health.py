import json
from datetime import datetime, date, time, timedelta

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
)

from flask_login import (
    login_required,
    current_user,
)

from app.extensions import db

from app.models.weight import WeightLog
from app.models.bmi import BMIRecord
from app.models.water import WaterLog
from app.models.workout import WorkoutLog
from app.models.nutrition import NutritionLog

from app.health.forms import (
    WeightForm,
    GoalWeightForm,
    BMIForm,
    WaterForm,
    WorkoutForm,
    NutritionForm,
)

health = Blueprint("health", __name__)


# =====================================================
# HELPERS
# =====================================================

def get_day_range():
    """
    Returns today's start and end datetime matching UTC date boundaries.
    This resolves the timezone gap where local calendar dates differ from UTC.
    """
    utc_today = datetime.utcnow().date()
    start_of_day = datetime.combine(utc_today, time.min)
    end_of_day = datetime.combine(utc_today, time.max)
    return start_of_day, end_of_day


# =====================================================
# HEALTH DASHBOARD
# =====================================================

@health.route("/health", methods=["GET", "POST"])
@login_required
def health_home():

    form = WeightForm()
    goal_form = GoalWeightForm()
    
    if request.method == "GET":
        goal_form.goal_weight.data = current_user.goal_weight

    # ------------------------------------------
    # Save Weight
    # ------------------------------------------
    if form.validate_on_submit():
        new_weight = WeightLog(
            weight=form.weight.data,
            user_id=current_user.id,
            recorded_at=datetime.utcnow()
        )
        db.session.add(new_weight)
        db.session.commit()
        flash("Weight saved successfully!", "success")
        return redirect(url_for(".health_home"))

    # ------------------------------------------
    # Save Goal Weight
    # ------------------------------------------
    if goal_form.submit.data and goal_form.validate_on_submit():
        current_user.goal_weight = goal_form.goal_weight.data
        db.session.commit()
        flash("Goal weight updated successfully!", "success")
        return redirect(url_for(".health_home"))

    # ------------------------------------------
    # Weight History & Chart Preparation
    # ------------------------------------------
    weights = (
        WeightLog.query
        .filter_by(user_id=current_user.id)
        .order_by(WeightLog.recorded_at.desc())
        .all()
    )

    chart_weights = (
        WeightLog.query
        .filter_by(user_id=current_user.id)
        .order_by(WeightLog.recorded_at.asc())
        .all()
    )
    
    chart_labels = []
    chart_data = []

    if chart_weights:
        chart_labels = [entry.recorded_at.strftime('%d %b') for entry in chart_weights if entry.recorded_at]
        chart_data = [float(entry.weight) for entry in chart_weights if entry.weight is not None]

    latest_weight = (
        WeightLog.query
        .filter_by(user_id=current_user.id)
        .order_by(WeightLog.recorded_at.desc())
        .first()
    )

    latest_bmi = (
        BMIRecord.query
        .filter_by(user_id=current_user.id)
        .order_by(BMIRecord.recorded_at.desc())
        .first()
    )

    # ------------------------------------------
    # Today's Date Range (UTC Aligned)
    # ------------------------------------------
    start_of_day, end_of_day = get_day_range()
    week_start = start_of_day - timedelta(days=6)

    weekly_weights = (
        WeightLog.query
        .filter(
            WeightLog.user_id == current_user.id,
            WeightLog.recorded_at >= week_start
        )
        .order_by(WeightLog.recorded_at.asc())
        .all()
    )

    weekly_workouts = (
        db.session.query(db.func.sum(WorkoutLog.duration))
        .filter(
            WorkoutLog.user_id == current_user.id,
            WorkoutLog.recorded_at >= week_start
        )
        .scalar()
    ) or 0
    
    weekly_calories = (
        db.session.query(db.func.sum(NutritionLog.calories))
        .filter(
            NutritionLog.user_id == current_user.id,
            NutritionLog.recorded_at >= week_start
        )
        .scalar()
    ) or 0

    weekly_water = (
        db.session.query(db.func.sum(WaterLog.amount))
        .filter(
            WaterLog.user_id == current_user.id,
            WaterLog.recorded_at >= week_start
        )
        .scalar()
    ) or 0

    # ------------------------------------------
    # Water Today (Form takes ml directly)
    # ------------------------------------------
    water_today_ml = (
        db.session.query(
            db.func.sum(WaterLog.amount)
        )
        .filter(
            WaterLog.user_id == current_user.id,
            WaterLog.recorded_at >= start_of_day,
            WaterLog.recorded_at <= end_of_day
        )
        .scalar()
    ) or 0

    # ------------------------------------------
    # Calories Today
    # ------------------------------------------
    calories_today = (
        db.session.query(
            db.func.sum(NutritionLog.calories)
        )
        .filter(
            NutritionLog.user_id == current_user.id,
            NutritionLog.recorded_at >= start_of_day,
            NutritionLog.recorded_at <= end_of_day
        )
        .scalar()
    ) or 0

    # ------------------------------------------
    # Workout Minutes Today
    # ------------------------------------------
    workout_minutes = (
        db.session.query(
            db.func.sum(WorkoutLog.duration)
        )
        .filter(
            WorkoutLog.user_id == current_user.id,
            WorkoutLog.recorded_at >= start_of_day,
            WorkoutLog.recorded_at <= end_of_day
        )
        .scalar()
    ) or 0

    workout_count = (
        WorkoutLog.query
        .filter(
            WorkoutLog.user_id == current_user.id,
            WorkoutLog.recorded_at >= start_of_day,
            WorkoutLog.recorded_at <= end_of_day
        )
        .count()
    )

    # ------------------------------------------
    # Goal Calculations
    # ------------------------------------------
    goal_weight = current_user.goal_weight if current_user.goal_weight is not None else 60.0

    remaining = None
    if latest_weight and latest_weight.weight is not None and goal_weight is not None:
        remaining = float(goal_weight) - float(latest_weight.weight)

    # ==========================================
    # HEALTH SCORE
    # ==========================================
    progress = 0
    if latest_weight and latest_weight.weight is not None and goal_weight:
        progress = min(
            100,
            int((float(latest_weight.weight) / float(goal_weight)) * 100)
        )

    score = 100

    if latest_bmi:
        if latest_bmi.bmi < 18.5 or latest_bmi.bmi > 30:
            score -= 10
        elif latest_bmi.bmi >= 25:
            score -= 5

    WATER_GOAL = 2000  # ml per day

    if water_today_ml < WATER_GOAL:
        score -= 15

    if workout_minutes < 30:
        score -= 15

    if calories_today > 3000:
        score -= 10

    score = max(score, 0)

    # ==========================================
    # HEALTH INSIGHTS
    # ==========================================
    insights = []

    if water_today_ml < WATER_GOAL:
        insights.append(f"💧 Drink more water today. Aim for {WATER_GOAL} ml.")

    if workout_minutes < 30:
        insights.append("🏃 Try to complete at least 30 minutes of exercise today.")

    if latest_bmi:
        if latest_bmi.bmi < 18.5:
            insights.append("🍽 Your BMI is below the healthy range. Consider increasing healthy calorie intake.")
        elif latest_bmi.bmi > 25:
            insights.append("⚖ Your BMI is above the healthy range. Regular exercise can help.")

    if remaining is not None:
        if remaining > 0:
            insights.append(f"🎯 Only {remaining:.1f} kg left to reach your goal!")
        else:
            insights.append("🎉 Congratulations! You've reached your goal weight.")

    # ==========================================
    # DAILY STREAK
    # ==========================================
    streak = 0
    if latest_weight:
        today_date = date.today()
        expected_day = today_date

        for log in weights:
            log_day = log.recorded_at.date()

            if log_day == expected_day:
                streak += 1
                expected_day -= timedelta(days=1)
            elif log_day < expected_day:
                break

    # ==========================================
    # ACHIEVEMENT LEVEL
    # ==========================================
    if score >= 90:
        achievement = "💎 Platinum"
    elif score >= 80:
        achievement = "🥇 Gold"
    elif score >= 70:
        achievement = "🥈 Silver"
    else:
        achievement = "🥉 Bronze"

    # ==========================================
    # BADGES
    # ==========================================
    badges = []

    if latest_weight:
        badges.append("🏅 First Weight Logged")

    if water_today_ml >= WATER_GOAL:
        badges.append("💧 Hydration Hero")

    if workout_minutes >= 30:
        badges.append("💪 Workout Warrior")

    if remaining is not None and remaining <= 0:
        badges.append("🎯 Goal Achiever")

    # ==========================================
    # RECENT ACTIVITY
    # ==========================================
    recent_activity = []
    for weight in weights[:5]:
        if weight.recorded_at:
            recent_activity.append({
                "icon": "⚖",
                "title": f"Weight updated to {weight.weight} kg",
                "time": weight.recorded_at
            })

    # ==========================================
    # TODAY'S ACCURATE LOGS COUNT (Debugged)
    # ==========================================
    weight_logged_today = 0
    if latest_weight and latest_weight.recorded_at:
        if start_of_day <= latest_weight.recorded_at <= end_of_day:
            weight_logged_today = 1

    today_logs_count = workout_count + weight_logged_today

    # ==========================================
    # RETURN RENDER TEMPLATE
    # ==========================================
    return render_template(
        "health/index.html",
        form=form,
        goal_form=goal_form,
        weights=weights,
        chart_labels=chart_labels,  
        chart_data=chart_data,      
        latest_weight=latest_weight,
        latest_bmi=latest_bmi,
        goal_weight=goal_weight,
        remaining=remaining,

        progress=progress,

        score=score,
        achievement=achievement,

        water_today=water_today_ml,
        calories_today=calories_today,
        workout_minutes=workout_minutes,
        workout_count=workout_count,
        today_logs_count=today_logs_count,

        weekly_workouts=weekly_workouts,
        weekly_water=weekly_water,
        weekly_calories=weekly_calories,
        weekly_weights=weekly_weights,
        
        insights=insights,
        badges=badges,
        streak=streak,
        recent_activity=recent_activity,
    )


# =====================================================
# BMI
# =====================================================

@health.route("/health/bmi", methods=["GET", "POST"])
@login_required
def bmi():
    form = BMIForm()

    if form.validate_on_submit():
        height = float(form.height.data) / 100
        weight = float(form.weight.data)
        bmi_value = round(weight / (height * height), 1)

        record = BMIRecord(
            height=form.height.data,
            weight=form.weight.data,
            bmi=bmi_value,
            user_id=current_user.id,
            recorded_at=datetime.utcnow()
        )

        db.session.add(record)
        db.session.commit()
        flash("BMI calculated successfully!", "success")
        return redirect(url_for(".bmi"))

    latest = (
        BMIRecord.query
        .filter_by(user_id=current_user.id)
        .order_by(BMIRecord.recorded_at.desc())
        .first()
    )

    return render_template(
        "health/bmi.html",
        form=form,
        latest=latest,
    )


# =====================================================
# WATER TRACKER
# =====================================================

@health.route("/health/water", methods=["GET", "POST"])
@login_required
def water():
    form = WaterForm()

    if form.validate_on_submit():
        log = WaterLog(
            amount=form.amount.data,
            user_id=current_user.id,
            recorded_at=datetime.utcnow()
        )

        db.session.add(log)
        db.session.commit()
        flash("Water intake saved!", "success")
        return redirect(url_for(".water"))

    start_of_day, end_of_day = get_day_range()

    total = (
        db.session.query(
            db.func.sum(WaterLog.amount)
        )
        .filter(
            WaterLog.user_id == current_user.id,
            WaterLog.recorded_at >= start_of_day,
            WaterLog.recorded_at <= end_of_day,
        )
        .scalar()
    ) or 0

    logs = (
        WaterLog.query
        .filter_by(user_id=current_user.id)
        .order_by(WaterLog.recorded_at.desc())
        .all()
    )

    return render_template(
        "health/water.html",
        form=form,
        total=total,
        logs=logs,
    )


# =====================================================
# WORKOUT TRACKER
# =====================================================

@health.route("/health/workout", methods=["GET", "POST"])
@login_required
def workout():
    form = WorkoutForm()

    if form.validate_on_submit():
        workout_log = WorkoutLog(
            workout_type=form.workout_type.data,
            duration=form.duration.data,
            calories=form.calories.data,
            user_id=current_user.id,
            recorded_at=datetime.utcnow()
        )

        db.session.add(workout_log)
        db.session.commit()
        flash("Workout saved successfully!", "success")
        return redirect(url_for(".workout"))

    workouts = (
        WorkoutLog.query
        .filter_by(user_id=current_user.id)
        .order_by(WorkoutLog.recorded_at.desc())
        .all()
    )

    total_minutes = sum(
        workout.duration or 0
        for workout in workouts
    )

    total_calories = sum(
        workout.calories or 0
        for workout in workouts
    )

    return render_template(
        "health/workout.html",
        form=form,
        workouts=workouts,
        total_minutes=total_minutes,
        total_calories=total_calories,
    )


# =====================================================
# NUTRITION TRACKER
# =====================================================

@health.route("/health/nutrition", methods=["GET", "POST"])
@login_required
def nutrition():
    form = NutritionForm()

    if form.validate_on_submit():
        meal = NutritionLog(
            meal=form.meal.data,
            calories=form.calories.data,
            protein=form.protein.data,
            carbs=form.carbs.data,
            fat=form.fat.data,
            user_id=current_user.id,
            recorded_at=datetime.utcnow()
        )

        db.session.add(meal)
        db.session.commit()
        flash("Meal saved successfully!", "success")
        return redirect(url_for(".nutrition"))

    meals = (
        NutritionLog.query
        .filter_by(user_id=current_user.id)
        .order_by(NutritionLog.recorded_at.desc())
        .all()
    )

    total_calories = sum(
        meal.calories or 0
        for meal in meals
    )

    total_protein = sum(
        meal.protein or 0
        for meal in meals
    )

    total_carbs = sum(
        meal.carbs or 0
        for meal in meals
    )

    total_fat = sum(
        meal.fat or 0
        for meal in meals
    )

    return render_template(
        "health/nutrition.html",
        form=form,
        meals=meals,
        total_calories=total_calories,
        total_protein=total_protein,
        total_carbs=total_carbs,
        total_fat=total_fat,
    )