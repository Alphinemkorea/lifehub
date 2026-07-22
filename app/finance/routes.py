from datetime import datetime, timedelta
from decimal import Decimal
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
)
from flask_login import (
    login_required,
    current_user,
)
from sqlalchemy import func

from app.extensions import db
from app.models.transaction import Transaction
from app.models.savings_goal import SavingsGoal
from app.finance.forms import (
    TransactionForm,
    SavingsGoalForm,
)

finance = Blueprint("finance", __name__)

@finance.route("/finance", methods=["GET", "POST"])
@login_required
def finance_home():
    transaction_form = TransactionForm(prefix="trans")
    goal_form = SavingsGoalForm(prefix="goal")

    if transaction_form.submit.data and transaction_form.validate_on_submit():
        transaction = Transaction(
            transaction_type=transaction_form.transaction_type.data,
            category=transaction_form.category.data,
            amount=transaction_form.amount.data,
            description=transaction_form.description.data,
            user_id=current_user.id,
        )
        db.session.add(transaction)
        db.session.commit()
        flash("Transaction saved successfully!", "success")
        return redirect(url_for("finance.finance_home"))

    if goal_form.submit.data and goal_form.validate_on_submit():
        goal = SavingsGoal(
            goal_name=goal_form.goal_name.data,
            target_amount=goal_form.target_amount.data,
            current_amount=goal_form.current_amount.data,
            deadline=goal_form.deadline.data,
            user_id=current_user.id,
        )
        db.session.add(goal)
        db.session.commit()
        flash("Savings goal created!", "success")
        return redirect(url_for("finance.finance_home"))

    transactions = (
        Transaction.query
        .filter_by(user_id=current_user.id)
        .order_by(Transaction.recorded_at.desc())
        .limit(20)
        .all()
    )

    goals = SavingsGoal.query.filter_by(user_id=current_user.id).all()

    for goal in goals:
        if goal.target_amount > 0:
            goal.progress = min(100, round((goal.current_amount / goal.target_amount) * 100))
            goal.remaining = goal.target_amount - goal.current_amount
        else:
            goal.progress = 0
            goal.remaining = goal.target_amount

    metrics = (
        db.session.query(
            func.coalesce(func.sum(db.case((Transaction.transaction_type == "income", Transaction.amount), else_=0)), 0).label("income"),
            func.coalesce(func.sum(db.case((Transaction.transaction_type == "expense", Transaction.amount), else_=0)), 0).label("expenses")
        )
        .filter(Transaction.user_id == current_user.id)
        .first()
    )

    income = metrics.income
    expenses = metrics.expenses
    balance = income - expenses

    # Financial Health Score with Decimal types
    finance_score = 100
    if income == 0:
        finance_score = 0
    else:
        if expenses > income: finance_score -= 30
        if balance < income * Decimal("0.20"): finance_score -= 15
        if len(goals) == 0: finance_score -= 10
        if expenses > income * Decimal("0.80"): finance_score -= 15
        finance_score = max(finance_score, 0)

    # Monthly Analytics using 'recorded_at'
    month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    monthly_transactions = [t for t in transactions if t.recorded_at >= month_start]
    monthly_income = sum(t.amount for t in monthly_transactions if t.transaction_type == "income")
    monthly_expenses = sum(t.amount for t in monthly_transactions if t.transaction_type == "expense")
    
    return render_template(
        "finance/index.html",
        transaction_form=transaction_form,
        goal_form=goal_form,
        transactions=transactions,
        goals=goals,
        income=income,
        expenses=expenses,
        balance=balance,
        finance_score=finance_score,
        chart_labels=["Income", "Expenses"],
        chart_data=[float(income), float(expenses)],
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_savings=monthly_income - monthly_expenses,
        monthly_count=len(monthly_transactions),
        insights=[],
        badges=[]
    )