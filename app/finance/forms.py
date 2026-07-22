from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    DecimalField,  # Replaced FloatField
    DateField,
    SelectField,
    SubmitField,
)
from wtforms.validators import DataRequired, NumberRange, Optional


class TransactionForm(FlaskForm):

    transaction_type = SelectField(
        "Transaction Type",
        choices=[
            ("income", "Income"),
            ("expense", "Expense"),
        ],
        validators=[DataRequired()],
    )

    category = StringField(
        "Category",
        validators=[DataRequired()],
    )

    # Handled as Decimal; minimum set to 0.01 to prevent zero-value records
    amount = DecimalField(
        "Amount",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0.01, message="Amount must be greater than zero."),
        ],
    )

    description = StringField(
        "Description"
    )

    submit = SubmitField("Save Transaction")


class SavingsGoalForm(FlaskForm):

    goal_name = StringField(
        "Goal Name",
        validators=[DataRequired()],
    )

    # Handled as Decimal; target must be at least 1.00
    target_amount = DecimalField(
        "Target Amount",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=1.00, message="Target goal must be at least 1.00."),
        ],
    )

    current_amount = DecimalField(
        "Current Savings",
        places=2,
        default=0.00,
        validators=[
            Optional(),  # Allows the user to leave this blank (defaults to 0.00)
            NumberRange(min=0.00, message="Savings cannot be negative."),
        ],
    )

    # Added Optional validator so empty submissions don't trigger validation failures
    deadline = DateField(
        "Deadline",
        format="%Y-%m-%d",
        validators=[Optional()]
    )

    submit = SubmitField("Create Goal")