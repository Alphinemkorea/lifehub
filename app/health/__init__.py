from flask_wtf import FlaskForm
from wtforms import DecimalField, SubmitField
from wtforms.validators import DataRequired, NumberRange


class WeightForm(FlaskForm):

    weight = DecimalField(
        "Weight (kg)",
        validators=[
            DataRequired(),
            NumberRange(min=20, max=300)
        ]
    )

    submit = SubmitField("Add Weight")