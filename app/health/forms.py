from flask_wtf import FlaskForm
from wtforms import (
    FloatField,
    DecimalField,
    SubmitField,
    StringField,
    IntegerField,
    SelectField,
)
from wtforms.validators import DataRequired, NumberRange


class WeightForm(FlaskForm):

    weight = FloatField(
        "Weight (kg)",
        validators=[DataRequired(), NumberRange(min=20, max=300)]
    )

    submit = SubmitField("Save Weight")


class BMIForm(FlaskForm):

    height = DecimalField(
        "Height (cm)",
        validators=[DataRequired(), NumberRange(min=50, max=300)]
    )

    weight = DecimalField(
        "Weight (kg)",
        validators=[DataRequired(), NumberRange(min=20, max=500)]
    )

    submit = SubmitField("Calculate BMI")


class WaterForm(FlaskForm):

    amount = FloatField(
        "Water (ml)",
        validators=[DataRequired(), NumberRange(min=50, max=10000)]
    )

    submit = SubmitField("Save Water")


class WorkoutForm(FlaskForm):

    workout_type = StringField(
        "Workout",
        validators=[DataRequired()]
    )

    duration = IntegerField(
        "Duration (minutes)",
        validators=[DataRequired(), NumberRange(min=1, max=600)]
    )

    calories = IntegerField(
        "Calories Burned",
        validators=[DataRequired(), NumberRange(min=1, max=5000)]
    )

    submit = SubmitField("Save Workout")


class NutritionForm(FlaskForm):

    meal = SelectField(
        "Meal",
        choices=[
            ("Breakfast", "Breakfast"),
            ("Lunch", "Lunch"),
            ("Dinner", "Dinner"),
            ("Snack", "Snack")
        ],
        validators=[DataRequired()]
    )

    calories = IntegerField(
        "Calories",
        validators=[
            DataRequired(),
            NumberRange(min=1, max=5000)
        ]
    )

    protein = FloatField(
        "Protein (g)",
        validators=[
            DataRequired(),
            NumberRange(min=0, max=500)
        ]
    )

    carbs = FloatField(
        "Carbohydrates (g)",
        validators=[
            DataRequired(),
            NumberRange(min=0, max=1000)
        ]
    )

    fat = FloatField(
        "Fat (g)",
        validators=[
            DataRequired(),
            NumberRange(min=0, max=500)
        ]
    )

    submit = SubmitField("Save Meal")


# FIX: Pulled out of NutritionForm and aligned correctly
class GoalWeightForm(FlaskForm):

    goal_weight = FloatField(
        "Goal Weight (kg)",
        validators=[
            DataRequired(),
            NumberRange(min=20, max=300)
        ]
    )

    submit = SubmitField("Update Goal")