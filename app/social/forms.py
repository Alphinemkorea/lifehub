from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired, Length


class JournalForm(FlaskForm):
    title = StringField(
        "Title",
        validators=[DataRequired(), Length(max=150)]
    )

    mood = SelectField(
        "Today's Mood",
        choices=[
            ("😁 Amazing", "😁 Amazing"),
            ("😊 Happy", "😊 Happy"),
            ("😌 Calm", "😌 Calm"),
            ("💪 Motivated", "💪 Motivated"),
            ("🤩 Excited", "🤩 Excited"),
            ("😐 Neutral", "😐 Neutral"),
            ("😴 Tired", "😴 Tired"),
            ("😟 Worried", "😟 Worried"),
            ("😔 Sad", "😔 Sad"),
            ("😡 Angry", "😡 Angry"),
        ]
    )

    content = TextAreaField(
        "Journal Entry",
        validators=[DataRequired()]
    )

    submit = SubmitField("Save Entry")


class GratitudeForm(FlaskForm):
    text = StringField(
        "Today I'm grateful for...",
        validators=[
            DataRequired(),
            Length(max=300)
        ]
    )

    submit = SubmitField("Save Gratitude")