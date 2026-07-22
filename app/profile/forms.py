from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    TextAreaField,
    DateField,
    SubmitField,
    BooleanField,
    SelectField,
    PasswordField
)
from wtforms.validators import Length, Optional, DataRequired, EqualTo


class EditProfileForm(FlaskForm):

    full_name = StringField(
        "Full Name",
        validators=[Length(max=120)]
    )

    occupation = StringField(
        "Occupation",
        validators=[Optional(), Length(max=120)]
    )

    location = StringField(
        "Location",
        validators=[Optional(), Length(max=120)]
    )

    phone = StringField(
        "Phone",
        validators=[Optional(), Length(max=20)]
    )

    website = StringField(
        "Website",
        validators=[Optional(), Length(max=255)]
    )

    birthday = DateField(
        "Birthday",
        validators=[Optional()]
    )

    bio = TextAreaField(
        "Bio",
        validators=[Optional(), Length(max=500)]
    )

    profile_picture = FileField(
        "Profile Picture",
        validators=[
            FileAllowed(
                ["jpg", "jpeg", "png", "webp"],
                "Images only!"
            )
        ]
    )

    submit = SubmitField("Save Changes")


class SettingsForm(FlaskForm):

    theme = SelectField(

        "Theme",

        choices=[
            ("dark", "Dark"),
            ("light", "Light"),
            ("system", "System")
        ]
    )

    daily_reminder = BooleanField()

    journal_reminder = BooleanField()

    study_reminder = BooleanField()

    savings_reminder = BooleanField()

    submit = SubmitField("Save Settings")


class ChangePasswordForm(FlaskForm):

    current_password = PasswordField(
        "Current Password",
        validators=[DataRequired()]
    )

    new_password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(min=8)
        ]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo(
                "new_password",
                message="Passwords must match."
            )
        ]
    )

    submit = SubmitField("Update Password")