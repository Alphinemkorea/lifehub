import os
from uuid import uuid4
from werkzeug.utils import secure_filename
from flask import current_app, Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import (
    JournalEntry,
    GratitudeEntry,
    Memory,
    UserSettings
)
from app import db
from app.profile.forms import (
    EditProfileForm,
    SettingsForm,
    ChangePasswordForm,
)

profile_bp = Blueprint(
    "profile",
    __name__,
    url_prefix="/profile"
)


@profile_bp.route("/")
@login_required
def index():
    journals = JournalEntry.query.filter_by(
        user_id=current_user.id
    ).all()
    gratitude_entries = GratitudeEntry.query.filter_by(
        user_id=current_user.id
    ).all()
    memories = Memory.query.filter_by(
        user_id=current_user.id
    ).all()
    
    return render_template(
        "profile/index.html",
        journals=journals,
        gratitude_entries=gratitude_entries,
        memories=memories
    )


@profile_bp.route(
    "/settings",
    methods=["GET", "POST"]
)
@login_required
def settings():

    settings = current_user.settings

    if not settings:

        settings = UserSettings(user=current_user)

        db.session.add(settings)

        db.session.commit()

    form = SettingsForm(obj=settings)

    if form.validate_on_submit():

        settings.theme = form.theme.data

        settings.daily_reminder = form.daily_reminder.data
        settings.journal_reminder = form.journal_reminder.data
        settings.study_reminder = form.study_reminder.data
        settings.savings_reminder = form.savings_reminder.data

        db.session.commit()

        flash("Settings updated successfully!", "success")

        return redirect(url_for("profile.settings"))

    return render_template(

        "profile/settings.html",

        form=form

    )


@profile_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit_profile():

    form = EditProfileForm()

    if request.method == "POST":
        print("=" * 50)
        print("RAW FORM:")
        print(request.form)
        print("=" * 50)

    if form.validate_on_submit():

        print("===== BEFORE =====")
        print(current_user.full_name)

        current_user.full_name = form.full_name.data
        current_user.occupation = form.occupation.data
        current_user.location = form.location.data
        current_user.phone = form.phone.data
        current_user.website = form.website.data
        current_user.birthday = form.birthday.data
        current_user.bio = form.bio.data

        if form.profile_picture.data:

            image = form.profile_picture.data

            ext = os.path.splitext(
                secure_filename(image.filename)
            )[1]

            filename = f"{uuid4().hex}{ext}"

            upload_path = os.path.join(
                current_app.root_path,
                "static",
                "uploads",
                "profile",
                filename
            )

            image.save(upload_path)

            current_user.profile_picture = filename

        print("===== AFTER ASSIGN =====")
        print(current_user.full_name)

        db.session.commit()

        print("===== AFTER COMMIT =====")
        print(current_user.full_name)

        flash("Profile updated successfully!", "success")

        return redirect(url_for("profile.index"))

    elif request.method == "GET":
        form.full_name.data = current_user.full_name
        form.occupation.data = current_user.occupation
        form.location.data = current_user.location
        form.phone.data = current_user.phone
        form.website.data = current_user.website
        form.birthday.data = current_user.birthday
        form.bio.data = current_user.bio

    else:
        print("FORM ERRORS:", form.errors)

    return render_template(
        "profile/edit_profile.html",
        form=form
    )


@profile_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():

    form = ChangePasswordForm()

    if form.validate_on_submit():

        # Verify current password
        if not current_user.check_password(form.current_password.data):
            flash("Current password is incorrect.", "danger")
            return redirect(url_for("profile.change_password"))

        # Update password
        current_user.set_password(form.new_password.data)

        db.session.commit()

        flash("Password updated successfully!", "success")

        return redirect(url_for("profile.settings"))

    return render_template(
        "profile/change_password.html",
        form=form
    )


@profile_bp.route("/notifications")
@login_required
def notifications():
    return render_template("profile/notifications.html")