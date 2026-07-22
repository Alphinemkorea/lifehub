from flask_wtf import FlaskForm
from wtforms import FloatField, SubmitField
from wtforms.validators import DataRequired, NumberRange


class BMIForm(FlaskForm):

    height = FloatField(
        "Height (cm)",
        validators=[
            DataRequired(),
            NumberRange(min=50, max=250)
        ]
    )

    weight = FloatField(
        "Weight (kg)",
        validators=[
            DataRequired(),
            NumberRange(min=20, max=300)
        ]
    )

    submit = SubmitField("Calculate BMI")