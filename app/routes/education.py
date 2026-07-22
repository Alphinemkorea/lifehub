from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, request
from flask_login import login_required, current_user
from app.services.education_service import EducationService
from app.models import (
    StudySession,
    EducationProfile,
    Subject,
    PomodoroLog,
)
from app.extensions import db
from app.education.forms import StudySessionForm, EducationProfileForm, SubjectForm
import random

education_bp = Blueprint("education", __name__, url_prefix="/education")

@education_bp.route("/setup", methods=["GET", "POST"])
@login_required
def setup():
    profile = EducationProfile.query.filter_by(user_id=current_user.id).first()
    form = EducationProfileForm(obj=profile)
    if form.validate_on_submit():
        if not profile:
            profile = EducationProfile(user_id=current_user.id)
            db.session.add(profile)
        profile.education_level = form.education_level.data
        profile.specialization = form.specialization.data
        profile.institution = form.institution.data
        profile.batch = form.batch.data
        profile.subjects = form.subjects.data
        profile.learning_goal = form.learning_goal.data
        profile.weekly_goal_hours = form.weekly_goal_hours.data
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("education.index"))
    if profile: form.weekly_goal_hours.data = profile.weekly_goal_hours
    return render_template("education/setup.html", form=form)

@education_bp.route("/", methods=['GET'])
@login_required
def index():
    profile = EducationProfile.query.filter_by(user_id=current_user.id).first()
    if not profile: return redirect(url_for("education.setup"))
    
    stats = EducationService(current_user)
    study_form = StudySessionForm()
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    study_form.subject.choices = [(s.id, s.name) for s in subjects]
    
    recent_sessions = (
        StudySession.query
        .filter_by(user_id=current_user.id)
        .order_by(StudySession.recorded_at.desc())
        .limit(5)
        .all()
    )
    
    quotes = [
        "Success is built one study session at a time.",
        "Small progress every day adds up.",
        "Consistency beats intensity.",
        "Learning never exhausts the mind.",
        "Discipline creates freedom."
    ]
    
    return render_template(
        "education/index.html",
        stats=stats,
        profile=profile,
        study_form=study_form,
        recent_sessions=recent_sessions,
        quote=random.choice(quotes)
    )

@education_bp.route("/pomodoro")
@login_required
def pomodoro():
    return render_template("education/pomodoro.html")

@education_bp.route("/pomodoro/complete", methods=["POST"])
@login_required
def pomodoro_complete():
    # Temporary fix to ensure XP and level are initialized
    if current_user.xp is None:
        current_user.xp = 0
    if current_user.level is None:
        current_user.level = 1

    # Log the session
    log = PomodoroLog(
        user_id=current_user.id,
        duration=25,
        xp_earned=25
    )
    db.session.add(log)

    # Award XP and calculate level
    current_user.xp += log.xp_earned
    current_user.level = (current_user.xp // 100) + 1

    db.session.commit()

    # Create stats object for the expanded response
    stats = EducationService(current_user)

    return jsonify({
        "success": True,
        "xp": current_user.xp,
        "level": current_user.level,
        "sessions": stats.total_sessions,
        "hours": round(stats.total_hours, 1),
        "goal_progress": stats.goal_progress
    })

@education_bp.route("/subjects", methods=["GET", "POST"])
@login_required
def subjects():
    form = SubjectForm()
    if form.validate_on_submit():
        db.session.add(Subject(name=form.name.data, user_id=current_user.id))
        db.session.commit()
        return redirect(url_for("education.subjects"))
    return render_template("education/subjects.html", form=form, subjects=Subject.query.filter_by(user_id=current_user.id).all())

@education_bp.route("/subjects/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_subject(id):
    subj = Subject.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    form = SubjectForm(obj=subj)
    if form.validate_on_submit():
        subj.name = form.name.data
        db.session.commit()
        return redirect(url_for("education.subjects"))
    return render_template("education/edit_subject.html", form=form, subject=subj)

@education_bp.route("/subjects/<int:id>/delete", methods=["POST"])
@login_required
def delete_subject(id):
    subj = Subject.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    if len(subj.study_sessions) > 0: flash(f'"{subj.name}" has sessions. Deleting will remove them.', "warning")
    db.session.delete(subj)
    db.session.commit()
    return redirect(url_for("education.subjects"))

@education_bp.route("/add-session", methods=["POST"])
@login_required
def add_session():
    form = StudySessionForm()
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    form.subject.choices = [(s.id, s.name) for s in subjects]
    if form.validate_on_submit():
        db.session.add(StudySession(
            subject_id=form.subject.data, 
            topic=form.topic.data, 
            duration=form.duration.data, 
            notes=form.notes.data,
            user_id=current_user.id
        ))
        db.session.commit()
    return redirect(url_for("education.index"))

@education_bp.route("/session/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_session(id):
    session = StudySession.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    form = StudySessionForm(obj=session)
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    form.subject.choices = [(s.id, s.name) for s in subjects]

    if form.validate_on_submit():
        session.subject_id = form.subject.data
        session.topic = form.topic.data
        session.duration = form.duration.data
        session.notes = form.notes.data
        db.session.commit()
        flash("Study session updated.", "success")
        return redirect(url_for("education.index"))
    
    return render_template("education/edit_session.html", form=form, session=session)

@education_bp.route("/session/<int:id>/delete", methods=["POST"])
@login_required
def delete_session(id):
    session = StudySession.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(session)
    db.session.commit()
    flash("Study session deleted.", "success")
    return redirect(url_for("education.index"))