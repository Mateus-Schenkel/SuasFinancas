from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import FinancialGoalsModel
from backend.schemas.financial_goal_schema import (
    FinancialGoalCreate,
    FinancialGoalUpdate,
    FinancialGoalResponse,
)
from backend.services.financial_goal_service import calculate_goal_progress

router = APIRouter(
    prefix="/goals",
    tags=["Financial Goals"]
)

@router.post("/", response_model=FinancialGoalResponse)
def create_goal(goal: FinancialGoalCreate, db: Session = Depends(get_db)):
    db_goal = FinancialGoalsModel(**goal.model_dump())
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)

    progress_data = calculate_goal_progress(db, db_goal)

    return FinancialGoalResponse(
        **db_goal.__dict__,
        **progress_data
    )

@router.get("/", response_model=List[FinancialGoalResponse])
def list_goals(db: Session = Depends(get_db)):
    goals = db.query(FinancialGoalsModel).all()

    response = []

    for goal in goals:
        progress_data = calculate_goal_progress(db, goal)

        response.append(
            FinancialGoalResponse(
                **goal.__dict__,
                **progress_data
            )
        )

    return response

@router.get("/{goal_id}", response_model=FinancialGoalResponse)
def get_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = db.query(FinancialGoalsModel).get(goal_id)

    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    progress_data = calculate_goal_progress(db, goal)

    return FinancialGoalResponse(
        **goal.__dict__,
        **progress_data
    )

@router.patch("/{goal_id}", response_model=FinancialGoalResponse)
def update_goal(
    goal_id: int,
    goal_update: FinancialGoalUpdate,
    db: Session = Depends(get_db),
):
    goal = db.query(FinancialGoalsModel).get(goal_id)

    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    for key, value in goal_update.model_dump(exclude_unset=True).items():
        setattr(goal, key, value)

    db.commit()
    db.refresh(goal)

    progress_data = calculate_goal_progress(db, goal)

    return FinancialGoalResponse(
        **goal.__dict__,
        **progress_data
    )

@router.delete("/{goal_id}")
def delete_goal(goal_id: int, db: Session = Depends(get_db)):
    goal = db.query(FinancialGoalsModel).get(goal_id)

    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")

    db.delete(goal)
    db.commit()

    return {"message": "Goal deleted successfully"}