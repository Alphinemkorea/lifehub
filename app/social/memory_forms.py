from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    TextAreaField,
    DateField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length


class MemoryForm(FlaskForm):
    title = StringField(
        "Memory Title",
        validators=[
            DataRequired(),
            Length(max=150)
        ]
    )

    description = TextAreaField(
        "Description",
        validators=[
            DataRequired()
        ]
    )

    location = StringField(
        "Location",
        validators=[
            Length(max=150)
        ]
    )

    memory_date = DateField(
        "Memory Date",
        validators=[
            DataRequired()
        ],
        format="%Y-%m-%d"
    )

    image = FileField(
        "Photo",
        validators=[
            FileAllowed(["jpg", "jpeg", "png", "gif"], "Images only!")
        ]
    )

    submit = SubmitField("Save Memory")