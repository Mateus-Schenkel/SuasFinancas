from decimal import Decimal
from sqlalchemy import func
from backend.models import TransactionsModel

def calculate_goal_progress(db, goal):
    total = (
        db.query(func.coalesce(func.sum(TransactionsModel.amount), 0))
        .filter(TransactionsModel.goal_id == goal.id)
        .scalar()
    )

    current_amount = Decimal(total)

    if goal.target_amount > 0:
        progress_percentage = (current_amount / goal.target_amount) * 100
    else:
        progress_percentage = Decimal("0")

    is_completed = current_amount >= goal.target_amount

    return {
        "current_amount": current_amount,
        "progress_percentage": float(round(progress_percentage, 2)),
        "is_completed": is_completed,
    }