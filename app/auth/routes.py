from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)
from app.extensions import db
from app.models.user import User
from app.auth.forms import RegisterForm, LoginForm

auth = Blueprint("auth", __name__)


# -----------------------
# Register
# -----------------------
@auth.route("/register", methods=["GET", "POST"])
def register():

    form = RegisterForm()

    if form.validate_on_submit():

        print("✅ Form validation passed")

        existing_user = User.query.filter_by(email=form.email.data).first()

        if existing_user:
            print("❌ Email already exists")
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.register"))

        existing_username = User.query.filter_by(
            username=form.username.data
        ).first()

        if existing_username:
            print("❌ Username already exists")
            flash("Username already taken.", "danger")
            return redirect(url_for("auth.register"))

        user = User(
            full_name=form.full_name.data,
            username=form.username.data,
            email=form.email.data
        )

        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        print("✅ User saved successfully")

        login_user(user)

        return redirect(url_for("dashboard.home"))

    if form.errors:
        print("❌ Validation Errors:", form.errors)

    return render_template(
        "auth/register.html",
        form=form
    )


# -----------------------
# Login
# -----------------------
@auth.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        print("✅ Login form validated")

        identifier = form.email.data.strip()
        user = User.query.filter(
            (User.email == identifier) |
            (User.username == identifier)
        ).first()

        if user:
            print("========================")
            print("USER FOUND")
            print("Email in DB:", user.email)
            print("Password entered:", form.password.data)
            print("Password hash:", user.password_hash)
            print("Password valid:", user.check_password(form.password.data))
            print("========================")
        else:
            print("========================")
            print("NO USER FOUND")
            print("Identifier entered:", identifier)
            print("========================")

        if user and user.check_password(form.password.data):

            print("✅ Logging user in")

            login_user(user)

            flash("Welcome back!", "success")

            return redirect(url_for("dashboard.home"))

        print("❌ Login failed")

        flash("Invalid email/username or password.", "danger")

    else:
        if form.errors:
            print(form.errors)

    return render_template(
        "auth/login.html",
        form=form
    )


# -----------------------
# Logout
# -----------------------
@auth.route("/logout")
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))