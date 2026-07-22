import os
from uuid import uuid4
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from flask_login import login_required, current_user

from app.extensions import db
from app.models import (
    JournalEntry,
    GratitudeEntry,
    Memory,
    Notification
)
from app.social.forms import JournalForm, GratitudeForm
from app.social.memory_forms import MemoryForm
from app.services.social_service import SocialService

social_bp = Blueprint("social", __name__, url_prefix="/social")


def save_memory_image(image):
    """Save an uploaded memory photo and return its stored filename."""
    ext = os.path.splitext(secure_filename(image.filename))[1]
    filename = f"{uuid4().hex}{ext}"

    upload_dir = os.path.join(
        current_app.root_path, "static", "uploads", "memories"
    )
    os.makedirs(upload_dir, exist_ok=True)

    upload_path = os.path.join(upload_dir, filename)
    image.save(upload_path)

    return filename


@social_bp.route("/")
@login_required
def index():
    journal_form = JournalForm()
    gratitude_form = GratitudeForm()
    memory_form = MemoryForm()

    journals = (
        JournalEntry.query
        .filter_by(user_id=current_user.id)
        .order_by(JournalEntry.created_at.desc())
        .all()
    )

    gratitude_entries = (
        GratitudeEntry.query
        .filter_by(user_id=current_user.id)
        .order_by(GratitudeEntry.created_at.desc())
        .limit(5)
        .all()
    )

    memories = (
        Memory.query
        .filter_by(user_id=current_user.id)
        .order_by(Memory.memory_date.desc())
        .all()
    )

    social = SocialService(current_user)

    return render_template(
        "social/index.html",
        journal_form=journal_form,
        gratitude_form=gratitude_form,
        memory_form=memory_form,
        journals=journals,
        gratitude_entries=gratitude_entries,
        memories=memories,
        timeline=social.timeline
    )


@social_bp.route("/add", methods=["POST"])
@login_required
def add_journal():
    form = JournalForm()

    if form.validate_on_submit():
        journal = JournalEntry(
            title=form.title.data,
            content=form.content.data,
            mood=form.mood.data,
            user_id=current_user.id
        )

        db.session.add(journal)
        notification = Notification(
            title="Journal Added",
            message=f"You added '{journal.title}' to your journal.",
            icon="bi-journal-text",
            user_id=current_user.id
        )
        db.session.add(notification)
        db.session.commit()

        flash("Journal entry added successfully!", "success")
    else:
        print("Journal Form Errors:", form.errors)
        flash(f"Journal Form Errors: {form.errors}", "danger")

    return redirect(url_for("social.index"))


@social_bp.route("/gratitude/add", methods=["POST"])
@login_required
def add_gratitude():
    form = GratitudeForm()

    if form.validate_on_submit():
        gratitude = GratitudeEntry(
            text=form.text.data,
            user_id=current_user.id
        )

        db.session.add(gratitude)
        notification = Notification(
            title="Gratitude Saved",
            message="You added something you're grateful for.",
            icon="bi-heart-fill",
            user_id=current_user.id
        )
        db.session.add(notification)
        db.session.commit()

        flash("Gratitude saved successfully!", "success")

    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(error, "danger")

    return redirect(url_for("social.index"))


@social_bp.route("/memory/add", methods=["POST"])
@login_required
def add_memory():
    form = MemoryForm()

    if form.validate_on_submit():
        filename = None
        if form.image.data:
            filename = save_memory_image(form.image.data)

        memory = Memory(
            title=form.title.data,
            description=form.description.data,
            location=form.location.data,
            memory_date=form.memory_date.data,
            image=filename,
            user_id=current_user.id
        )

        db.session.add(memory)
        notification = Notification(
            title="Memory Added",
            message=f"You added '{memory.title}' to your memories.",
            icon="bi-image-fill",
            user_id=current_user.id
        )
        db.session.add(notification)
        db.session.commit()

        flash("Memory saved successfully!", "success")

    else:
        print("Memory Form Errors:", form.errors)
        flash(f"Memory Form Errors: {form.errors}", "danger")

    return redirect(url_for("social.index"))


@social_bp.route("/memory/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_memory(id):
    memory = Memory.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    form = MemoryForm(obj=memory)

    if form.validate_on_submit():
        memory.title = form.title.data
        memory.description = form.description.data
        memory.location = form.location.data
        memory.memory_date = form.memory_date.data

        if form.image.data:
            memory.image = save_memory_image(form.image.data)

        db.session.commit()
        flash("Memory updated successfully!", "success")
        return redirect(url_for("social.index"))
    elif form.errors:
        print("Edit Memory Form Errors:", form.errors)
        flash(f"Edit Memory Form Errors: {form.errors}", "danger")

    return render_template(
        "social/edit_memory.html",
        form=form,
        memory=memory
    )


@social_bp.route("/memory/<int:id>/delete", methods=["POST"])
@login_required
def delete_memory(id):
    memory = Memory.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(memory)
    db.session.commit()

    flash("Memory deleted.", "success")

    return redirect(url_for("social.index"))


@social_bp.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_journal(id):
    journal = JournalEntry.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    form = JournalForm(obj=journal)

    if form.validate_on_submit():
        journal.title = form.title.data
        journal.content = form.content.data
        journal.mood = form.mood.data

        notification = Notification(
            title="Journal Updated",
            message=f"You updated '{journal.title}'.",
            icon="bi-pencil-square",
            user_id=current_user.id
        )
        db.session.add(notification)

        db.session.commit()

        flash("Journal updated successfully!", "success")

        return redirect(url_for("social.index"))

    return render_template(
        "social/edit_journal.html",
        form=form,
        journal=journal
    )


@social_bp.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_journal(id):
    journal = JournalEntry.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    notification = Notification(
        title="Journal Deleted",
        message=f"You deleted '{journal.title}'.",
        icon="bi-trash",
        user_id=current_user.id
    )
    db.session.add(notification)
    db.session.delete(journal)
    db.session.commit()

    flash("Journal deleted.", "success")

    return redirect(url_for("social.index"))