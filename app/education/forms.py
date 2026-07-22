from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, IntegerField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length

class StudySessionForm(FlaskForm):
    subject = SelectField("Subject", coerce=int, validators=[DataRequired()])
    topic = StringField("Topic", validators=[DataRequired(), Length(max=200)])
    duration = IntegerField("Duration (minutes)", validators=[DataRequired(), NumberRange(min=1)])
    notes = TextAreaField("Notes")
    submit = SubmitField("Save Study Session")

class EducationProfileForm(FlaskForm):
    education_level = StringField("Education Level")
    specialization = StringField("Specialization")
    institution = StringField("Institution")
    batch = StringField("Batch")
    subjects = TextAreaField("Subjects")
    learning_goal = TextAreaField("Learning Goal")
    weekly_goal_hours = IntegerField("Weekly Goal (Hours)", validators=[DataRequired(), NumberRange(min=1, max=100)])
    submit = SubmitField("Save Profile")

class SubjectForm(FlaskForm):
    name = StringField("Subject Name", validators=[DataRequired(), Length(max=100)])
    submit = SubmitField("Add Subject")